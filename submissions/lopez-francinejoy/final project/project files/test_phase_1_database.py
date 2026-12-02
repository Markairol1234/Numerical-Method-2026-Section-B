"""Phase 1 database validation and independent mechanics regressions."""
import csv
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import bridge_core as core
from model_database import DatabaseError
from model_editor import copy_project, save_member_assignment, write_nodes_csv


def edit_rows(directory, table, mutate):
    path = directory / table
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)
        fields = reader.fieldnames
    mutate(rows)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fields)
        writer.writeheader()
        writer.writerows(rows)


class TestPhase1Database(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name) / "model_data"
        copy_project(core.DATA_DIR, self.project)

    def test_catalog_and_original_assignments(self):
        data = core.load_model_database(self.project)
        self.assertEqual((len(data.nodes), len(data.members), len(data.supports),
                          len(data.sections), len(data.materials)), (861, 2008, 16, 14, 1))
        self.assertEqual(set(data.supports.values()), {(1, 1, 1, 0, 0, 0)})
        for member, _, _ in data.members:
            self.assertEqual(data.section_ids[member], core.GROUP_TO_SECTION[data.groups[member]])
            self.assertEqual(data.material_ids[member], "BridgeSteel")
        material = data.materials["BridgeSteel"]
        self.assertEqual([material[k] for k in ("E_MPa", "G_MPa", "Nu", "Fy_MPa",
                                                 "Fu_MPa", "density_kNm3", "therm_1e-6_C")],
                         [200000, 76923, .3, 345, 450, 77, 12])
        with (Path(__file__).parent / "original_exports/section_properties.csv").open(
                encoding="utf-8-sig", newline="") as file:
            for row in csv.DictReader(file):
                section = data.sections[row["section_group"]]
                self.assertEqual([section[k] for k in ("A", "Iy", "Iz", "J")],
                                 [float(row[k]) for k in ("area_m2", "Iy_m4", "Iz_m4", "J_m4")])

    def test_duplicate_identifiers(self):
        for filename, field in (
                ("nodes.csv", "node_id"), ("members.csv", "member_id"),
                ("supports.csv", "support node_id"), ("sections.csv", "section_id"),
                ("materials.csv", "material_id")):
            with self.subTest(filename=filename):
                copy_project(core.DATA_DIR, self.project)
                edit_rows(self.project, filename, lambda rows: rows.append(rows[0].copy()))
                with self.assertRaisesRegex(DatabaseError, f"duplicate {field}"):
                    core.load_model_database(self.project)

    def test_invalid_inputs(self):
        invalid = [
            ("supports.csv", "UX", "0.5", "UX must be 0 or 1"),
            ("supports.csv", "RZ", "", "RZ is required"),
            ("supports.csv", "node_id", "9000", "node_id .* does not exist"),
            ("members.csv", "end_node", "9000", "end_node .* does not exist"),
            ("members.csv", "end_node", "1", "M1 has zero length"),
            ("members.csv", "section_id", "UNASSIGNED", "section_id .* does not exist"),
            ("members.csv", "material_id", "unknown", "material_id .* does not exist"),
            ("materials.csv", "E_MPa", "nan", "E_MPa has invalid value"),
            ("materials.csv", "Fu_MPa", "10", "Fu_MPa must be at least"),
            ("sections.csv", "J_m4", "0", "J_m4 has invalid value"),
            ("sections.csv", "area_m2", "inf", "area_m2 has invalid value"),
        ]
        for filename, field, value, diagnostic in invalid:
            with self.subTest(filename=filename, field=field):
                copy_project(core.DATA_DIR, self.project)
                edit_rows(self.project, filename, lambda rows: rows[0].update({field: value}))
                with self.assertRaisesRegex(DatabaseError, filename + r":\d+: " + diagnostic):
                    core.load_model_database(self.project)

    def test_missing_and_malformed_database(self):
        section = self.project / "sections.csv"
        section.unlink()
        with self.assertRaisesRegex(DatabaseError, r"sections\.csv:"):
            core.load_model_database(self.project)
        copy_project(core.DATA_DIR, self.project)
        support = self.project / "supports.csv"
        with support.open("a", encoding="utf-8") as file:
            file.write("2,1\n")
        with self.assertRaisesRegex(DatabaseError, "malformed CSV record"):
            core.load_model_database(self.project)

    def test_project_save_reopen_and_invalid_rollback(self):
        before = core.member_section_id("M1")
        save_member_assignment(self.project, "M1", "PIER", "BridgeSteel")
        self.assertEqual(core.load_model_database(self.project).section_ids["M1"], "PIER")
        self.assertEqual(core.load_model_database(self.project).section_ids["M2"], before)
        self.assertEqual(core.member_section_id("M1"), before)
        contents = (self.project / "members.csv").read_bytes()
        with self.assertRaisesRegex(DatabaseError, "section_id"):
            save_member_assignment(self.project, "M1", "unknown", "BridgeSteel")
        self.assertEqual((self.project / "members.csv").read_bytes(), contents)

    def test_coordinate_writer_round_trip(self):
        write_nodes_csv(self.project / "nodes.csv", core.NODES)
        self.assertEqual(core.load_model_database(self.project).nodes, core.NODES)

    def test_legacy_is_loaded_without_rewriting_inputs(self):
        directory = self.project
        with (directory / "supports.csv").open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(("node_id", "restraint", "status"))
            writer.writerows((node, "TBD", "LEGACY") for node in core.SUPPORTS)
        for name in ("sections.csv", "materials.csv"):
            (directory / name).unlink()
        edit_rows(directory, "members.csv", lambda rows: [
            row.update(section_id="UNASSIGNED", material_id="UNASSIGNED") for row in rows
        ])
        members = (directory / "members.csv").read_bytes()
        data = core.load_model_database(directory)
        self.assertEqual(data.supports, core.SUPPORTS)
        self.assertEqual(data.section_ids, core.MEMBER_SECTION_IDS)
        self.assertEqual(data.material_ids, core.MEMBER_MATERIAL_IDS)
        self.assertEqual(len(data.warnings), 3)
        self.assertEqual((directory / "members.csv").read_bytes(), members)
        self.assertFalse((directory / "sections.csv").exists())

    def test_cantilever_and_individual_assignment_in_separate_process(self):
        # Two 2 m beam elements in series, with differing section/material inputs.
        (self.project / "nodes.csv").write_text("node_id,x_m,y_m,z_m\n1,0,0,0\n2,2,0,0\n3,4,0,0\n")
        (self.project / "members.csv").write_text(
            "member_id,start_node,end_node,group,section_id,material_id\n"
            "1,1,2,DECK_CHORD,DECK_CHORD,BridgeSteel\n"
            "2,2,3,DECK_CHORD,PIER,TestMaterial\n")
        (self.project / "supports.csv").write_text(
            "node_id,UX,UY,UZ,RX,RY,RZ,status,notes\n1,1,1,1,1,1,1,TEST,\n")
        edit_rows(self.project, "materials.csv", lambda rows: rows.append(dict(
            rows[0], material_id="TestMaterial", E_MPa="100000",
            G_MPa="40000", unit_weight_kN_m3="60", alpha_micro_per_C="20")))
        edit_rows(self.project, "sections.csv", lambda rows: [
            row.update(torsion_basis="catalog_J") for row in rows if row["section_id"] == "PIER"
        ])
        result = subprocess.run([sys.executable, "-B", "-c", """
import numpy as np
import bridge_core as c
from bridge_reports import _benchmark_portal_frame
p = c.DATA_DIR
dof, _ = c.build_dof_map()
assert all(dof[1, name] == -1 for name in c.GLOBAL_DOFS)
assert all(dof[3, name] >= 0 for name in c.GLOBAL_DOFS)
case = c.LoadCase(1, 'Tip loads', 'Test',
                  nodal_loads=[c.NodalLoad(3, fx=10, fy=5, mx=3)])
d = c.Diaphragm('D', 'none', 0.0, 1, [])
model = c.FrameModel([case], d)
r = model.solve_case(case)
# Constant axial force and torque integrated along each segment.
expected_x = 10 * (2 / (200e6 * .08) + 2 / (100e6 * 1.0))
expected_rx = 3 * (2 / (76923e3 * .04) + 2 / (40000e3 * 3.0))
# Unit-load method: integrate P * (4-x)^2 / EI over each segment.
expected_y = 5 * ((4**3 - 2**3) / (3 * 200e6 * .02) + 2**3 / (3 * 100e6 * 2.0))
np.testing.assert_allclose([r.displacements[dof[3, k]] for k in ('DX','DY','RX')],
                           [expected_x,expected_y,expected_rx], rtol=1e-11, atol=1e-14)
np.testing.assert_allclose(r.reactions[1], [-10,-5,0], atol=1e-9)
np.testing.assert_allclose(r.reaction_moments[1], [-3,0,-20], atol=1e-9)
np.testing.assert_allclose(c.structural_self_weight(), 2*.08*77 + 2*1.0*60, atol=1e-12)
np.testing.assert_allclose(np.abs(c.thermal_load_vector('M2', 10)[[0,6]]),
                           [100e6*1.0*20e-6*10]*2, rtol=1e-12)
assert _benchmark_portal_frame()["relative_error_pct"] < 1e-8
assert c.member_section_id('M2') == 'PIER'
assert c.member_material_id('M2') == 'TestMaterial'
q = p / 'supports.csv'
q.write_text(q.read_text().replace('1,1,1,1,1,1,1,TEST,', '1,1,1,1,0,1,1,TEST,'))
assert c.load_model_database(p).supports[1] == (1,1,1,0,1,1)
try:
    c.require_current_database()
except c.DatabaseError as err:
    assert 'Reopen' in str(err)
else:
    raise AssertionError('edited database did not invalidate cached analysis')
"""], env={**os.environ, "FORTH_BRIDGE_MODEL_DATA": str(self.project)},
           capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(core.member_material_id("M2"), "BridgeSteel")
