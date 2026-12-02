import csv
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import member_reporting as data
import detail_exports as exports


class ReportChecks(unittest.TestCase):
    def test_quantities_assignments_and_missing_unit_weight(self):
        db = SimpleNamespace(nodes={1:(0,0,0),2:(3,4,0),3:(3,4,2)},
            members=[("M2",1,2),("M8",2,3),("M19",3,1)], groups={},
            materials={"a":{"density_kNm3":80},"b":{}}, sections={"s":{"A":.25},"t":{"A":.5}},
            material_ids={"M2":"a","M8":"a","M19":"b"},section_ids={"M2":"s","M8":"s","M19":"t"})
        rows = data.quantity_rows(db)
        first,second = data.grouped(rows)
        self.assertEqual((first["pieces"], first["length_m"],first["volume_m3"],first["weight_kN"]), (2,7,1.75,140))
        self.assertAlmostEqual(first["mass_kg"],140000 / 9.80665)
        self.assertIsNone(second["weight_kN"])
        self.assertEqual(data.totals(rows)["status"],"Partial")
        db.section_ids["M2"]="t"
        self.assertEqual(data.quantity_rows(db)[0]["weight_kN"],200)

    def test_member_geometry_and_independent_reference_weight(self):
        rows = data.quantity_rows(data.core._database)
        self.assertEqual(len(set(r["member"] for r in rows)),2008)
        self.assertAlmostEqual(data.totals(rows)["weight_kN"],data.core.structural_self_weight(),places=7)
        geo = data.member_geometry("M1")
        self.assertAlmostEqual(geo["length_m"],17.13)
        np.testing.assert_allclose(np.eye(3),np.array(geo["local_axes_xyz"]) @ np.array(geo["local_axes_xyz"]).T,atol=1e-12)

    def test_fresh_export_only(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"result.csv"
            exports.write_csv(path,{"revision":"a"},[{"load":-.5}])
            with path.open(encoding="utf-8-sig") as f:
                self.assertEqual(next(csv.DictReader(f)),{"revision":"a","load":"-0.5"})
            with self.assertRaises(FileExistsError):
                exports.write_csv(path,{},[{"other":1}])
            with self.assertRaises(ValueError):
                exports.write_csv(path.with_name("members.csv"),{},[{"x":1}])

    def test_stale_result_rejected_before_recovery(self):
        with self.assertRaisesRegex(ValueError,"current"):
            data.recover(SimpleNamespace(_analysis_state=lambda:"stale"),"M1",("case",1))


    def test_report_adapter_preserves_point_jump_rotation_and_governing_scenario(self):
        from unittest.mock import patch
        from bridge_results import station_forces_for_member
        import bridge_core as core
        ends = np.zeros(12)
        ends[3] = -12
        cases = [core.LoadCase(1,"Repeat","Live",point_loads=[core.MemberPointLoad("M1",.5,"Y-",6)])]
        inputs = ("M1",ends,4.,np.zeros(3),[(2.,np.array([0.,-6.,0.]))])
        src = station_forces_for_member(*inputs,critical=True,exact_sides=True)
        x = src["stations_m"]
        profile = dict(stations=x, station_side=src["station_side"], force_inputs=inputs, length=4.,
                       local_translation_m=np.column_stack((.001*x,.002*x,-.003*x)),local_chord_relative_m=np.zeros((len(x),3)),
                       translation_magnitude_m=0*x)
        for name, key in zip(("axial","shear_y","shear_z","torsion","moment_y","moment_z"),data.MEMBER_FORCE_COMPONENTS):
            profile[name]=src[key]
        meta = dict(factors={1:1.0},scenario_id=1,scenario_type="case")
        window=SimpleNamespace(model=SimpleNamespace(load_cases=cases))
        with patch.object(data,"recover",return_value=(meta,profile)):
            result=data.member_detail(window,"M1",("case",1))
        jump=[r for r in result["stations"] if r["station_m"]==2]
        self.assertEqual([(r["side"],r["shear_y_kN"]) for r in jump],[("left",0),("right",6)])
        self.assertEqual((jump[1]["Dy_mm"],jump[1]["Dz_mm"],jump[1]["torsion_kNm"]),(4,-6,12))
        from engineering_units import ENGLISH, display_value
        self.assertEqual(jump[1]["Dx_mm"], 2)
        converted = exports.member_result_rows(jump, ENGLISH, export=True)
        self.assertEqual(converted[1]["Dx (in)"], display_value(2, "mm", ENGLISH))
        self.assertEqual(next(r["signed_value"] for r in result["extrema"] if r["component"]=="Dz_mm" and r["extremum"]=="min"),-12)
        opposite=ends.copy()
        opposite[3]=7
        def recover(_, member, identity):
            actions=ends if identity[0]=="case" else opposite
            return meta,{"force_inputs":(member,actions,*inputs[2:])}
        with patch.object(data,"recover",side_effect=recover):
            rows=exports.envelope_rows(data.member_envelope(window,"M1",[("case",1),("combination",1)]))
        torque=next(r for r in rows if r["component"]=="torsion_kNm")
        self.assertEqual((torque["min"],torque["min_scenario_type"],torque["max"],torque["max_scenario_type"]),(-7,"combination",12,"case"))

