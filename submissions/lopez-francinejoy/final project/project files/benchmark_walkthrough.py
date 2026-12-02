"""Capture the existing tiny fixture solve for educational inspection."""
import bridge_core as core


def capture_fixture(model, case, result, end_forces):
    """Called within the fixture context after the production solver returns."""
    full = model._K_full_cache
    reduced, master, slaves, _constraint = model._Kred_cache
    if full.shape[0] > 24 or slaves:
        raise ValueError("The walkthrough supports only the small fixtures without a diaphragm.")
    active_load, full_load, _ = model._load_vectors(case)
    member, *_ = core.MEMBERS[0]
    global_element, transform = core.element_stiffness_global(member)
    return {
        "nodes": core.NODES, "members": core.MEMBERS, "supports": core.SUPPORTS,
        "dof_map": [(node, dof, model.dof_map[(node, dof)])
                    for node in sorted(core.NODES) for dof in core.GLOBAL_DOFS],
        "distributed_loads": [(load.member_id, load.direction, load.magnitude) for load in case.distributed_loads],
        "nodal_loads": [(load.node_id, *map(float, load.vector())) for load in case.nodal_loads],
        "element": member, "element_transformed": global_element.tolist(), "element_stiffness": (transform @ global_element @ transform.T).tolist(),
        "full_matrix": full.toarray().tolist(), "reduced_matrix": reduced.toarray().tolist(),
        "full_load": full_load.tolist(), "reduced_load": active_load[master].tolist(),
        "reduced_displacement": result.displacements[master].tolist(),
        "reactions": {node: values.tolist() for node, values in result.reactions.items()},
        "reaction_moments": {node: values.tolist() for node, values in result.reaction_moments.items()},
        "end_forces": {member: values.tolist() for member, values in end_forces.items()},
    }
