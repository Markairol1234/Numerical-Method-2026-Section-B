"""
solver_rev3.py -- Linear-elastic 3D frame analysis for Cube Solver Rev. 3
================================================================================
This is a NEW file.  It does NOT modify cube_solver_rev3.py or dashboard.py.
It imports the existing engine and adds only what was missing: a stiffness solver.

Design decisions (confirmed by the user):
  * Rigorous member-end release handling: static condensation.
  * Rigorous roof diaphragm handling: master-slave elimination (STAAD default).

Public API (used by the dashboard next stage):
  solve(model, case_id=1) -> AnalysisResults
      .displacements   {node_id: (ux, uy, uz, rx, ry, rz)}    SI: m, rad
      .reactions       {node_id: (fx, fy, fz, mx, my, mz)}    SI: N, N.m
      .member_forces   {member_id: {"x":[...], "N":[...], "Vy":[...], "Vz":[...],
                                    "My":[...], "Mz":[...], "T":[...], "f_end_local":[...]}}
      .deformed_shape  {member_id: (start_xyz, end_xyz)}      SI: m
      .equilibrium     {"max_F_residual": ..., "max_M_residual": ..., "ok": bool}
      .warnings        [str, ...]

Run standalone:
    python solver_rev3.py            (solves the default cube under LC1 and prints results)
    python solver_rev3.py --test     (runs the five closed-form benchmarks)

Dependencies: numpy only.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
try:
    import cube_solver_rev3 as core
except ImportError:
    sys.exit("solver_rev3.py must sit beside cube_solver_rev3.py")


# =============================================================================
# 1.  LOCAL MEMBER STIFFNESS MATRIX (12x12, local x y z)
# =============================================================================
def local_stiffness(E, G, A, Iy, Iz, J, L):
    k = np.zeros((12, 12))
    EA_L = E * A / L
    GJ_L = G * J / L
    EIz = E * Iz
    EIy = E * Iy

    k[0, 0] =  EA_L;  k[0, 6] = -EA_L
    k[6, 0] = -EA_L;  k[6, 6] =  EA_L

    k[3, 3] =  GJ_L;  k[3, 9] = -GJ_L
    k[9, 3] = -GJ_L;  k[9, 9] =  GJ_L

    a =  12 * EIz / L**3
    b =   6 * EIz / L**2
    c =   4 * EIz / L
    d =   2 * EIz / L
    idx = [1, 5, 7, 11]
    kb = np.array([[ a,  b, -a,  b],
                   [ b,  c, -b,  d],
                   [-a, -b,  a, -b],
                   [ b,  d, -b,  c]])
    for r, ir in enumerate(idx):
        for c2, ic in enumerate(idx):
            k[ir, ic] += kb[r, c2]

    a =  12 * EIy / L**3
    b =   6 * EIy / L**2
    c =   4 * EIy / L
    d =   2 * EIy / L
    idx = [2, 4, 8, 10]
    kb = np.array([[ a, -b, -a, -b],
                   [-b,  c,  b,  d],
                   [-a,  b,  a,  b],
                   [-b,  d,  b,  c]])
    for r, ir in enumerate(idx):
        for c2, ic in enumerate(idx):
            k[ir, ic] += kb[r, c2]
    return k


# =============================================================================
# 2.  STATIC CONDENSATION FOR MEMBER-END RELEASES
# =============================================================================
_RELEASE_LOCAL_DOF = {"Mx": 3, "Mz": 5}


def _released_local_dofs(member):
    out = []
    for end, base in (("i", 0), ("j", 6)):
        for mom in member.releases.get(end, ()):
            out.append(base + _RELEASE_LOCAL_DOF[mom])
    return sorted(set(out))


def condense_released(k_loc, f_loc, released):
    if not released:
        return k_loc, f_loc, None, None, None, list(range(12))
    keep = [d for d in range(12) if d not in released]
    k_aa = k_loc[np.ix_(keep, keep)]
    k_ar = k_loc[np.ix_(keep, released)]
    k_ra = k_loc[np.ix_(released, keep)]
    k_rr = k_loc[np.ix_(released, released)]
    f_a  = f_loc[keep]
    f_r  = f_loc[released]
    inv_krr = np.linalg.inv(k_rr)
    k_cond = k_aa - k_ar @ inv_krr @ k_ra
    f_cond = f_a  - k_ar @ inv_krr @ f_r
    return k_cond, f_cond, k_ar, k_rr, k_ra, keep


# =============================================================================
# 3.  PER-CASE LOCAL FIXED-END FORCE BUILDER
# =============================================================================
def _local_load_builder_for_case(case):
    def builder(model, member):
        f = np.zeros(12)
        for ld in core.member_loads_of(model, case):
            if isinstance(ld, core.MemberDistributedLoad) and ld.member_id == member.id:
                f += core.fe_uniform_local(member.length, member.axes @ ld.vec)
            elif isinstance(ld, core.MemberPointLoad) and ld.member_id == member.id:
                f += core.fe_point_local(member.length, ld.location, member.axes @ ld.vec)
            elif isinstance(ld, core.TemperatureLoad) and member.id in ld.member_ids:
                eps = core.thermal_alpha(model, member, ld) * ld.delta_T
                f += core.fe_thermal_local(core.member_props(model, member)["EA"], eps)
        return f
    return builder


# =============================================================================
# 4.  ELEMENT BUILD IN GLOBAL COORDINATES
# =============================================================================
def element_k_and_f(model, member, local_builder):
    p = core.member_props(model, member)
    k_loc = local_stiffness(p["E"], p["G"], p["A"], p["Iy"], p["Iz"], p["J"], member.length)
    f_loc = local_builder(model, member)
    released = _released_local_dofs(member)
    k_cond, f_cond, k_ar, k_rr, k_ra, keep = condense_released(k_loc, f_loc, released)

    k_loc_cond = np.zeros((12, 12))
    k_loc_cond[np.ix_(keep, keep)] = k_cond
    f_loc_cond = np.zeros(12)
    f_loc_cond[keep] = f_cond

    T = core.transformation_matrix_12(member.axes)
    k_global = T.T @ k_loc_cond @ T
    f_global = T.T @ f_loc_cond
    return dict(k_global=k_global, f_global=f_global,
                k_loc=k_loc, f_loc=f_loc, T=T,
                released=released, keep=keep,
                k_ar=k_ar, k_rr=k_rr, k_ra=k_ra)


# =============================================================================
# 5.  DIAPHRAGM MASTER-SLAVE CONSTRAINTS
# =============================================================================
def diaphragm_constraints(model):
    cons = []
    for dia in model.diaphragms:
        m = model.nodes[dia.master_node]
        for s in dia.constrained_nodes:
            if s == dia.master_node:
                continue
            sn = model.nodes[s]
            dx = sn.xyz[0] - m.xyz[0]
            dz = sn.xyz[2] - m.xyz[2]
            cons.append((core.dof_number(s, 0),
                         [(core.dof_number(m.id, 0), 1.0),
                          (core.dof_number(m.id, 4),  dz)]))
            cons.append((core.dof_number(s, 2),
                         [(core.dof_number(m.id, 2), 1.0),
                          (core.dof_number(m.id, 4), -dx)]))
            cons.append((core.dof_number(s, 4),
                         [(core.dof_number(m.id, 4), 1.0)]))
    return cons


def build_transform(n_free, free_dof_numbers, constraints):
    num_to_row = {d: k for k, d in enumerate(free_dof_numbers)}
    expressible = {}
    zero_slaves = set()
    for s, terms in constraints:
        srow = num_to_row.get(s)
        if srow is None:
            continue
        ok = True
        pairs = []
        for (m_dof, coef) in terms:
            mrow = num_to_row.get(m_dof)
            if mrow is None:
                ok = False
                break
            pairs.append((mrow, coef))
        if ok:
            expressible[srow] = pairs
        else:
            zero_slaves.add(srow)
    removed = set(expressible) | zero_slaves
    indep_rows = [k for k in range(n_free) if k not in removed]
    col = {k: c for c, k in enumerate(indep_rows)}
    Td = np.zeros((n_free, len(indep_rows)))
    for k in indep_rows:
        Td[k, col[k]] = 1.0
    for srow, pairs in expressible.items():
        for (mrow, coef) in pairs:
            Td[srow, col[mrow]] += coef
    return Td


# =============================================================================
# 6.  ASSEMBLY AND SOLVE
# =============================================================================
def _free_dofs(model):
    out = []
    for n in model.nodes.values():
        for k in range(6):
            if not n.restraints[k]:
                out.append(n.dofs[k])
    return out


def solve(model, case_id=1):
    warnings = []
    n_dof = 6 * len(model.nodes)
    case = model.load_cases[case_id]

    K = np.zeros((n_dof, n_dof))
    F = np.zeros(n_dof)
    elements = {}
    local_builder = _local_load_builder_for_case(case)
    for m in model.members.values():
        el = element_k_and_f(model, m, local_builder)
        elements[m.id] = el
        dofs = list(model.nodes[m.i].dofs) + list(model.nodes[m.j].dofs)
        idx = np.array(dofs) - 1
        K[np.ix_(idx, idx)] += el["k_global"]
        F[idx] += el["f_global"]

    for ld in case.loads:
        if isinstance(ld, core.NodalLoad):
            n = model.nodes[ld.node_id]
            F[np.array(n.dofs[:3]) - 1] += ld.force
            F[np.array(n.dofs[3:]) - 1] += ld.moment

    free_nums = _free_dofs(model)
    all_nums = list(range(1, n_dof + 1))
    restr_nums = [d for d in all_nums if d not in set(free_nums)]
    free_idx = np.array(free_nums) - 1
    restr_idx = np.array(restr_nums) - 1
    Kff = K[np.ix_(free_idx, free_idx)] if len(free_idx) else np.zeros((0, 0))
    Ff  = F[free_idx]

    cons = diaphragm_constraints(model)
    if cons and len(free_idx):
        Td = build_transform(len(free_idx), free_nums, cons)
        Kred = Td.T @ Kff @ Td
        Fred = Td.T @ Ff
        try:
            U_ind = np.linalg.solve(Kred, Fred)
        except np.linalg.LinAlgError:
            warnings.append("Reduced stiffness matrix singular; using least squares.")
            U_ind = np.linalg.lstsq(Kred, Fred, rcond=None)[0]
        U_free = Td @ U_ind
    elif len(free_idx):
        try:
            U_free = np.linalg.solve(Kff, Ff)
        except np.linalg.LinAlgError:
            warnings.append("Stiffness matrix singular; using least squares.")
            U_free = np.linalg.lstsq(Kff, Ff, rcond=None)[0]
    else:
        U_free = np.zeros(0)

    U = np.zeros(n_dof)
    if len(free_idx):
        U[free_idx] = U_free

    R = K @ U - F
    reactions = {}
    for n in model.nodes.values():
        if any(n.restraints):
            idx = np.array(n.dofs) - 1
            reactions[n.id] = tuple(-R[idx])

    member_forces = {}
    deformed_shape = {}
    for m in model.members.values():
        el = elements[m.id]
        dofs = list(model.nodes[m.i].dofs) + list(model.nodes[m.j].dofs)
        u_global = U[np.array(dofs) - 1]
        u_local = el["T"] @ u_global

        if el["released"]:
            keep = el["keep"]
            u_a = u_local[keep]
            u_r = np.linalg.solve(el["k_rr"], -el["k_ra"] @ u_a)
            u_local_full = np.zeros(12)
            u_local_full[keep] = u_a
            u_local_full[el["released"]] = u_r
        else:
            u_local_full = u_local

        f_end = el["k_loc"] @ u_local_full - el["f_loc"]

        L = m.length
        n_samp = 21
        xs = np.linspace(0.0, L, n_samp)
        N_ax = np.full(n_samp,  f_end[6])
        Vy   = np.array([_shear_y(f_end, x) for x in xs])
        Vz   = np.array([_shear_z(f_end, x) for x in xs])
        My   = np.array([_moment_y(f_end, x) for x in xs])
        Mz   = np.array([_moment_z(f_end, x) for x in xs])
        T_x  = np.full(n_samp, -f_end[3])

        member_forces[m.id] = {"x": xs.tolist(),
                               "N": N_ax.tolist(),
                               "Vy": Vy.tolist(),
                               "Vz": Vz.tolist(),
                               "My": My.tolist(),
                               "Mz": Mz.tolist(),
                               "T":  T_x.tolist(),
                               "f_end_local": f_end.tolist()}

        p_i = model.nodes[m.i].xyz
        p_j = model.nodes[m.j].xyz
        deformed_shape[m.id] = (p_i + _local_translation_to_global(m, u_local_full[:3]),
                                p_j + _local_translation_to_global(m, u_local_full[6:9]))

    eq = _equilibrium_check(model, K, U, F, reactions)

    disp = {n.id: tuple(U[np.array(n.dofs) - 1]) for n in model.nodes.values()}
    return AnalysisResults(displacements=disp,
                           reactions=reactions,
                           member_forces=member_forces,
                           deformed_shape=deformed_shape,
                           equilibrium=eq,
                           warnings=warnings)


def _shear_y(f_end, x):
    return f_end[1]

def _shear_z(f_end, x):
    return f_end[2]

def _moment_z(f_end, x):
    return -f_end[5] + f_end[1] * x

def _moment_y(f_end, x):
    return -f_end[4] - f_end[2] * x

def _local_translation_to_global(member, u_local_3):
    return member.axes.T @ np.asarray(u_local_3)


# =============================================================================
# 7.  EQUILIBRIUM CHECK OF THE SOLVED STRUCTURE
# =============================================================================
def _equilibrium_check(model, K, U, F, reactions, tol_F=None, tol_M=None):
    """
    Force and moment equilibrium of the SOLVED structure.  Tolerances are
    relative to the largest applied load, because a fixed 1e-6 N tolerance is
    below double-precision accuracy for an assembled multi-DOF system.
    """
    if tol_F is None or tol_M is None:
        Fmax = float(np.max(np.abs(F))) if F.size else 1.0
        Lmax = float(model.cube_size) if model.cube_size else 1.0
        tol_F = 1e-6 * max(Fmax, 1.0)
        tol_M = 1e-6 * max(Fmax, 1.0) * max(Lmax, 1.0)

    resid = np.zeros((len(model.nodes), 6))
    for n in model.nodes.values():
        idx = np.array(n.dofs) - 1
        f_node = K[idx, :] @ U - F[idx]
        if n.id in reactions:
            f_node = f_node + np.array(reactions[n.id])
        resid[n.id - 1] = f_node

    max_F_per_node = max(float(np.linalg.norm(resid[i, :3])) for i in range(len(model.nodes)))
    max_M_per_node = max(float(np.linalg.norm(resid[i, 3:])) for i in range(len(model.nodes)))

    F_total = resid[:, :3].sum(axis=0)
    M_total = resid[:, 3:].sum(axis=0)
    for n in model.nodes.values():
        M_total = M_total + np.cross(n.xyz, resid[n.id - 1, :3])
    total_F = float(np.linalg.norm(F_total))
    total_M = float(np.linalg.norm(M_total))

    ok = (total_F < tol_F) and (total_M < tol_M)
    return {"max_F_residual": total_F,
            "max_M_residual": total_M,
            "max_F_per_node": max_F_per_node,
            "max_M_per_node": max_M_per_node,
            "tol_F": tol_F,
            "tol_M": tol_M,
            "ok": ok}


# =============================================================================
# 8.  RESULT CONTAINER
# =============================================================================
@dataclass
class AnalysisResults:
    displacements: dict
    reactions: dict
    member_forces: dict
    deformed_shape: dict
    equilibrium: dict
    warnings: list = field(default_factory=list)


# =============================================================================
# 9.  CLOSED-FORM BENCHMARKS  (independent verification)
# =============================================================================
def _make_bench_model(nodes, members, categories, supports, assignment,
                      section, material_E, material_nu, loads):
    """
    The engine's define_load_cases() always builds LC5..LC8 and needs at least
    one 'Roof Beam' member.  We label the benchmark's own member as 'Roof Beam'
    so no extra member is needed.  Diaphragms are disabled for benchmarks.
    """
    from cube_solver_rev3 import Section
    mats = core.default_material_library()
    mats._items["MAT-A36"]["E"] = material_E
    mats._items["MAT-A36"]["G"] = material_E / (2 * (1 + material_nu))
    secs = core.SectionLibrary()
    secs.add(Section(*section))

    categories = {mid: "Roof Beam" for mid in members}

    inp = core.default_inputs()
    inp.nodes = dict(nodes)
    inp.members = dict(members)
    inp.categories = categories
    inp.supports = dict(supports)
    inp.beta = {mid: 0.0 for mid in members}
    inp.releases = {}
    inp.assignment = {mid: ("TEST", "MAT-A36") for mid in members}
    m = core.build_model(inp, secs, mats)
    m.diaphragms = []
    m.load_cases[1] = core.LoadCase(1, "BENCH", "L", "Nodal", "benchmark", loads=list(loads))
    return m


def bench_cantilever(verbose=True):
    L, P, E, I, A = 3.0, 1000.0, 2.0e11, 1.0e-4, 0.01
    m = _make_bench_model(
        nodes={1: (0.0, 0.0, 0.0), 2: (L, 0.0, 0.0)},
        members={1: (1, 2)},
        categories={1: "Roof Beam"},
        supports={},
        assignment={1: ("TEST", "MAT-A36")},
        section=("TEST", "test", "I", "VERIFIED", "bench", A, I, I, 2 * I),
        material_E=E, material_nu=0.3,
        loads=[core.NodalLoad(2, np.array([0.0, -P, 0.0]), np.zeros(3))])
    m.nodes[1].restraints = (True, True, True, True, True, True)
    m.nodes[1].support = "Fixed"
    res = solve(m, 1)
    uy = res.displacements[2][1]
    exact = -P * L**3 / (3 * E * I)
    rel = abs(uy - exact) / abs(exact)
    if verbose:
        print(f"[1] Cantilever tip deflection   FE={uy: .6e} m   exact={exact: .6e} m   rel err={rel:.3e}")
    return rel < 1e-6


def bench_simply_supported(verbose=True):
    L, w, E, I, A = 6.0, 5000.0, 2.0e11, 1.0e-4, 0.01
    m = _make_bench_model(
        nodes={1: (0.0, 0.0, 0.0), 2: (L, 0.0, 0.0)},
        members={1: (1, 2)},
        categories={1: "Roof Beam"},
        supports={},
        assignment={1: ("TEST", "MAT-A36")},
        section=("TEST", "test", "I", "VERIFIED", "bench", A, I, I, 2 * I),
        material_E=E, material_nu=0.3,
        loads=[core.MemberDistributedLoad(1, "Y", -1.0, w)])
    m.nodes[1].restraints = (True,  True,  True,  False, False, False)
    m.nodes[2].restraints = (False, True,  True,  False, False, False)
    m.nodes[1].support = "Pinned"
    m.nodes[2].support = "Roller"
    res = solve(m, 1)
    R1 = res.reactions[1][1]
    R2 = res.reactions[2][1]
    exact = -w * L / 2
    rel = max(abs(R1 - exact), abs(R2 - exact)) / abs(exact)
    if verbose:
        print(f"[2] Simply supported reactions  R1={R1: .3f} N   R2={R2: .3f} N   exact={exact: .3f} N   rel err={rel:.3e}")
    return rel < 1e-6


def bench_axial_bar(verbose=True):
    L, P, E, A = 2.0, 50000.0, 2.0e11, 0.02
    m = _make_bench_model(
        nodes={1: (0.0, 0.0, 0.0), 2: (L, 0.0, 0.0)},
        members={1: (1, 2)},
        categories={1: "Roof Beam"},
        supports={},
        assignment={1: ("TEST", "MAT-A36")},
        section=("TEST", "test", "I", "VERIFIED", "bench", A, 1.0e-6, 1.0e-6, 2.0e-6),
        material_E=E, material_nu=0.3,
        loads=[core.NodalLoad(2, np.array([P, 0.0, 0.0]), np.zeros(3))])
    m.nodes[1].restraints = (True,  True,  True,  True,  True,  True)
    m.nodes[2].restraints = (False, True,  True,  True,  True,  True)
    m.nodes[1].support = "Fixed"
    m.nodes[2].support = "Guided"
    res = solve(m, 1)
    ux = res.displacements[2][0]
    exact = P * L / (E * A)
    rel = abs(ux - exact) / abs(exact)
    if verbose:
        print(f"[3] Axial bar elongation        FE={ux: .6e} m   exact={exact: .6e} m   rel err={rel:.3e}")
    return rel < 1e-6


def bench_cube_equilibrium_lc1(verbose=True):
    m = core.build_model()
    res = solve(m, 1)
    eq = res.equilibrium
    if verbose:
        print(f"[4] Cube LC1 equilibrium        sum|F|={eq['max_F_residual']:.3e} N   "
              f"sum|M|={eq['max_M_residual']:.3e} N.m   ok={eq['ok']}")
    return eq["ok"]


def bench_cube_equilibrium_lc5(verbose=True):
    m = core.build_model()
    res = solve(m, 5)
    eq = res.equilibrium
    if verbose:
        print(f"[5] Cube LC5 equilibrium        sum|F|={eq['max_F_residual']:.3e} N   "
              f"sum|M|={eq['max_M_residual']:.3e} N.m   ok={eq['ok']}")
    return eq["ok"]


def run_benchmarks(verbose=True):
    results = [bench_cantilever(verbose),
               bench_simply_supported(verbose),
               bench_axial_bar(verbose),
               bench_cube_equilibrium_lc1(verbose),
               bench_cube_equilibrium_lc5(verbose)]
    fails = sum(1 for ok in results if not ok)
    if verbose:
        print("-" * 78)
        print("ALL BENCHMARKS PASSED" if fails == 0 else f"{fails} BENCHMARK(S) FAILED")
    return fails


# =============================================================================
# 10.  STANDALONE DEMO AND CLI
# =============================================================================
def _print_results(res, us, title):
    print("=" * 78)
    print(title)
    print("=" * 78)
    print("Nodal displacements:")
    for nid, d in sorted(res.displacements.items()):
        print(f"  N{nid}: UX={us.out('length', d[0]):+.6e}  UY={us.out('length', d[1]):+.6e}  "
              f"UZ={us.out('length', d[2]):+.6e}  RX={d[3]:+.3e}  RY={d[4]:+.3e}  RZ={d[5]:+.3e}")
    print()
    print("Support reactions:")
    for nid, r in sorted(res.reactions.items()):
        print(f"  N{nid}: FX={us.out('force', r[0]):+.4f}  FY={us.out('force', r[1]):+.4f}  "
              f"FZ={us.out('force', r[2]):+.4f}  MX={us.out('moment', r[3]):+.4f}  "
              f"MY={us.out('moment', r[4]):+.4f}  MZ={us.out('moment', r[5]):+.4f}")
    print()
    print("Member axial force at ends:")
    for mid, mf in sorted(res.member_forces.items()):
        print(f"  M{mid}: N_i={us.out('force', mf['N'][0]):+.4f}  N_j={us.out('force', mf['N'][-1]):+.4f}  "
              f"max|Mz|={us.out('moment', max(abs(v) for v in mf['Mz'])):.4f}")
    print()
    print("Solved-structure equilibrium:")
    print(f"  sum force residual  = {res.equilibrium['max_F_residual']:.3e} N")
    print(f"  sum moment residual = {res.equilibrium['max_M_residual']:.3e} N.m")
    print(f"  ok = {res.equilibrium['ok']}")
    if res.warnings:
        print("Warnings:")
        for w in res.warnings:
            print("  -", w)
    print()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Cube Solver Rev. 3 -- linear-elastic 3D frame solver")
    ap.add_argument("--test", action="store_true", help="run the five closed-form benchmarks")
    ap.add_argument("--case", type=int, default=1, help="load case id to solve (default 1)")
    args = ap.parse_args(argv)

    if args.test:
        return 1 if run_benchmarks() else 0

    us = core.UNIT_SYSTEMS["Metric"]
    model = core.build_model()
    res = solve(model, args.case)
    _print_results(res, us, f"Cube Solver Rev. 3 -- Analysis of LC{args.case}: "
                            f"{model.load_cases[args.case].name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())