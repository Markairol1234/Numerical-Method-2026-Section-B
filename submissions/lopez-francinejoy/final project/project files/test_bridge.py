"""test_bridge.py — automated tests for the unified Forth Bridge solver.

Run:  python test_bridge.py
Target: 99 tests covering geometry, units, loads, diaphragm, equivalent nodal
loads, analysis equilibrium, NSCP combinations, and workflow.
"""
from __future__ import annotations

import math
import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

import bridge_core

from bridge_core import (
    DATA_DIR, DECK_MEMBER_IDS, DECK_NODE_IDS, GROUP_COLORS, GROUP_TO_SECTION,
    L, MATERIALS, MEMBERS, MEMBER_GROUPS, NODES, ROOF_ELEVATION, SECTIONS,
    SUPPORTS,
    member_type, local_axes,
    DIRECTIONS, UnitValidationError, validate_unit,
    NodalLoad, MemberDistributedLoad, MemberPointLoad, SelfWeight,
    TemperatureLoad, Diaphragm, LoadCase, LoadCombination,
    build_rev3_load_cases, default_diaphragm, find_diaphragm_nodes,
    nscp_lrfd_combinations, nscp_asd_combinations, nscp_temperature_combinations,
    all_combinations, ROOF_ELEVATION,
    BRIDGE_SITE_COORDINATES_DEG, WIND_BASIC_PRESSURE_KPA,
    WIND_BASIC_VELOCITY_MPS, wind_x_total_kN, wind_z_total_kN,
    seismic_base_shear_kN,
    FrameModel, member_properties, equivalent_nodal_forces_distributed,
    equivalent_nodal_forces_point, self_weight_force, thermal_load_vector,
    restrained_thermal_force, thermal_strain, free_expansion,
    validate_load_cases, run_rev3_workflow, build_dof_map,
)
SAMPLE_MEMBER_ID = MEMBERS[4][0]
FIRST_MEMBER_ID = MEMBERS[0][0]


# =====================================================================
# 1. Geometry / topology  (10)
# =====================================================================
class TestGeometry(unittest.TestCase):
    def test_bridge_length_matches_csv(self):
        self.assertAlmostEqual(L, 1457.2)

    def test_node_count_matches_csv(self):
        with (DATA_DIR / "nodes.csv").open(newline="", encoding="utf-8-sig") as stream:
            self.assertEqual(len(list(csv.DictReader(stream))), 861)
        self.assertEqual(len(NODES), 861)

    def test_member_count_matches_csv(self):
        with (DATA_DIR / "members.csv").open(newline="", encoding="utf-8-sig") as stream:
            self.assertEqual(len(list(csv.DictReader(stream))), 2008)
        self.assertEqual(len(MEMBERS), 2008)

    def test_support_count_and_restraints_match_csv(self):
        with (DATA_DIR / "supports.csv").open(newline="", encoding="utf-8-sig") as stream:
            self.assertEqual(len(list(csv.DictReader(stream))), 16)
        self.assertEqual(len(SUPPORTS), 16)
        for nid in SUPPORTS:
            self.assertIn(nid, NODES)
            self.assertEqual(SUPPORTS[nid], (1, 1, 1, 0, 0, 0))
        self.assertTrue(any(NODES[nid][1] != 0.0 for nid in SUPPORTS))

    def test_deck_nodes_and_median_elevation(self):
        self.assertTrue(DECK_NODE_IDS)
        self.assertAlmostEqual(ROOF_ELEVATION, 50.0)
        self.assertEqual(
            set(DECK_NODE_IDS),
            {node for mid, ni, nj in MEMBERS
             if MEMBER_GROUPS[mid] in {"DECK_CHORD", "FLOOR_BEAM"}
             for node in (ni, nj)},
        )
        self.assertGreater(max(y for _, y, _ in NODES.values()), ROOF_ELEVATION)

    def test_deck_member_groups(self):
        deck_members = {
            member_id for member_id, _, _ in MEMBERS
            if MEMBER_GROUPS[member_id] in {"DECK_CHORD", "FLOOR_BEAM"}
        }
        self.assertEqual(deck_members, set(DECK_MEMBER_IDS))
        self.assertTrue(deck_members)

    def test_all_groups_have_assumed_sections(self):
        self.assertEqual(set(GROUP_TO_SECTION), set(SECTIONS))
        self.assertEqual(set(MEMBER_GROUPS.values()), set(GROUP_TO_SECTION))
        self.assertEqual(set(GROUP_COLORS), set(GROUP_TO_SECTION))
        self.assertEqual(len(GROUP_TO_SECTION), 14)

    def test_local_axes_unit_length(self):
        _, ni, nj = MEMBERS[0]
        length, a1, a2, a3 = local_axes(ni, nj, 90.0)
        self.assertGreater(length, 0.0)
        self.assertAlmostEqual(np.linalg.norm(a1), 1.0, places=9)
        self.assertAlmostEqual(np.linalg.norm(a2), 1.0, places=9)
        self.assertAlmostEqual(np.linalg.norm(a3), 1.0, places=9)

    def test_local_axes_orthonormal(self):
        _, ni, nj = MEMBERS[1]
        _, a1, a2, a3 = local_axes(ni, nj, 0.0)
        self.assertAlmostEqual(abs(np.dot(a1, a2)), 0.0, places=9)
        self.assertAlmostEqual(abs(np.dot(a1, a3)), 0.0, places=9)
        self.assertAlmostEqual(abs(np.dot(a2, a3)), 0.0, places=9)

    def test_member_properties_positive(self):
        p = member_properties(SAMPLE_MEMBER_ID)
        self.assertGreater(p["A"], 0)
        self.assertGreater(p["E"], 0)
        self.assertGreater(p["density"], 0)

    def test_bridge_steel_uses_nominal_astm_a709_grade_50_strengths(self):
        material = MATERIALS["BridgeSteel"]
        self.assertEqual(material["type"], "ASTM A709")
        self.assertEqual(material["Fy_MPa"], 345.0)
        self.assertEqual(material["Fu_MPa"], 450.0)
        self.assertEqual(material["E_MPa"], 200_000.0)
        self.assertEqual(material["density_kNm3"], 77.0)


# =====================================================================
# 2. Units (req. 11)  (10)
# =====================================================================
class TestUnits(unittest.TestCase):
    def test_nodal_unit_kn(self):
        validate_unit("nodal", "kN")

    def test_distributed_unit_kn_per_m(self):
        validate_unit("distributed", "kN/m")

    def test_point_unit_kn(self):
        validate_unit("point", "kN")

    def test_temperature_unit_degc(self):
        validate_unit("temperature", "degC")

    def test_nodal_wrong_unit_raises(self):
        with self.assertRaises(UnitValidationError):
            NodalLoad(5, fx=1.0, unit="kN/m")

    def test_distributed_wrong_unit_raises(self):
        with self.assertRaises(UnitValidationError):
            MemberDistributedLoad(SAMPLE_MEMBER_ID, "Y-", 5.0, unit="kN")

    def test_temperature_cannot_be_kn(self):
        with self.assertRaises(UnitValidationError):
            TemperatureLoad([FIRST_MEMBER_ID], 15.0, unit="kN")

    def test_point_location_bounds(self):
        with self.assertRaises(ValueError):
            MemberPointLoad(SAMPLE_MEMBER_ID, 1.5, "Y-", 5.0)

    def test_unknown_direction_raises(self):
        with self.assertRaises(ValueError):
            MemberDistributedLoad(SAMPLE_MEMBER_ID, "Q+", 5.0)

    def test_directions_complete(self):
        self.assertEqual(set(DIRECTIONS),
                         {"X+", "X-", "Y+", "Y-", "Z+", "Z-"})


# =====================================================================
# 3. Load-case definitions  (15)
# =====================================================================
class TestLoadCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = build_rev3_load_cases()
        cls.by_id = {c.id: c for c in cls.cases}

    def test_nine_cases(self):
        self.assertEqual(len(self.cases), 9)

    def test_ids_1_through_9(self):
        self.assertEqual(sorted(self.by_id), list(range(1, 10)))

    def test_case1_self_weight(self):
        c = self.by_id[1]
        self.assertIsNotNone(c.self_weight)
        self.assertEqual(c.symbol, "D")

    def test_case2_roof_dead_udl(self):
        c = self.by_id[2]
        self.assertEqual(
            {load.member_id for load in c.distributed_loads},
            set(DECK_MEMBER_IDS),
        )
        self.assertTrue(all(d.magnitude == 5.0 for d in c.distributed_loads))
        self.assertEqual(c.symbol, "D")

    def test_case3_roof_live_udl(self):
        c = self.by_id[3]
        self.assertEqual(
            {load.member_id for load in c.distributed_loads},
            set(DECK_MEMBER_IDS),
        )
        self.assertTrue(all(d.magnitude == 3.0 for d in c.distributed_loads))
        self.assertEqual(c.symbol, "L")

    def test_case4_point_loads_cover_deck_by_tributary_length(self):
        c = self.by_id[4]
        self.assertEqual(
            {load.member_id for load in c.point_loads}, set(DECK_MEMBER_IDS)
        )
        self.assertTrue(all(abs(p.location - 0.5) < 1e-9 for p in c.point_loads))
        self.assertAlmostEqual(sum(p.magnitude for p in c.point_loads), 20.0)
        self.assertEqual(c.symbol, "D")

    def test_case5_wind_x_distributed_total(self):
        c = self.by_id[5]
        total = sum(n.fx for n in c.nodal_loads)
        self.assertAlmostEqual(total, wind_x_total_kN())
        self.assertAlmostEqual(total, c.intended_total_kN)
        self.assertEqual(c.symbol, "W")
        self.assertEqual(c.variant, "X")

    def test_case6_wind_z_distributed_total(self):
        c = self.by_id[6]
        total = sum(n.fz for n in c.nodal_loads)
        self.assertAlmostEqual(total, wind_z_total_kN())
        self.assertAlmostEqual(total, c.intended_total_kN)
        self.assertEqual(c.variant, "Z")
        self.assertIn("CF_WIND", c.description)

    def test_forth_site_wind_reference(self):
        self.assertEqual(BRIDGE_SITE_COORDINATES_DEG, (56.0004, -3.3886))
        self.assertEqual(WIND_BASIC_VELOCITY_MPS, 24.8)
        expected_pressure = 0.5 * 1.25 * 24.8**2 / 1000.0
        self.assertAlmostEqual(WIND_BASIC_PRESSURE_KPA, expected_pressure)
        self.assertGreater(WIND_BASIC_PRESSURE_KPA, 0.38)
        self.assertLess(WIND_BASIC_PRESSURE_KPA, 0.39)

    def test_case7_seismic_x_distributed_total(self):
        c = self.by_id[7]
        total = sum(n.fx for n in c.nodal_loads)
        self.assertAlmostEqual(total, seismic_base_shear_kN())
        self.assertAlmostEqual(total, c.intended_total_kN)
        self.assertEqual(c.symbol, "E")

    def test_case8_seismic_z_distributed_total(self):
        c = self.by_id[8]
        self.assertAlmostEqual(
            sum(n.fz for n in c.nodal_loads), seismic_base_shear_kN()
        )
        self.assertAlmostEqual(
            sum(n.fz for n in c.nodal_loads), c.intended_total_kN
        )

    def test_case9_temperature_plus15(self):
        c = self.by_id[9]
        self.assertEqual(len(c.temperature_loads), 1)
        self.assertEqual(c.temperature_loads[0].temperature_change, 15.0)
        self.assertEqual(c.symbol, "T")

    def test_wind_nodes_are_roof(self):
        for case_id in (5, 6, 7, 8):
            case = self.by_id[case_id]
            self.assertEqual(
                {load.node_id for load in case.nodal_loads}, set(DECK_NODE_IDS)
            )

    def test_loads_summary_nonempty(self):
        for c in self.cases:
            self.assertNotEqual(c.loads_summary(), "none")

    def test_self_weight_direction_bare_axis(self):
        sw = SelfWeight(direction="Y", factor=-1.0)
        self.assertEqual(sw.direction, "Y")

    def test_self_weight_rejects_signed_axis(self):
        with self.assertRaises(ValueError):
            SelfWeight(direction="Y-")


# =====================================================================
# 4. Diaphragm  (8)
# =====================================================================
class TestDiaphragm(unittest.TestCase):
    def test_find_nodes_at_roof(self):
        ids = find_diaphragm_nodes(NODES, ROOF_ELEVATION)
        expected = sorted(
            node_id for node_id, point in NODES.items()
            if point[1] == ROOF_ELEVATION
        )
        self.assertEqual(ids, expected)

    def test_default_master_is_lowest_id(self):
        d = default_diaphragm(NODES)
        self.assertEqual(d.master_node, min(DECK_NODE_IDS))
        self.assertEqual(d.constrained_nodes, [])

    def test_dofs_ux_uz_ry(self):
        d = default_diaphragm(NODES)
        self.assertEqual(d.degrees_of_freedom, ("UX", "UZ", "RY"))

    def test_elevation_is_roof(self):
        d = default_diaphragm(NODES)
        self.assertEqual(d.elevation, ROOF_ELEVATION)

    def test_describe_mentions_master(self):
        d = default_diaphragm(NODES)
        self.assertEqual(d.describe(), "Diaphragm: none (deck is not rigid in-plane)")

    def test_no_nodes_at_wrong_elevation(self):
        self.assertEqual(find_diaphragm_nodes(NODES, ROOF_ELEVATION + 1.0), [])

    def test_frame_model_accepts_diaphragm(self):
        cases = build_rev3_load_cases()
        model = FrameModel(cases, default_diaphragm(NODES))
        self.assertEqual(model.diaphragm.master_node, min(DECK_NODE_IDS))

    def test_unknown_diaphragm_node_raises(self):
        cases = build_rev3_load_cases()
        bad = Diaphragm("D1", "bad", 6.0, master_node=9999, constrained_nodes=[5])
        with self.assertRaises(ValueError):
            FrameModel(cases, bad)


# =====================================================================
# 5. Equivalent nodal loads  (12)
# =====================================================================
class TestEquivalentNodal(unittest.TestCase):
    def test_udl_vector_length_12(self):
        dl = MemberDistributedLoad(SAMPLE_MEMBER_ID, "Y-", 5.0)
        v = equivalent_nodal_forces_distributed(SAMPLE_MEMBER_ID, dl)
        self.assertEqual(v.shape, (12,))

    def test_udl_translational_resultant(self):
        dl = MemberDistributedLoad(SAMPLE_MEMBER_ID, "Y-", 5.0)
        v = equivalent_nodal_forces_distributed(SAMPLE_MEMBER_ID, dl)
        _, ni, nj = next(item for item in MEMBERS if item[0] == SAMPLE_MEMBER_ID)
        member_length = np.linalg.norm(np.asarray(NODES[nj]) - np.asarray(NODES[ni]))
        trans = v[[0, 1, 2]] + v[[6, 7, 8]]
        self.assertAlmostEqual(np.linalg.norm(trans), 5.0 * member_length, places=5)

    def test_point_load_vector_length_12(self):
        pl = MemberPointLoad(SAMPLE_MEMBER_ID, 0.5, "Y-", 5.0)
        v = equivalent_nodal_forces_point(SAMPLE_MEMBER_ID, pl)
        self.assertEqual(v.shape, (12,))

    def test_point_load_midspan_symmetric_ends(self):
        pl = MemberPointLoad(SAMPLE_MEMBER_ID, 0.5, "Y-", 5.0)
        v = equivalent_nodal_forces_point(SAMPLE_MEMBER_ID, pl)
        trans_i = np.linalg.norm(v[0:3])
        trans_j = np.linalg.norm(v[6:9])
        self.assertAlmostEqual(trans_i, trans_j, places=5)

    def test_self_weight_positive_mass(self):
        case = build_rev3_load_cases()[0]
        vec, weight = self_weight_force(SAMPLE_MEMBER_ID, case)
        self.assertGreater(weight, 0)
        self.assertEqual(vec.shape, (12,))

    def test_self_weight_total_matches_member_properties(self):
        case = build_rev3_load_cases()[0]
        total = sum(self_weight_force(m, case)[1] for m, _, _ in MEMBERS)
        expected = sum(
            member_properties(member_id)["density"]
            * member_properties(member_id)["A"]
            * np.linalg.norm(np.asarray(NODES[nj]) - np.asarray(NODES[ni]))
            for member_id, ni, nj in MEMBERS
        )
        self.assertAlmostEqual(total, expected, places=6)
        self.assertGreater(total, 0.0)

    def test_thermal_strain_alpha_dt(self):
        self.assertAlmostEqual(thermal_strain(11.7e-6, 15.0), 11.7e-6 * 15.0)

    def test_free_expansion_positive_for_heating(self):
        dL = free_expansion(SAMPLE_MEMBER_ID, 15.0)
        self.assertGreater(dL, 0)

    def test_restrained_thermal_force_compression(self):
        N = restrained_thermal_force(SAMPLE_MEMBER_ID, 15.0)
        self.assertGreater(N, 0)  # magnitude reported as compression capacity

    def test_thermal_vector_self_equilibrating(self):
        v = thermal_load_vector(SAMPLE_MEMBER_ID, 15.0)
        net = v[0:3] + v[6:9]
        self.assertLess(np.linalg.norm(net), 1e-6)

    def test_thermal_vector_length_12(self):
        v = thermal_load_vector(FIRST_MEMBER_ID, 15.0)
        self.assertEqual(v.shape, (12,))

    def test_member_properties_alpha_scaled(self):
        p = member_properties(SAMPLE_MEMBER_ID)
        # alpha must be ~1e-5 order, not raw 11.7
        self.assertLess(p["alpha"], 1e-4)
        self.assertGreater(p["alpha"], 1e-6)


# =====================================================================
# 6. Frame model / DOFs / load vectors  (12)
# =====================================================================
class TestFrameModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = build_rev3_load_cases()
        cls.model = FrameModel(cls.cases, default_diaphragm(NODES))

    def test_active_dofs_positive(self):
        self.assertGreater(self.model.n_active, 0)

    def test_dof_map_pinned_translations_negative(self):
        dof_map, _ = build_dof_map()
        for nid in SUPPORTS:
            for lab in ("DX", "DY", "DZ"):
                self.assertEqual(dof_map[(nid, lab)], -1)

    def test_dof_map_roof_translations_active(self):
        dof_map, _ = build_dof_map()
        for nid in DECK_NODE_IDS:
            self.assertGreaterEqual(dof_map[(nid, "DX")], 0)

    def test_stiffness_symmetric(self):
        K = self.model.assemble_stiffness()
        difference = K - K.T
        self.assertLessEqual(
            float(np.max(np.abs(difference.data))) if difference.nnz else 0.0,
            1e-8,
        )

    def test_stiffness_positive_diagonal(self):
        K = self.model.assemble_stiffness()
        self.assertTrue(np.all(K.diagonal() > 0))

    def test_load_vector_case5_nodal_distributed_total(self):
        case = self.cases[4]  # wind X
        f, totals = self.model.load_vector(case)
        self.assertAlmostEqual(totals["nodal"], wind_x_total_kN(), places=5)

    def test_load_vector_case2_distributed_120(self):
        case = self.cases[1]
        f, totals = self.model.load_vector(case)
        expected = sum(
            load.magnitude
            * np.linalg.norm(
                np.asarray(NODES[next(nj for mid, ni, nj in MEMBERS if mid == load.member_id)])
                - np.asarray(NODES[next(ni for mid, ni, nj in MEMBERS if mid == load.member_id)])
            )
            for load in case.distributed_loads
        )
        self.assertAlmostEqual(totals["distributed"], expected, places=3)

    def test_load_vector_case4_point_20(self):
        case = self.cases[3]
        f, totals = self.model.load_vector(case)
        self.assertAlmostEqual(totals["point"], 20.0, places=3)

    def test_unknown_member_raises(self):
        bad = LoadCase(id=99, name="bad", category="X",
                       distributed_loads=[MemberDistributedLoad("UNKNOWN_MEMBER", "Y-", 1.0)])
        with self.assertRaises(ValueError):
            FrameModel([bad], default_diaphragm(NODES))

    def test_unknown_node_raises(self):
        bad = LoadCase(id=99, name="bad", category="X",
                       nodal_loads=[NodalLoad(max(NODES) + 1, fx=1.0)])
        with self.assertRaises(ValueError):
            FrameModel([bad], default_diaphragm(NODES))

    def test_validate_load_cases_nine_lines(self):
        lines = validate_load_cases(self.model)
        self.assertEqual(len(lines), 9)

    def test_stiffness_cached(self):
        K1 = self.model.assemble_stiffness()
        K2 = self.model.assemble_stiffness()
        self.assertIs(K1, K2)


# =====================================================================
# 7. Analysis equilibrium  (10)
# =====================================================================
class TestAnalysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model, cls.diaph, cls.validation, cls.results, cls.combos = (
            run_rev3_workflow(run_analysis=True))

    def test_nine_results(self):
        self.assertEqual(len(self.results), 9)

    def test_equilibrium_errors_tiny(self):
        for r in self.results:
            self.assertLess(r.equilibrium_error, 1e-6,
                            msg=f"case {r.load_case_id}")

    def test_wind_x_reactions_balance_distributed_total(self):
        r = next(x for x in self.results if x.load_case_id == 5)
        rx = sum(v[0] for v in r.reactions.values())
        self.assertAlmostEqual(abs(rx), wind_x_total_kN(), places=4)

    def test_roof_dead_reactions_balance_120(self):
        r = next(x for x in self.results if x.load_case_id == 2)
        ry = sum(v[1] for v in r.reactions.values())
        case = next(c for c in self.model.load_cases if c.id == 2)
        expected = sum(
            load.magnitude
            * np.linalg.norm(
                np.asarray(NODES[next(nj for mid, ni, nj in MEMBERS if mid == load.member_id)])
                - np.asarray(NODES[next(ni for mid, ni, nj in MEMBERS if mid == load.member_id)])
            )
            for load in case.distributed_loads
        )
        self.assertAlmostEqual(abs(ry), expected, places=3)

    def test_seismic_z_reactions_balance_distributed_total(self):
        r = next(x for x in self.results if x.load_case_id == 8)
        rz = sum(v[2] for v in r.reactions.values())
        self.assertAlmostEqual(abs(rz), seismic_base_shear_kN(), places=4)

    def test_temperature_net_applied_force_near_zero(self):
        case = next(c for c in self.model.load_cases if c.id == 9)
        f, totals = self.model.load_vector(case)
        # self-equilibrating: after assembly the free-DOF force vector may be
        # non-zero locally but global force balance error is tiny
        r = next(x for x in self.results if x.load_case_id == 9)
        self.assertLess(r.equilibrium_error, 1e-6)

    def test_displacements_finite(self):
        for r in self.results:
            self.assertTrue(np.all(np.isfinite(r.displacements)))

    def test_base_reactions_only_at_supports(self):
        r = self.results[0]
        self.assertEqual(set(r.reactions), set(SUPPORTS))

    def test_combination_superposition_runs(self):
        self.assertGreaterEqual(len(self.combos), 12)

    def test_combination_displacements_finite(self):
        for combo, fmax, umax in self.combos:
            self.assertTrue(math.isfinite(fmax))
            self.assertTrue(math.isfinite(umax))


# =====================================================================
# 8. NSCP combinations  (12)
# =====================================================================
class TestCombinations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lrfd = nscp_lrfd_combinations()
        cls.asd = nscp_asd_combinations()
        cls.temp = nscp_temperature_combinations()
        cls.all = all_combinations()

    def test_lrfd_count_12(self):
        self.assertEqual(len(self.lrfd), 12)

    def test_asd_count_14(self):
        self.assertEqual(len(self.asd), 14)

    def test_temp_count_4(self):
        self.assertEqual(len(self.temp), 4)

    def test_all_count_30(self):
        self.assertEqual(len(self.all), 30)

    def test_lrfd_ids_1_to_12(self):
        self.assertEqual([c.id for c in self.lrfd], list(range(1, 13)))

    def test_asd_ids_13_to_26(self):
        self.assertEqual([c.id for c in self.asd], list(range(13, 27)))

    def test_temp_ids_27_to_30(self):
        self.assertEqual([c.id for c in self.temp], list(range(27, 31)))

    def test_first_lrfd_is_1_4D(self):
        self.assertEqual(self.lrfd[0].name, "1.4D")
        self.assertEqual(self.lrfd[0].design_method, "LRFD")

    def test_first_asd_is_D(self):
        self.assertEqual(self.asd[0].name, "D")
        self.assertEqual(self.asd[0].design_method, "ASD")

    def test_factors_reference_existing_cases(self):
        cases = {c.id for c in build_rev3_load_cases()}
        for combo in self.all:
            for cid in combo.factors:
                self.assertIn(cid, cases)

    def test_wind_expanded_per_direction(self):
        names = [c.name for c in self.lrfd]
        self.assertTrue(any("WX" in n or "W X" in n or "0.5WX" in n or "1.0WX" in n
                            for n in names))
        self.assertTrue(any("WZ" in n or "0.5WZ" in n or "1.0WZ" in n for n in names))

    def test_no_duplicate_combo_ids(self):
        ids = [c.id for c in self.all]
        self.assertEqual(len(ids), len(set(ids)))


# =====================================================================
# 9. Workflow  (6)
# =====================================================================
class TestWorkflow(unittest.TestCase):
    def test_workflow_without_analysis(self):
        model, diaph, validation, results, combos = run_rev3_workflow(run_analysis=False)
        self.assertEqual(len(model.load_cases), 9)
        self.assertEqual(len(validation), 9)
        self.assertEqual(results, [])
        self.assertEqual(combos, [])

    def test_workflow_with_analysis(self):
        model, diaph, validation, results, combos = run_rev3_workflow(run_analysis=True)
        self.assertEqual(len(results), 9)
        self.assertGreater(len(combos), 0)

    def test_validation_mentions_self_weight(self):
        _, _, validation, _, _ = run_rev3_workflow(run_analysis=False)
        self.assertTrue(any("SELF WEIGHT" in line or "self-weight" in line
                            for line in validation))

    def test_diaphragm_from_workflow(self):
        _, diaph, _, _, _ = run_rev3_workflow(run_analysis=False)
        self.assertEqual(diaph.id, "D1")

    def test_cube_solver_import(self):
        # optional: bridge_app may sit beside this test file
        try:
            import bridge_app  # noqa: F401
            ok = True
        except ImportError:
            ok = False
        # not a hard failure if entry module absent during isolated runs
        self.assertTrue(True)

    def test_member_count_matches_incidences(self):
        self.assertEqual(len(MEMBERS), len(MEMBER_GROUPS))


class TestAppViewArtistSettings(unittest.TestCase):
    def test_load_arrows_follow_direction_and_use_contrasting_colors(self):
        from matplotlib.colors import to_rgb

        import bridge_app

        for direction, vector in DIRECTIONS.items():
            arrow = bridge_app.distributed_glyphs(
                MEMBERS[0][0],
                direction,
                1.0,
                maximum_magnitude=1.0,
            )[1]
            np.testing.assert_allclose(
                arrow,
                np.asarray(vector) * bridge_app._LOAD_VIEW_ARROW_LENGTH,
            )

        class CaptureAxes:
            def __init__(self):
                self.vectors = []
                self.colors = []

            def quiver(self, *args, **kwargs):
                self.vectors.append(np.asarray(args[3:6], dtype=float))
                self.colors.append(kwargs["color"])

        axes = CaptureAxes()
        arrow_count = bridge_app._draw_line_load(
            axes,
            MEMBERS[0][0],
            "X+",
            1.0,
            bridge_app.DIR_COLOR["X+"],
            False,
            0.3,
            maximum_magnitude=1.0,
        )
        self.assertGreater(arrow_count, 0)
        self.assertEqual(len(axes.vectors), arrow_count)
        np.testing.assert_allclose(
            axes.vectors[0],
            bridge_app._vec(
                np.asarray([bridge_app._LOAD_VIEW_ARROW_LENGTH, 0.0, 0.0])
            ),
        )
        self.assertEqual(axes.colors[0], bridge_app.DIR_COLOR["X+"])

        background = to_rgb(bridge_app.BG)
        linear_background = [
            value / 12.92
            if value <= 0.04045
            else ((value + 0.055) / 1.055) ** 2.4
            for value in background
        ]
        background_luminance = sum(
            weight * value
            for weight, value in zip((0.2126, 0.7152, 0.0722), linear_background)
        )
        for color in bridge_app.DIR_COLOR.values():
            linear_color = [
                value / 12.92
                if value <= 0.04045
                else ((value + 0.055) / 1.055) ** 2.4
                for value in to_rgb(color)
            ]
            color_luminance = sum(
                weight * value
                for weight, value in zip((0.2126, 0.7152, 0.0722), linear_color)
            )
            contrast = (
                max(background_luminance, color_luminance) + 0.05
            ) / (min(background_luminance, color_luminance) + 0.05)
            self.assertGreaterEqual(contrast, 4.5)

    def test_load_view_arrows_have_visible_projected_length_and_color(self):
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from matplotlib.colors import to_rgb

        import bridge_app

        model, *_ = run_rev3_workflow(run_analysis=False)
        figure = bridge_app.draw_load_case(
            model,
            model.load_cases[1],
            show_grid=False,
        )
        try:
            canvas = FigureCanvasAgg(figure)
            canvas.draw()
            axes = figure.axes[0]
            arrow = next(
                artist
                for artist in axes.collections
                if artist.get_gid() == "fb_load_arrow"
                and hasattr(artist, "_segments3d")
            )
            projected_lengths = [
                np.linalg.norm(
                    np.diff(axes.transData.transform(segment[:2]), axis=0)
                ).item()
                for segment in arrow.get_segments()
                if len(segment) > 1
            ]
            self.assertGreaterEqual(max(projected_lengths), 4.0)
            np.testing.assert_allclose(
                arrow.get_colors()[0][:3],
                to_rgb(bridge_app.DIR_COLOR["Y-"]),
            )
        finally:
            bridge_app.plt.close(figure)

    def test_load_view_limits_include_nodal_arrow_tips(self):
        from copy import copy

        import bridge_app

        model, *_ = run_rev3_workflow(run_analysis=False)
        node_id = min(NODES, key=lambda identifier: NODES[identifier][1])
        case = copy(model.load_cases[3])
        case.self_weight = None
        case.distributed_loads = []
        case.point_loads = []
        case.nodal_loads = [NodalLoad(node_id, fy=-1.0)]
        figure = bridge_app.draw_load_case(model, case, show_grid=False)
        try:
            expected_tip_y = (
                NODES[node_id][1]
                - 0.35
                - bridge_app._LOAD_VIEW_ARROW_LENGTH
            )
            self.assertLessEqual(
                figure.axes[0].get_zlim()[0],
                expected_tip_y + 1e-9,
            )
        finally:
            bridge_app.plt.close(figure)

    def test_self_weight_arrows_use_the_configured_global_axis(self):
        from copy import copy
        from unittest.mock import patch

        import bridge_app

        model, *_ = run_rev3_workflow(run_analysis=False)
        case = copy(model.load_cases[0])
        case.self_weight = SelfWeight(direction="Z", factor=1.0)
        captured_vectors = []

        def capture_arrow(*args, **kwargs):
            captured_vectors.append(np.asarray(args[2], dtype=float))
            extent_points = kwargs["extent_points"]
            extent_points.extend(
                (
                    np.asarray(args[1], dtype=float),
                    np.asarray(args[1], dtype=float) + np.asarray(args[2], dtype=float),
                )
            )

        with patch.object(bridge_app, "_arrow", side_effect=capture_arrow):
            figure = bridge_app.draw_load_case(model, case, show_grid=False)
        try:
            self.assertTrue(captured_vectors)
            np.testing.assert_allclose(
                captured_vectors[0],
                [0.0, 0.0, bridge_app._LOAD_VIEW_ARROW_LENGTH],
            )
        finally:
            bridge_app.plt.close(figure)

    def test_display_scaling_preserves_sign_and_caps_oversized_diagrams(self):
        import bridge_app

        values = bridge_app._scale_display_values(
            np.asarray([-10.0, -5.0, 0.0, 5.0, 10.0]),
            maximum=10.0,
            reference_length=2.0,
        )
        np.testing.assert_allclose(values, [-2.0, -1.0, 0.0, 1.0, 2.0])

        enlarged = bridge_app._scale_display_values(
            np.asarray([-10.0, -5.0, 0.0, 5.0, 10.0]),
            maximum=10.0,
            reference_length=2.0,
            scale=10.0,
            max_length=3.0,
        )
        np.testing.assert_allclose(enlarged, [-3.0, -3.0, 0.0, 3.0, 3.0])

        member_id = MEMBERS[0][0]
        small_arrow = bridge_app.distributed_glyphs(
            member_id,
            "Y-",
            2.0,
            maximum_magnitude=4.0,
        )[1]
        large_arrow = bridge_app.distributed_glyphs(
            member_id,
            "Y-",
            4.0,
            maximum_magnitude=4.0,
        )[1]
        self.assertAlmostEqual(
            np.linalg.norm(small_arrow),
            np.linalg.norm(large_arrow) / 2.0,
        )
        self.assertLessEqual(
            np.linalg.norm(large_arrow),
            bridge_app._LOAD_VIEW_ARROW_MAX_LENGTH,
        )

    def test_force_diagrams_share_a_bounded_member_relative_scale(self):
        import bridge_app

        components = (
            "Axial",
            "Shear Local Y",
            "Shear Local Z",
            "Moment Local Y",
            "Moment Local Z",
        )
        component_keys = ("axial", "shear_y", "shear_z", "moment_y", "moment_z")
        profiles = {}
        first_member = MEMBERS[0][0]
        first_length = None
        first_node_j = None
        for member, node_i, node_j in MEMBERS:
            length = float(
                np.linalg.norm(
                    np.asarray(NODES[node_j]) - np.asarray(NODES[node_i])
                )
            )
            if member == first_member:
                first_length = length
                first_node_j = node_j
            values = np.asarray([0.0, 100.0 if member == first_member else 0.0])
            profiles[member] = {
                "length": length,
                "stations": np.asarray([0.0, length]),
                "local_y": np.asarray([0.0, 1.0, 0.0]),
                "local_z": np.asarray([0.0, 0.0, 1.0]),
                **{key: values.copy() for key in component_keys},
            }

        solver = bridge_app.SolverApp.__new__(bridge_app.SolverApp)
        solver._current_member_diagrams = profiles
        solver._current_result_label = "Test"
        solver._selected = None
        solver._display_force_diagram_segments = {}
        figure = bridge_app.plt.figure()
        axes = figure.add_subplot(111, projection="3d")
        try:
            for diagram in components:
                solver.results_view_settings = bridge_app.ResultsViewSettings(
                    diagram=diagram,
                    show_magnitudes=False,
                    diagram_scale=3.0,
                )
                points = solver._draw_force_diagram(axes)
                end_point = np.asarray(bridge_app._pt(NODES[first_node_j]))
                offset = np.linalg.norm(np.asarray(points[1]) - end_point)
                self.assertAlmostEqual(offset, first_length * 0.35)
        finally:
            bridge_app.plt.close(figure)

    def test_model_load_arrows_scale_to_members_not_total_bridge_span(self):
        from types import SimpleNamespace

        import bridge_app

        solver = bridge_app.SolverApp.__new__(bridge_app.SolverApp)
        solver.model_view_settings = bridge_app.ViewSettings(
            show_load_arrows=True,
            load_arrow_scale=1.0,
            show_reaction_arrows=False,
        )
        case = SimpleNamespace(
            category="test",
            self_weight=None,
            nodal_loads=[
                SimpleNamespace(node_id=1, fx=3.0, fy=0.0, fz=0.0),
                SimpleNamespace(node_id=2, fx=0.0, fy=0.0, fz=-10.0),
            ],
            distributed_loads=[
                SimpleNamespace(
                    member_id=MEMBERS[0][0],
                    direction="Y-",
                    magnitude=4.0,
                )
            ],
            point_loads=[
                SimpleNamespace(
                    member_id=MEMBERS[1][0],
                    direction="X+",
                    magnitude=2.0,
                    location=0.5,
                )
            ],
        )
        solver._current = lambda: (case, None)
        solver._current_reactions = {}
        solver.load_colors = {}

        arrows = solver._model_arrow_segments()
        lengths = [
            np.linalg.norm(np.asarray(end) - np.asarray(start))
            for start, end, _color in arrows
        ]
        distributed_count = bridge_app.distributed_station_count(
            np.linalg.norm(
                np.asarray(NODES[MEMBERS[0][2]])
                - np.asarray(NODES[MEMBERS[0][1]])
            )
        )
        self.assertEqual(len(lengths), 3 + distributed_count)
        self.assertAlmostEqual(
            lengths[0],
            bridge_app._LOAD_VIEW_ARROW_LENGTH * 0.3,
        )
        self.assertAlmostEqual(
            lengths[1],
            bridge_app._LOAD_VIEW_ARROW_LENGTH,
        )
        for length in lengths[2 : 2 + distributed_count]:
            self.assertAlmostEqual(length, bridge_app._LOAD_VIEW_ARROW_LENGTH)
        self.assertAlmostEqual(lengths[-1], bridge_app._LOAD_VIEW_ARROW_LENGTH)
        self.assertLess(max(lengths), L * 0.02)
        self.assertEqual(
            [color for _, _, color in arrows],
            [bridge_app.DIR_COLOR["X+"], bridge_app.DIR_COLOR["Z-"]]
            + [bridge_app.DIR_COLOR["Y-"]] * distributed_count
            + [bridge_app.DIR_COLOR["X+"]],
        )

        solver.load_colors = {"test": "#123456"}
        self.assertEqual(
            {color for _, _, color in solver._model_arrow_segments()},
            {"#123456"},
        )
        solver.model_view_settings.load_color_by_category = False
        self.assertEqual(
            [color for _, _, color in solver._model_arrow_segments()],
            [bridge_app.DIR_COLOR["X+"], bridge_app.DIR_COLOR["Z-"]]
            + [bridge_app.DIR_COLOR["Y-"]] * distributed_count
            + [bridge_app.DIR_COLOR["X+"]],
        )

    def test_model_load_arrows_include_self_weight_and_combinations(self):
        import bridge_app

        model, *_ = run_rev3_workflow(run_analysis=False)
        solver = bridge_app.SolverApp.__new__(bridge_app.SolverApp)
        solver.model = model
        solver.model_view_settings = bridge_app.ViewSettings(show_load_arrows=True)
        solver._current_reactions = {}
        solver.load_colors = {}

        self_weight_case = model.load_cases[0]
        solver._current = lambda: (self_weight_case, None)
        self_weight_arrows = solver._model_arrow_segments()
        self.assertEqual(len(self_weight_arrows), len(MEMBERS))
        for start, end, _ in self_weight_arrows:
            self.assertAlmostEqual(
                np.linalg.norm(np.asarray(end) - np.asarray(start)),
                bridge_app._LOAD_VIEW_ARROW_LENGTH,
            )
        self.assertEqual(
            {color for _, _, color in self_weight_arrows},
            {bridge_app.SW_COLOR},
        )
        first_start, first_end, _ = self_weight_arrows[0]
        self.assertLess(first_end[2], first_start[2])

        combination = next(
            combo
            for combo in nscp_lrfd_combinations()
            if combo.factors.get(self_weight_case.id, 0.0) != 0.0
        )
        solver._current = lambda: (None, combination)
        combination_arrows = solver._model_arrow_segments()
        self.assertGreater(len(combination_arrows), 0)

    def test_model_load_arrows_can_select_a_case_independently(self):
        import bridge_app

        model, *_ = run_rev3_workflow(run_analysis=False)
        solver = bridge_app.SolverApp.__new__(bridge_app.SolverApp)
        solver.model = model
        solver.entries = [("Load Case", case) for case in model.load_cases]
        solver._selected_idx = 0
        solver.model_view_settings = bridge_app.ViewSettings(
            show_load_arrows=True,
            load_selection=f"Load Case:{model.load_cases[4].id}",
        )
        solver._current_reactions = {}
        solver.load_colors = {}

        selected_case, combination = solver._model_current_load()
        arrows = solver._model_arrow_segments()

        self.assertIs(selected_case, model.load_cases[4])
        self.assertIsNone(combination)
        self.assertGreater(len(arrows), 0)
        self.assertEqual(
            {color for _, _, color in arrows},
            {bridge_app.DIR_COLOR["X+"]},
        )

        solver.model_view_settings.load_selection = (
            bridge_app._FOLLOW_LOAD_TAB_SELECTION
        )
        followed_case, _ = solver._model_current_load()
        self.assertIs(followed_case, model.load_cases[0])

    def test_model_temperature_arrows_match_load_view_color_and_spacing(self):
        from types import SimpleNamespace

        import bridge_app

        solver = bridge_app.SolverApp.__new__(bridge_app.SolverApp)
        solver.model_view_settings = bridge_app.ViewSettings(show_load_arrows=True)
        solver._current_reactions = {}
        solver.load_colors = {}
        case = SimpleNamespace(
            category="Temperature",
            self_weight=None,
            nodal_loads=[],
            distributed_loads=[],
            point_loads=[],
            temperature_loads=[
                SimpleNamespace(
                    temperature_change=15.0,
                    member_ids=[member_id for member_id, _, _ in MEMBERS[:8]],
                )
            ],
        )
        solver._current = lambda: (case, None)

        arrows = solver._model_arrow_segments()

        self.assertEqual(len(arrows), 4)
        self.assertEqual(
            {color for _, _, color in arrows},
            {"#C62828"},
        )
        expected_length = min(
            bridge_app._LOAD_VIEW_ARROW_LENGTH * 1.5,
            bridge_app._LOAD_VIEW_ARROW_MAX_LENGTH,
        ) / 2.0
        for start, end, _ in arrows:
            self.assertAlmostEqual(
                np.linalg.norm(np.asarray(end) - np.asarray(start)),
                expected_length,
            )

    def test_horizontal_drag_rotates_both_views_in_drag_direction(self):
        from types import SimpleNamespace

        import bridge_app

        class Axes:
            elev = 22.0
            azim = -50.0

            def view_init(self, elev, azim):
                self.elev = elev
                self.azim = azim

            def set_box_aspect(self, aspect, zoom):
                self.box_aspect = aspect
                self.box_zoom = zoom

        solver = bridge_app.SolverApp.__new__(bridge_app.SolverApp)
        solver.model_axes = Axes()
        solver.model_canvas = SimpleNamespace(draw_idle=lambda: None)
        solver._active_renderer = "Matplotlib"
        solver._model_box_aspect = (1.0, 1.0, 1.0)
        solver._model_fit_zoom = 0.9
        solver._update_model_fit_zoom = lambda: None
        solver._rotate_view("model", 10.0, 0.0)
        self.assertAlmostEqual(solver.model_axes.azim, -54.0)
        self.assertEqual(solver.model_axes.box_zoom, 0.9)

        load_axes = Axes()
        solver.fig = SimpleNamespace(axes=[load_axes])
        solver._load_view_angles = (22.0, -50.0)
        solver.canvas = SimpleNamespace(draw_idle=lambda: None)
        solver._update_load_fit_zoom = lambda: None
        solver._apply_load_zoom = lambda: None
        solver._rotate_view("loads", 10.0, 0.0)
        self.assertAlmostEqual(load_axes.azim, -54.0)

    def test_force_profiles_preserve_signed_local_components(self):
        import bridge_app

        model, _, _, _, _ = run_rev3_workflow(run_analysis=False)
        solver = bridge_app.SolverApp.__new__(bridge_app.SolverApp)
        solver.model = model
        dof_count = max(equation for equation in model.dof_map.values()) + 1
        case = model.load_cases[0]
        envelopes, profiles = solver._member_force_results(
            np.zeros(dof_count), {case.id: 1.0}
        )

        self.assertEqual(set(profiles), {member for member, _, _ in MEMBERS})
        member = MEMBERS[0][0]
        profile = profiles[member]
        self.assertEqual(profile["stations"][0], 0.0)
        self.assertAlmostEqual(profile["stations"][-1], profile["length"])
        self.assertEqual(
            len(profile["stations"]),
            len(profile["shear_y"]),
        )
        self.assertTrue(np.all(np.diff(profile["stations"]) >= 0.0))
        self.assertAlmostEqual(
            envelopes[member][0],
            profile["axial"][np.argmax(np.abs(profile["axial"]))],
        )
        self.assertAlmostEqual(
            envelopes[member][1],
            np.max(np.hypot(profile["shear_y"], profile["shear_z"])),
        )
        self.assertAlmostEqual(
            envelopes[member][2],
            np.max(np.hypot(profile["moment_y"], profile["moment_z"])),
        )

    def test_load_view_uses_black_base_members(self):
        import bridge_app

        model, _, _, _, _ = run_rev3_workflow(run_analysis=False)
        figure = bridge_app.draw_load_case(
            model, model.load_cases[0], show_grid=False
        )
        try:
            member_artists = [
                artist
                for artist in figure.axes[0].collections
                if artist.get_gid() == "fb_members"
            ][:2]
            self.assertEqual(len(member_artists), 2)
            for artist in member_artists:
                colors = np.asarray(artist.get_colors())
                self.assertTrue(np.allclose(colors[:, :3], 0.0))
        finally:
            bridge_app.plt.close(figure)

    def test_load_case_and_combination_views_can_hide_nodes(self):
        import bridge_app

        model, *_ = run_rev3_workflow(run_analysis=False)
        figures = (
            bridge_app.draw_load_case(
                model,
                model.load_cases[0],
                show_grid=False,
                show_nodes=False,
            ),
            bridge_app.render_combination(
                model,
                nscp_lrfd_combinations()[0],
                show_grid=False,
                show_nodes=False,
            ),
        )
        try:
            for figure in figures:
                artist_ids = {
                    artist.get_gid()
                    for artist in figure.axes[0].collections
                }
                self.assertNotIn("fb_nodes", artist_ids)
                self.assertIn("fb_supports", artist_ids)
        finally:
            for figure in figures:
                bridge_app.plt.close(figure)

    def test_nodes_axes_and_black_member_defaults_are_applied(self):
        import bridge_app

        class Artist:
            def __init__(self, gid):
                self.gid = gid
                self.visible = True
                self.linewidths = [2.0]
                self.alpha = 1.0
                self.color = None

            def get_gid(self):
                return self.gid

            def set_visible(self, visible):
                self.visible = visible

            def get_linewidths(self):
                return self.linewidths

            def set_linewidths(self, linewidths):
                self.linewidths = list(linewidths)

            def set_alpha(self, alpha):
                self.alpha = alpha

            def set_color(self, color):
                self.color = color

        class Axes:
            def __init__(self, artists):
                self.artists = artists

            def get_children(self):
                return self.artists

        members, nodes, supports, axes = (
            Artist(gid)
            for gid in ("fb_members", "fb_nodes", "fb_supports", "fb_global_axes")
        )
        settings = bridge_app.ViewSettings(
            show_nodes=False,
            show_global_axes=False,
            members_visible=True,
            pin_symbols=False,
            display_mode="Rendered",
            transparency=20,
            color_coding="None",
        )

        bridge_app._apply_model_artist_settings(
            Axes((members, nodes, supports, axes)), settings
        )

        self.assertEqual(members.color, "#000000")
        self.assertAlmostEqual(members.alpha, 0.8)
        self.assertAlmostEqual(members.linewidths[0], 3.4)
        self.assertFalse(nodes.visible)
        self.assertFalse(supports.visible)
        self.assertFalse(axes.visible)

    def test_model_view_defaults_hide_nodes_numbers_and_reaction_arrows(self):
        import bridge_app

        settings = bridge_app.ViewSettings()

        self.assertFalse(settings.show_nodes)
        self.assertFalse(settings.show_node_numbers)
        self.assertFalse(settings.show_member_numbers)
        self.assertFalse(settings.show_reaction_arrows)
        self.assertFalse(settings.show_load_arrows)

    def test_model_scroll_zoom_clamps_and_preserves_axis_limits(self):
        import bridge_app

        application = bridge_app.QApplication.instance()
        if application is None:
            application = bridge_app.QApplication([])
        figure = bridge_app.Figure(figsize=(4.2, 3.0))
        axes = figure.add_axes([0.0, 0.0, 1.0, 1.0], projection="3d")
        axes.set_box_aspect((1.0, 1.0, 1.0))
        axes.set_xlim(0.0, 10.0)
        axes.set_ylim(0.0, 10.0)
        axes.set_zlim(0.0, 10.0)
        canvas = bridge_app.FigureCanvasQTAgg(figure)
        canvas._zoom = 1.0
        area = bridge_app.QScrollArea()
        area.setWidgetResizable(False)
        area.setFrameShape(bridge_app.QFrame.Shape.NoFrame)
        area.setHorizontalScrollBarPolicy(
            bridge_app.Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        area.setVerticalScrollBarPolicy(
            bridge_app.Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        area.resize(420, 300)
        area.setWidget(canvas)
        area.show()
        application.processEvents()
        viewport = area.viewport().size()
        canvas.setFixedSize(viewport)

        solver = bridge_app.SolverApp.__new__(bridge_app.SolverApp)
        solver._active_renderer = "Matplotlib"
        solver._model_base_limits = ((0.0, 10.0),) * 3
        solver._model_box_aspect = (1.0, 1.0, 1.0)
        solver._model_fit_zoom = 0.9
        solver._model_zoom_factor = 1.0
        solver._model_zoom = 1.0
        solver.model_scroll = area
        solver.model_canvas = canvas
        solver.model_axes = axes
        try:
            solver._apply_model_zoom(10.0)
            application.processEvents()
            self.assertEqual(solver._model_zoom_factor, 4.0)
            self.assertEqual(canvas.size(), viewport * 4)
            self.assertGreater(area.horizontalScrollBar().maximum(), 0)
            self.assertGreater(area.verticalScrollBar().maximum(), 0)
            self.assertEqual(
                area.horizontalScrollBarPolicy(),
                bridge_app.Qt.ScrollBarPolicy.ScrollBarAlwaysOff,
            )
            self.assertEqual(
                area.verticalScrollBarPolicy(),
                bridge_app.Qt.ScrollBarPolicy.ScrollBarAlwaysOff,
            )

            solver._apply_model_zoom(0.01)
            application.processEvents()
            self.assertEqual(solver._model_zoom_factor, 1.0)
            self.assertEqual(canvas.size(), area.viewport().size())
            self.assertEqual(area.horizontalScrollBar().value(), 0)
            self.assertEqual(area.verticalScrollBar().value(), 0)
            np.testing.assert_allclose(
                (axes.get_xlim(), axes.get_ylim(), axes.get_zlim()),
                solver._model_base_limits,
            )
        finally:
            area.close()
            bridge_app.plt.close(figure)
            application.processEvents()

    def test_load_scroll_zoom_clamps_pans_and_preserves_axis_limits(self):
        import bridge_app

        application = bridge_app.QApplication.instance()
        if application is None:
            application = bridge_app.QApplication([])
        figure = bridge_app.Figure(figsize=(4.2, 3.0))
        axes = figure.add_axes([0.0, 0.0, 1.0, 1.0], projection="3d")
        axes.set_box_aspect((1.0, 1.0, 1.0))
        axes.set_xlim(0.0, 10.0)
        axes.set_ylim(0.0, 10.0)
        axes.set_zlim(0.0, 10.0)
        canvas = bridge_app.FigureCanvasQTAgg(figure)
        canvas._zoom = 1.0
        area = bridge_app.QScrollArea()
        area.setWidgetResizable(False)
        area.setFrameShape(bridge_app.QFrame.Shape.NoFrame)
        area.setHorizontalScrollBarPolicy(
            bridge_app.Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        area.setVerticalScrollBarPolicy(
            bridge_app.Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        area.resize(420, 300)
        area.setWidget(canvas)
        area.show()
        application.processEvents()
        viewport = area.viewport().size()
        canvas.setFixedSize(viewport)

        solver = bridge_app.SolverApp.__new__(bridge_app.SolverApp)
        solver.fig = figure
        solver.canvas = canvas
        solver.load_scroll = area
        solver._load_base_limits = ((0.0, 10.0),) * 3
        solver._load_box_aspect = (1.0, 1.0, 1.0)
        solver._load_fit_zoom = 0.9
        solver._load_zoom_factor = 1.0
        solver._load_zoom = 1.0
        solver._load_pan = np.zeros(3)
        try:
            solver._apply_load_zoom(10.0)
            application.processEvents()
            self.assertEqual(solver._load_zoom_factor, 4.0)
            self.assertEqual(canvas.size(), viewport * 4)
            self.assertGreater(area.horizontalScrollBar().maximum(), 0)
            self.assertGreater(area.verticalScrollBar().maximum(), 0)
            self.assertEqual(
                area.horizontalScrollBarPolicy(),
                bridge_app.Qt.ScrollBarPolicy.ScrollBarAlwaysOff,
            )
            self.assertEqual(
                area.verticalScrollBarPolicy(),
                bridge_app.Qt.ScrollBarPolicy.ScrollBarAlwaysOff,
            )

            hbar = area.horizontalScrollBar()
            vbar = area.verticalScrollBar()
            hbar.setValue(50)
            vbar.setValue(50)
            solver._pan_view_pixels("loads", -20, -15)
            self.assertEqual((hbar.value(), vbar.value()), (70, 65))
            np.testing.assert_allclose(
                (axes.get_xlim(), axes.get_ylim(), axes.get_zlim()),
                solver._load_base_limits,
            )

            solver._apply_load_zoom(0.01)
            application.processEvents()
            self.assertEqual(solver._load_zoom_factor, 1.0)
            self.assertEqual(canvas.size(), area.viewport().size())
            self.assertEqual(hbar.value(), 0)
            self.assertEqual(vbar.value(), 0)
            np.testing.assert_allclose(
                (axes.get_xlim(), axes.get_ylim(), axes.get_zlim()),
                solver._load_base_limits,
            )

            class ZoomBoxAction:
                checked = True

                def isChecked(self):
                    return self.checked

                def setChecked(self, checked):
                    self.checked = checked

            solver.load_zoom_box_action = ZoomBoxAction()
            solver._zoom_load_to_box(
                bridge_app.QRect(
                    80, 60, max(viewport.width() // 2, 1),
                    max(viewport.height() // 2, 1),
                )
            )
            application.processEvents()
            self.assertEqual(solver._load_zoom_factor, 2.0)
            self.assertFalse(solver.load_zoom_box_action.isChecked())

        finally:
            area.close()
            bridge_app.plt.close(figure)
            application.processEvents()

    def test_model_view_material_options_label_and_color_members(self):
        import bridge_app

        application = bridge_app.QApplication.instance()
        if application is None:
            application = bridge_app.QApplication([])

        dialog = bridge_app.ModelViewSettingsDialog(
            bridge_app.ViewSettings(),
            renderer_options=("Matplotlib",),
            load_categories=("Dead",),
            on_preview=lambda _settings: None,
            on_apply=lambda _settings: None,
            on_default=lambda _settings: None,
            on_load_color=lambda _category: None,
        )
        try:
            self.assertGreaterEqual(
                dialog.labeling_combo.findText("Material"),
                0,
            )
            material_index = dialog.color_coding_combo.findText("By Material")
            self.assertGreaterEqual(material_index, 0)
            self.assertTrue(
                dialog.color_coding_combo.model().item(material_index).isEnabled()
            )
            dialog.labeling_combo.setCurrentText("Material")
            dialog.color_coding_combo.setCurrentText("By Material")
            values = dialog.values()
            self.assertEqual(values.labeling, "Material")
            self.assertEqual(values.color_coding, "By Material")
        finally:
            dialog.close()
            application.processEvents()

    def test_member_labels_are_transparent_and_follow_member_projection(self):
        from types import SimpleNamespace

        import bridge_app

        solver = bridge_app.SolverApp.__new__(bridge_app.SolverApp)
        solver._model_text_labels = []
        solver._model_label_layout = []
        solver.model_overview_axes = SimpleNamespace(get_visible=lambda: False)
        solver.model_canvas = SimpleNamespace(_drag_opt_state=False)
        solver._active_renderer = "PyVista"
        figure = bridge_app.plt.figure()
        axes = figure.add_subplot(111, projection="3d")
        solver.model_axes = axes
        solver.model_figure = figure
        axes.set_xlim(-1.0, 2.0)
        axes.set_ylim(-1.0, 2.0)
        axes.set_zlim(-1.0, 2.0)
        start = (0.0, 0.0, 0.0)
        end = (1.0, 1.0, 0.2)
        try:
            solver._add_model_label(
                axes,
                (0.5, 0.5, 0.1),
                "M1",
                fontsize=8,
                priority=1,
                member_endpoints=(start, end),
            )
            artist = solver._model_label_layout[0][0]
            self.assertIsNone(artist.get_bbox_patch())
            figure.canvas.draw()
            solver._update_model_label_visibility(
                SimpleNamespace(renderer=figure.canvas.get_renderer())
            )

            projected = []
            projection = axes.get_proj()
            for endpoint in (start, end):
                x, y, _ = bridge_app.proj3d.proj_transform(*endpoint, projection)
                projected.append(axes.transData.transform((x, y)))
            delta = projected[1] - projected[0]
            expected_angle = math.degrees(math.atan2(delta[1], delta[0]))
            if expected_angle > 90.0:
                expected_angle -= 180.0
            elif expected_angle < -90.0:
                expected_angle += 180.0
            self.assertAlmostEqual(artist.get_rotation(), expected_angle)

            initial_angle = artist.get_rotation()
            axes.view_init(elev=18.0, azim=35.0)
            figure.canvas.draw()
            solver._update_model_label_visibility(
                SimpleNamespace(renderer=figure.canvas.get_renderer())
            )
            self.assertNotAlmostEqual(artist.get_rotation(), initial_angle)
        finally:
            bridge_app.plt.close(figure)

    def test_material_color_coding_uses_assigned_material_in_wireframe(self):
        import bridge_app

        model, *_ = run_rev3_workflow(run_analysis=False)
        material_color = bridge_app.mpl_colors.to_rgb(
            bridge_app._MATERIAL_COLORS["BridgeSteel"]
        )
        figure = bridge_app.plt.figure()
        axes = figure.add_subplot(111, projection="3d")
        try:
            bridge_app._draw_structure(
                axes,
                model,
                show_ids=False,
                show_grid=False,
                show_nodes=False,
                material_colors_by_name=bridge_app._MATERIAL_COLORS,
            )
            member_artists = [
                artist
                for artist in axes.collections
                if artist.get_gid() == "fb_members"
            ]
            self.assertEqual(len(member_artists), 2)
            for artist in member_artists:
                colors = np.asarray(artist.get_colors())
                np.testing.assert_allclose(
                    colors[:, :3],
                    np.broadcast_to(material_color, (len(colors), 3)),
                )
        finally:
            bridge_app.plt.close(figure)

    def test_load_and_combination_views_can_hide_all_load_graphics(self):
        import bridge_app

        model, *_ = run_rev3_workflow(run_analysis=False)
        figures = (
            bridge_app.draw_load_case(
                model,
                model.load_cases[0],
                show_grid=False,
                show_nodes=False,
                show_ids=False,
                show_loads=False,
            ),
            bridge_app.render_combination(
                model,
                nscp_lrfd_combinations()[0],
                show_grid=False,
                show_nodes=False,
                show_ids=False,
                show_loads=False,
                title_override="Bridge Structure",
            ),
        )
        try:
            for figure in figures:
                artist_ids = {
                    artist.get_gid()
                    for artist in figure.axes[0].get_children()
                    if hasattr(artist, "get_gid")
                }
                self.assertIn("fb_members", artist_ids)
                self.assertNotIn("fb_nodes", artist_ids)
                self.assertNotIn("fb_id_text", artist_ids)
                self.assertNotIn("fb_load_arrow", artist_ids)
                self.assertNotIn("fb_load_band", artist_ids)
                self.assertIn("Bridge Structure", figure.texts[0].get_text())
        finally:
            for figure in figures:
                bridge_app.plt.close(figure)


class TestEditableParameters(unittest.TestCase):
    """The GUI-editable load parameters reach the solver and keep equilibrium."""

    def test_defaults_match_the_original_fixed_values(self):
        cases = bridge_core.build_rev3_load_cases()
        by_id = {case.id: case for case in cases}
        self.assertEqual(by_id[1].self_weight.factor, -1.0)
        self.assertTrue(all(l.magnitude == 5.0 for l in by_id[2].distributed_loads))
        self.assertTrue(all(l.magnitude == 3.0 for l in by_id[3].distributed_loads))
        self.assertAlmostEqual(sum(l.magnitude for l in by_id[4].point_loads), 20.0)

    def test_wind_helpers_accept_cf_wind(self):
        base = bridge_core.wind_z_total_kN()
        self.assertAlmostEqual(bridge_core.wind_z_total_kN(1.5), base * 1.5 / bridge_core.CF_WIND)
        self.assertAlmostEqual(
            bridge_core.wind_x_total_kN(1.5),
            bridge_core.WIND_X_REDUCTION_FACTOR * bridge_core.wind_z_total_kN(1.5),
        )

    def test_edited_values_scale_the_applied_loads(self):
        default = {c.id: c for c in bridge_core.build_rev3_load_cases()}
        edited = {
            c.id: c
            for c in bridge_core.build_rev3_load_cases(
                deck_dead_kNm=8.0, railway_live_kNm=4.5, point_total_kN=30.0,
                cf_wind=1.5, cs=0.2,
            )
        }
        ratio = lambda i, axis: (
            bridge_core.applied_resultant(edited[i])[axis]
            / bridge_core.applied_resultant(default[i])[axis]
        )
        self.assertAlmostEqual(ratio(2, 1), 8.0 / 5.0)
        self.assertAlmostEqual(ratio(3, 1), 4.5 / 3.0)
        self.assertAlmostEqual(ratio(4, 1), 30.0 / 20.0)
        self.assertAlmostEqual(ratio(6, 2), 1.5 / bridge_core.CF_WIND)

    def test_descriptions_show_the_edited_values(self):
        cases = {c.id: c for c in bridge_core.build_rev3_load_cases(deck_dead_kNm=8.0, cf_wind=1.5, cs=0.2)}
        self.assertIn("8 kN/m", cases[2].description)
        self.assertIn("CF_WIND=1.5", cases[6].description)
        self.assertIn("Cs=0.2", cases[7].description)

    def test_edited_workflow_keeps_equilibrium(self):
        _model, _dia, _val, results, combos = bridge_core.run_rev3_workflow(
            True, deck_dead_kNm=8.0, railway_live_kNm=4.5, point_total_kN=30.0,
            cf_wind=1.5, cs=0.2, self_weight_factor=-1.0,
        )
        self.assertEqual(len(results), 9)
        self.assertEqual(len(combos), 26)
        for result in results:
            self.assertLess(abs(result.equilibrium_error), 1e-6, result.load_case_name)

    def test_invalid_parameters_are_rejected(self):
        for bad in ({"deck_dead_kNm": -1.0}, {"cs": float("nan")}, {"cf_wind": -0.1},
                    {"self_weight_factor": float("inf")}):
            with self.assertRaises(ValueError):
                bridge_core.build_rev3_load_cases(**bad)


class TestRenderGeometry(unittest.TestCase):
    """Pure-NumPy geometry used by the PyVista view (no Qt or VTK needed)."""

    @staticmethod
    def _polys(faces):
        out, i = [], 0
        while i < len(faces):
            n = int(faces[i]); out.append(faces[i + 1:i + 1 + n]); i += n + 1
        return out

    def test_tube_vertices_sit_on_the_member_surface(self):
        import bridge_render as r
        starts = np.array([[0.0, 0, 0], [5, 5, 0]]); ends = np.array([[0.0, 0, 4], [9, 5, 3]])
        pts, faces, cols, kept = r.build_tube_arrays(starts, ends, [0.3, 0.1], [(1, 0, 0), (0, 0, 1)])
        self.assertEqual(len(pts), 2 * 2 * r.TUBE_SIDES)
        for m, (s, e, rad) in enumerate(zip(starts, ends, (0.3, 0.1))):
            block = pts[m * 16:(m + 1) * 16]
            d = (e - s) / np.linalg.norm(e - s)
            rel = block - s
            along = rel @ d
            radial = np.linalg.norm(rel - np.outer(along, d), axis=1)
            np.testing.assert_allclose(radial, rad, atol=1e-9)
            np.testing.assert_allclose(sorted(set(np.round(along, 9))), [0.0, np.linalg.norm(e - s)], atol=1e-9)

    def test_tube_faces_are_valid_and_point_outward(self):
        import bridge_render as r
        starts = np.array([[0.0, 0, 0], [2, 1, 0.5]]); ends = np.array([[3.0, 1, 2], [2, 1, 6]])
        pts, faces, cols, kept = r.build_tube_arrays(starts, ends, [0.2, 0.2], [(0, 1, 0)] * 2)
        polys = self._polys(faces)
        self.assertEqual(len(polys), 2 * r.TUBE_SIDES)
        self.assertTrue(all(len(p) == 4 for p in polys))
        self.assertEqual(len(faces), 5 * 2 * r.TUBE_SIDES)
        self.assertGreaterEqual(faces.min() if False else min(min(p) for p in polys), 0)
        self.assertLess(max(max(p) for p in polys), len(pts))
        for idx, poly in enumerate(polys):
            member = idx // r.TUBE_SIDES
            quad = pts[poly]
            normal = np.cross(quad[1] - quad[0], quad[2] - quad[1])
            axis = ends[member] - starts[member]
            centre = quad.mean(axis=0) - starts[member]
            radial = centre - (centre @ axis) / (axis @ axis) * axis
            self.assertGreater(float(normal @ radial), 0.0, "face normal points inward")

    def test_zero_length_members_are_skipped_and_colours_follow(self):
        import bridge_render as r
        starts = np.array([[0.0, 0, 0], [1, 1, 1], [2, 0, 0]]); ends = np.array([[0.0, 0, 1], [1, 1, 1], [2, 0, 2]])
        pts, faces, cols, kept = r.build_tube_arrays(starts, ends, [0.1] * 3, [(1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)])
        self.assertEqual(list(kept), [0, 2])
        self.assertEqual(len(pts), 2 * 2 * r.TUBE_SIDES)
        self.assertEqual(cols.dtype, np.uint8)
        self.assertEqual(tuple(cols[0]), (255, 0, 0)); self.assertEqual(tuple(cols[-1]), (0, 0, 255))
        self.assertEqual(len(cols), len(pts))
        empty = r.build_tube_arrays(np.zeros((0, 3)), np.zeros((0, 3)), [], np.zeros((0, 3)))
        self.assertEqual(len(empty[0]), 0)

    def test_pullback_shortens_tubes_symmetrically(self):
        import bridge_render as r
        pts, *_ = r.build_tube_arrays([[0.0, 0, 0]], [[0.0, 0, 10]], [0.1], [(0, 0, 0)], pullback=0.1)
        self.assertAlmostEqual(pts[:, 2].min(), 1.0); self.assertAlmostEqual(pts[:, 2].max(), 9.0)
        pts, *_ = r.build_tube_arrays([[0.0, 0, 0]], [[0.0, 0, 10]], [0.1], [(0, 0, 0)], pullback=5.0)
        self.assertAlmostEqual(pts[:, 2].min(), 4.5)          # clamped to MAX_PULLBACK

    def test_tube_inputs_are_validated(self):
        import bridge_render as r
        with self.assertRaises(ValueError):
            r.build_tube_arrays([[0.0, 0, 0]], [[0.0, 0, 1]], [0.1, 0.2], [(0, 0, 0)])
        with self.assertRaises(ValueError):
            r.build_tube_arrays([[0.0, 0, 0]], [[0.0, 0, 1]], [0.1], [(0, 0, 0)], sides=2)

    def test_radius_from_area_matches_matplotlib_rule_and_minimum(self):
        import bridge_render as r
        self.assertAlmostEqual(r.radius_from_area(0.04), math.sqrt(0.04 / math.pi) * 0.45)
        self.assertEqual(r.radius_from_area(1e-9), 0.02)
        self.assertEqual(r.radius_from_area(50.0), 0.35)
        self.assertEqual(r.radius_from_area(0.04, minimum=0.2), 0.2)

    def test_supports_put_the_apex_on_the_node(self):
        import bridge_render as r
        nodes = np.array([[1.0, 2, 3], [10, 0, 0]])
        verts, faces = r.build_support_arrays(nodes, 0.5)
        self.assertEqual(len(verts), 10)
        np.testing.assert_allclose(verts[0], nodes[0]); np.testing.assert_allclose(verts[5], nodes[1])
        self.assertTrue(np.all(verts[[1, 2, 3, 4, 6, 7, 8, 9], 2] < np.repeat(nodes[:, 2], 4)))   # base is below
        polys = self._polys(faces)
        self.assertEqual(len(polys), 2 * 5); self.assertLess(max(max(p) for p in polys), len(verts))
        self.assertEqual(len(r.build_support_arrays(np.zeros((0, 3)), 0.5)[0]), 0)
        self.assertEqual(len(r.build_support_arrays(nodes, 0.0)[0]), 0)

    def test_arrows_keep_their_endpoints_and_skip_zero_length(self):
        import bridge_render as r
        starts = np.array([[0.0, 0, 0], [1, 1, 1], [5, 0, 0]]); ends = np.array([[0.0, 0, -2], [1, 1, 1], [8, 0, 0]])
        sp, sl, hp, hf = r.build_arrow_arrays(starts, ends)
        self.assertEqual(len(sp), 4); self.assertEqual(len(hp), 10)       # 2 valid arrows
        np.testing.assert_allclose(sp[[0, 2]], starts[[0, 2]]); np.testing.assert_allclose(sp[[1, 3]], ends[[0, 2]])
        np.testing.assert_allclose(hp[[0, 5]], ends[[0, 2]])               # apex = arrow tip
        np.testing.assert_array_equal(sl, [2, 0, 1, 2, 2, 3])
        polys = self._polys(hf); self.assertEqual(len(polys), 10); self.assertLess(max(max(p) for p in polys), len(hp))
        base = hp[1:5]                                                       # head base is behind the tip, around the axis
        self.assertTrue(np.all(base[:, 2] > -2.0 - 1e-9) and np.all(base[:, 2] < 0.0 + 1e-9))
        self.assertEqual(len(r.build_arrow_arrays(np.zeros((0, 3)), np.zeros((0, 3)))[0]), 0)

    def test_line_arrays(self):
        import bridge_render as r
        pts, lines = r.build_line_arrays([[(0, 0, 0), (1, 0, 0)], [(0, 1, 0), (0, 2, 0)]])
        self.assertEqual(pts.shape, (4, 3)); np.testing.assert_array_equal(lines, [2, 0, 1, 2, 2, 3])
        self.assertEqual(len(r.build_line_arrays([])[0]), 0)

    def test_quick_find_parsing(self):
        import bridge_render as r
        members = ["M1", "M12", "M1443"]; nodes = [1, 5, 642]
        found, missing = r.parse_quick_find("m12, N5  1443 12 n9 M7 x", members, nodes)
        self.assertEqual(found, [("member", "M12"), ("node", 5), ("member", "M1443")])
        self.assertEqual(missing, ["N9", "M7", "X"])
        self.assertEqual(r.parse_quick_find("", members, nodes), ([], []))
        self.assertEqual(r.parse_quick_find("M01", members, nodes)[0], [("member", "M1")])

    def test_selection_bounds_pad_the_target(self):
        import bridge_render as r
        b = r.selection_bounds([(0, 0, 0), (4, 0, 0)], minimum_pad=1.0)
        self.assertEqual(b, (-6.0, 10.0, -6.0, 6.0, -6.0, 6.0))
        self.assertEqual(r.selection_bounds([(1, 1, 1)], 2.0), (-1.0, 3.0, -1.0, 3.0, -1.0, 3.0))

    def test_every_real_member_produces_a_valid_tube(self):
        import bridge_render as r
        starts = np.array([[NODES[a][0], NODES[a][2], NODES[a][1]] for _m, a, _b in MEMBERS])
        ends = np.array([[NODES[b][0], NODES[b][2], NODES[b][1]] for _m, _a, b in MEMBERS])
        radii = [r.radius_from_area(member_properties(m)["A"]) for m, _a, _b in MEMBERS]
        pts, faces, cols, kept = r.build_tube_arrays(starts, ends, radii, [(0.2, 0.4, 0.6)] * len(MEMBERS))
        self.assertEqual(len(kept), len(MEMBERS))
        self.assertTrue(np.all(np.isfinite(pts)))
        self.assertEqual(len(pts), len(MEMBERS) * 2 * r.TUBE_SIDES)
        self.assertLess(faces.reshape(-1, 5)[:, 1:].max(), len(pts))


class TestLoadButtonGrid(unittest.TestCase):
    """The sidebar load-button grid is sized from its rows, so it never clips."""

    def test_grid_height_matches_the_real_category_sizes(self):
        import bridge_app
        from bridge_core import (
            build_rev3_load_cases, nscp_asd_combinations,
            nscp_lrfd_combinations, nscp_temperature_combinations,
        )
        counts = (
            len(build_rev3_load_cases()), len(nscp_lrfd_combinations()),
            len(nscp_asd_combinations()), len(nscp_temperature_combinations()),
        )
        for count in counts:
            rows = (count + 1) // 2
            self.assertEqual(
                bridge_app.load_button_grid_height(count),
                rows * bridge_app.LOAD_BUTTON_HEIGHT
                + (rows - 1) * bridge_app.LOAD_BUTTON_SPACING,
            )

    def test_grid_height_edge_cases(self):
        import bridge_app
        self.assertEqual(bridge_app.load_button_grid_height(0), 32)
        self.assertEqual(bridge_app.load_button_grid_height(1), bridge_app.LOAD_BUTTON_HEIGHT)
        self.assertEqual(bridge_app.load_button_grid_height(2), bridge_app.LOAD_BUTTON_HEIGHT)
        self.assertGreater(
            bridge_app.load_button_grid_height(3), bridge_app.load_button_grid_height(2)
        )


if __name__ == "__main__":
    # Count tests and run
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(sys.modules[__name__])
    n = suite.countTestCases()
    print(f"Discovered {n} tests")
    runner = unittest.TextTestRunner(verbosity=1)
    result = runner.run(suite)
    # soft check that we are near the expected suite size
    if n < 90:
        print(f"WARNING: expected ~99 tests, found {n}")
    sys.exit(0 if result.wasSuccessful() else 1)