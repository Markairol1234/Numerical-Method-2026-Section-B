"""Numerical checks for the linear elastic frame solver."""
from dataclasses import dataclass

import numpy as np


class StabilityError(RuntimeError):
    """The model cannot be solved as a stable linear equilibrium system."""


def restraint_check(nodes, members, supports):
    """Check connected components and support rank on rigid body motion."""
    adjacency = {node: set() for node in nodes}
    for _, i, j in members:
        adjacency[i].add(j)
        adjacency[j].add(i)
    isolated = sorted(node for node, neighbors in adjacency.items() if not neighbors)
    if isolated:
        raise StabilityError(f"Isolated analytical nodes: {isolated[:20]}")
    unvisited = set(nodes)
    sizes = []
    while unvisited:
        first = min(unvisited)
        todo = [first]
        unvisited.remove(first)
        component = [first]
        while todo:
            for neighbor in adjacency[todo.pop()] & unvisited:
                unvisited.remove(neighbor)
                todo.append(neighbor)
                component.append(neighbor)
        sizes.append(len(component))
        points = np.asarray([nodes[node] for node in component])
        center = points.mean(axis=0)
        scale = max(float(np.max(np.linalg.norm(points - center, axis=1))), 1e-12)
        rows = []
        for node in component:
            x, y, z = (np.asarray(nodes[node]) - center) / scale
            rigid = np.array(((1, 0, 0, 0, z, -y), (0, 1, 0, -z, 0, x),
                              (0, 0, 1, y, -x, 0), (0, 0, 0, 1, 0, 0),
                              (0, 0, 0, 0, 1, 0), (0, 0, 0, 0, 0, 1)))
            rows.extend(rigid[np.asarray(supports.get(node, (0,) * 6), dtype=bool)])
        rank = int(np.linalg.matrix_rank(rows)) if rows else 0
        if rank < 6:
            raise StabilityError(
                f"Insufficient support restraints: unrestrained rigid-body motion "
                f"(rank {rank}/6) in component containing node {first}, "
                f"{len(component)} nodes and {sum(node in supports for node in component)} supports"
            )
    return () if len(sizes) == 1 else (f"{len(sizes)} restrained disconnected components: {sizes}",)


def check_linear_solution(matrix, displacement, force, matrix_norm):
    """Normwise backward error for the already factored reduced system."""
    if not (np.isfinite(displacement).all() and np.isfinite(force).all()):
        raise StabilityError("Nonfinite displacement or force in linear solution")
    error = float(np.linalg.norm(matrix @ displacement - force, ord=np.inf))
    scale = matrix_norm * float(np.linalg.norm(displacement, ord=np.inf)) + float(
        np.linalg.norm(force, ord=np.inf))
    if not np.isfinite(scale):
        raise StabilityError("Nonfinite reduced-system residual scale")
    backward_error = error / scale if scale else error
    if not np.isfinite(backward_error) or backward_error > 1e-10:
        raise StabilityError(f"Excessive reduced-system backward error: {backward_error:.3g}")
    return backward_error


def scaled_stiffness_condition(matrix, factor):
    """Sparse one-norm estimate of the diagonally equilibrated stiffness."""
    from scipy.sparse import diags
    from scipy.sparse.linalg import LinearOperator, onenormest

    root = np.sqrt(matrix.diagonal())
    inverse_root = 1.0 / root
    scale = diags(inverse_root)
    scaled = scale @ matrix @ scale

    def solve(vector, transpose):
        multiplier = root if vector.ndim == 1 else root[:, None]
        return multiplier * factor.solve(multiplier * vector, trans=transpose)

    operator = LinearOperator(matrix.shape, matvec=lambda v: solve(v, "N"),
                             rmatvec=lambda v: solve(v, "T"), dtype=float)
    norm = float(abs(scaled).sum(axis=0).max())
    return norm * float(onenormest(operator))


@dataclass(frozen=True)
class Equilibrium:
    reference: tuple
    force_residual: tuple
    moment_residual: tuple
    force_scale: float
    moment_scale: float
    joint_force_max: float
    joint_force_node: int
    joint_moment_max: float
    joint_moment_node: int
    joint_residuals: np.ndarray
    backward_error: float
    status: str

    @property
    def force_norm(self):
        return float(np.linalg.norm(self.force_residual))

    @property
    def moment_norm(self):
        return float(np.linalg.norm(self.moment_residual))

    @property
    def normalized_force(self):
        return self.force_norm / self.force_scale if self.force_scale else self.force_norm

    @property
    def normalized_moment(self):
        return self.moment_norm / self.moment_scale if self.moment_scale else self.moment_norm


EQUILIBRIUM_ATOL = 1e-6
EQUILIBRIUM_RTOL = 1e-9


def check_equilibrium(nodes, external, actions, internal, backward_error,
                      reference=(0.0, 0.0, 0.0), constraint_actions=None):
    """Evaluate force, moment and joint residuals from equivalent nodal loads."""
    node_ids = sorted(nodes)
    node_index = {node: i for i, node in enumerate(node_ids)}
    coordinates = np.asarray([nodes[node] for node in node_ids])
    moment_arms = coordinates - np.asarray(reference, dtype=float)
    applied = external.reshape(-1, 6)
    support = np.zeros_like(applied)
    for node, action in actions.items():
        support[node_index[node]] = action
    if not all(np.isfinite(array).all() for array in (applied, support, internal, moment_arms)):
        raise StabilityError("Nonfinite equilibrium inputs")
    force = applied[:, :3] + support[:, :3]
    applied_moment = np.cross(moment_arms, applied[:, :3]) + applied[:, 3:]
    support_moment = np.cross(moment_arms, support[:, :3]) + support[:, 3:]
    moment = applied_moment + support_moment
    force_scale = float(np.sum(np.linalg.norm(applied[:, :3], axis=1)) +
                        np.sum(np.linalg.norm(support[:, :3], axis=1)))
    moment_scale = float(np.linalg.norm(np.cross(moment_arms, applied[:, :3]), axis=1).sum() +
                         np.linalg.norm(np.cross(moment_arms, support[:, :3]), axis=1).sum() +
                         np.linalg.norm(applied[:, 3:], axis=1).sum() +
                         np.linalg.norm(support[:, 3:], axis=1).sum())
    joint = internal.reshape(-1, 6) - applied - support
    if constraint_actions is not None:
        joint -= constraint_actions
    joint_forces = np.linalg.norm(joint[:, :3], axis=1)
    joint_moments = np.linalg.norm(joint[:, 3:], axis=1)
    i, j = int(np.argmax(joint_forces)), int(np.argmax(joint_moments))
    f, m = force.sum(axis=0), moment.sum(axis=0)
    # Global checks scale with total actions. Joint checks scale with the
    # largest action of the corresponding dimension over this load scenario.
    joint_scale = np.maximum.reduce((np.abs(applied).max(axis=0),
                                     np.abs(support).max(axis=0),
                                     np.abs(internal.reshape(-1, 6)).max(axis=0)))
    comparisons = ((np.linalg.norm(f), force_scale), (np.linalg.norm(m), moment_scale),
                   (joint_forces[i], np.linalg.norm(joint_scale[:3])),
                   (joint_moments[j], np.linalg.norm(joint_scale[3:])))
    # A small roundoff band above the advisory limit distinguishes a warning
    # from a failure large enough to reject a computed solution.
    ratios = [value / (EQUILIBRIUM_ATOL + EQUILIBRIUM_RTOL * scale)
              for value, scale in comparisons]
    maximum = max(ratios)
    status = "fail" if maximum > 10 else "warning" if maximum > 1 else "pass"
    joint.flags.writeable = False
    return Equilibrium(tuple(reference), tuple(map(float, f)), tuple(map(float, m)),
                       force_scale, moment_scale, float(joint_forces[i]), node_ids[i],
                       float(joint_moments[j]), node_ids[j], joint, backward_error, status)
