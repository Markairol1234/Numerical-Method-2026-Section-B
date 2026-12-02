"""Phase 3 editor, persistence and independent project regressions."""
from pathlib import Path
import json
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np

import bridge_core as core
from model_editor import copy_project
from project_workspace import META, RECOVERY, ProjectWorkspace, project_location, recover_save, revision


class TestProjectWorkspace(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def draft(self):
        model = ProjectWorkspace.new("Independent frame")
        model.edit("sections.csv",None,dict(section_id="S", name="Synthetic",
                   shape_classification="Academic", area_m2=.02,Iy_m4=6e-5,Iz_m4=1.2e-4,
                   J_m4=9e-5,torsion_basis="catalog_J",source="Test",verification_status="TEST"))
        model.edit("materials.csv",None,dict(material_id="Q",name="Synthetic",designation="Test",
                   E_MPa=200000,G_MPa=80000,Fy_MPa=300,Fu_MPa=400,unit_weight_kN_m3=77,
                   alpha_micro_per_C=12,source="Test",verification_status="TEST"))
        for node,x,y,z in ((10,1,2,3),(30,5,2,3)):
            model.edit("nodes.csv",None,dict(node_id=node,x_m=x,y_m=y,z_m=z))
        model.edit("supports.csv",None,dict(node_id=10,UX=1,UY=1,UZ=1,RX=1,RY=1,RZ=1,status="TEST"))
        model.edit("members.csv",None,dict(member_id=1,start_node=10,end_node=30,group="PIER",
                                         section_id="S",material_id="Q"))
        return model

    def test_new_empty_save_and_analysis_gate(self):
        model = ProjectWorkspace.new("New")
        target=model.save(self.folder/"Untitled")
        opened=ProjectWorkspace.open(target)
        self.assertFalse(opened.dirty)
        data, _, blockers=opened.validate()
        self.assertFalse(data.nodes)
        self.assertIn("No complete analytical frame",blockers)
        self.assertIn("bridge-specific",blockers[-1])

    def test_strux_round_trip_and_equilibrium_invalidation(self):
        draft = self.draft()
        draft.set_load_configuration({
            "manual_cases": [{"id": 100, "name": "Tip load", "loads": [
                {"kind": "nodal_force", "target": 30, "direction": "Y-", "value": 12.0},
            ]}],
            "user_combinations": [{"id": 101, "name": "Factored", "factors": {"100": 1.5}}],
            "execute_combination_ids": [101],
        })
        target = self.folder / "Frame.strx"
        draft.equilibrium_check = {
            "status": "pass", "maxForceResidual_kN": 0.0, "maxMomentResidual_kNm": 0.0,
        }
        self.assertEqual(draft.save(target), target)
        document = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(document["format"], "STRUX_PROJECT")
        self.assertEqual(document["version"], 1)
        self.assertEqual(document["projectName"], "Independent frame")
        self.assertEqual(document["units"]["length"], "m")
        self.assertEqual(document["loadCases"]["manual_cases"], draft.settings["manual_cases"])
        self.assertEqual(document["equilibriumCheck"]["status"], "pass")
        opened = ProjectWorkspace.open(target)
        self.assertEqual(project_location(opened.path), target)
        self.assertEqual(opened.rows, draft.rows)
        self.assertEqual(opened.settings, draft.settings)
        opened.save_assessment_settings({"reference": "Test"})
        saved = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(saved["equilibriumCheck"]["status"], "pass")
        opened.edit("nodes.csv", 1, dict(opened.rows["nodes.csv"][1], x_m=7))
        opened.save()
        saved = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(saved["equilibriumCheck"], {"status": "not_run"})
        self.assertEqual(ProjectWorkspace.open(target).validate()[0].nodes[30], (7, 3, 2))

    def test_strux_conflict_and_malformed_file(self):
        target = self.draft().save(self.folder / "Frame.strx")
        first = ProjectWorkspace.open(target)
        second = ProjectWorkspace.open(target)
        first.edit("nodes.csv", 1, dict(first.rows["nodes.csv"][1], x_m=7))
        first.save()
        current_file = target.read_bytes()
        old_revision = revision(second.path)
        second.edit("nodes.csv", 1, dict(second.rows["nodes.csv"][1], x_m=9))
        with self.assertRaisesRegex(core.DatabaseError, "changed on disk"):
            second.save()
        self.assertTrue(second.dirty)
        self.assertEqual(revision(second.path), old_revision)
        with self.assertRaises(FileExistsError):
            self.draft().save(target)
        self.assertEqual(target.read_bytes(), current_file)
        document = json.loads(current_file)
        document["version"] = 2
        target.write_text(json.dumps(document), encoding="utf-8")
        with self.assertRaisesRegex(core.DatabaseError, "unsupported format, version or units"):
            ProjectWorkspace.open(target)

    def test_coordinate_round_trips_and_independent_nodes(self):
        model=self.draft()
        row=dict(node_id=72,x_m=2,y_m=-7,z_m=11)
        model.edit("nodes.csv",None,row)
        saved=model.save(self.folder/"A")
        for _ in range(3):
            model=ProjectWorkspace.open(saved)
            data,_,blockers=model.validate()
            self.assertEqual(data.nodes[72],(2,11,-7))
            self.assertIn("Isolated",blockers[0])
            model.save()
        model.delete("nodes.csv",2)
        self.assertNotIn(72,model.validate()[0].nodes)
        with self.assertRaisesRegex(core.DatabaseError,"referenced by"):
            model.delete("nodes.csv",0)
        with self.assertRaisesRegex(core.DatabaseError,"referenced by"):
            model.delete("sections.csv",0)

    def test_edit_properties_bulk_and_delete(self):
        draft=self.draft()
        draft.edit("sections.csv",None,dict(draft.rows["sections.csv"][0],section_id="S2",area_m2=.04))
        draft.edit("materials.csv",None,dict(draft.rows["materials.csv"][0],material_id="Q2",E_MPa=100000))
        draft.edit("nodes.csv",None,dict(node_id=50,x_m=8,y_m=2,z_m=3))
        row=draft.rows["members.csv"][0]
        draft.edit("members.csv",None,dict(row,member_id=2,start_node=30,end_node=50))
        draft.assign([0],section_id="S2")
        self.assertEqual(draft.rows["members.csv"][1]["section_id"],"S")
        draft.assign([0,1],material_id="Q2")
        draft.edit("supports.csv",0,dict(draft.rows["supports.csv"][0],RY=0))
        self.assertEqual(draft.validate()[0].supports[10][4],0)
        with self.assertRaisesRegex(core.DatabaseError,"referenced"):
            draft.delete("materials.csv",1)
        draft.delete("members.csv",1)
        draft.delete("nodes.csv",2)
        draft.delete("materials.csv",0)
        self.assertEqual(len(draft.validate()[0].members),1)

    def test_invalid_mutations_and_parallel_warning(self):
        draft=self.draft()
        for table,index,values,reason in (
            ("nodes.csv",None,dict(draft.rows["nodes.csv"][0]),"duplicate"),
            ("nodes.csv",1,dict(draft.rows["nodes.csv"][1],x_m="nan"),"x_m"),
            ("members.csv",0,dict(draft.rows["members.csv"][0],end_node=999),"end_node"),
            ("members.csv",0,dict(draft.rows["members.csv"][0],end_node=10),"zero length"),
            ("supports.csv",0,dict(draft.rows["supports.csv"][0],UX=2),"UX"),
            ("sections.csv",0,dict(draft.rows["sections.csv"][0],Iy_m4=0),"Iy_m4"),
            ("materials.csv",0,dict(draft.rows["materials.csv"][0],E_MPa=-1),"E_MPa"),
        ):
            with self.subTest(table=table,reason=reason):
                original=draft.rows[table].copy()
                with self.assertRaisesRegex(core.DatabaseError,reason):
                    draft.edit(table,index,values)
                self.assertEqual(original,draft.rows[table])
        draft.edit("members.csv",None,dict(draft.rows["members.csv"][0],member_id=2))
        self.assertTrue(any("Parallel" in warning for warning in draft.validate()[1]))

    def test_save_as_external_conflict_and_invalid_open(self):
        draft=self.draft()
        a=draft.save(self.folder/"a")
        old=revision(a)
        b=draft.save(self.folder/"b")
        draft.edit("nodes.csv",1,dict(draft.rows["nodes.csv"][1],x_m=7))
        draft.save()
        self.assertEqual(revision(a),old)
        self.assertNotEqual(revision(b),old)
        with self.assertRaisesRegex(core.DatabaseError,"new folder"):
            draft.save(a)
        (b/META).write_text("{broken")
        with self.assertRaisesRegex(core.DatabaseError,"project.json"):
            ProjectWorkspace.open(b)
        with self.assertRaisesRegex(core.DatabaseError,"changed on disk"):
            draft.save()

    def test_partial_save_rolls_back_and_keeps_draft_dirty(self):
        draft=self.draft()
        saved=draft.save(self.folder/"a")
        before=revision(saved)
        draft.edit("nodes.csv",1,dict(draft.rows["nodes.csv"][1],x_m=7))
        replace=Path.replace
        def interrupted(source,destination):
            if source.parent.name=="staged" and source.name=="members.csv":
                raise OSError("simulated replace failure")
            return replace(source,destination)
        with patch.object(Path,"replace",interrupted):
            with self.assertRaisesRegex(OSError,"simulated"):
                draft.save()
        self.assertEqual(revision(saved),before)
        self.assertTrue(draft.dirty)
        self.assertFalse((saved/RECOVERY).exists())
        draft.save()
        self.assertEqual(ProjectWorkspace.open(saved).validate()[0].nodes[30],(7,3,2))

    def test_process_isolation_and_independent_axial_and_bending(self):
        draft=self.draft()
        a=draft.save(self.folder/"a")
        b=draft.save(self.folder/"b")
        draft.edit("nodes.csv",1,dict(draft.rows["nodes.csv"][1],x_m=7))
        draft.edit("sections.csv",0,dict(draft.rows["sections.csv"][0],area_m2=.04,Iz_m4=.00024))
        draft.edit("materials.csv",0,dict(draft.rows["materials.csv"][0],E_MPa=100000,unit_weight_kN_m3=60))
        draft.save()
        code="""
import json
import bridge_core as c
case=c.LoadCase(1,'mixed','test',nodal_loads=[c.NodalLoad(30,fx=10,fy=5)])
model=c.FrameModel([case],c.Diaphragm('d','none',0,10,[]))
r=model.solve_case(case)
print(json.dumps([r.displacements[model.dof_map[30,axis]] for axis in ('DX','DY')]+[c.structural_self_weight()]))
"""
        def fresh(path):
            process=subprocess.run([sys.executable,"-B","-c",code],
                   env={**os.environ,"FORTH_BRIDGE_MODEL_DATA":str(path)},
                   capture_output=True,text=True,check=True)
            return json.loads(process.stdout)
        a1,b1,a2=[fresh(path) for path in (a,b,a)]
        np.testing.assert_array_equal(a1,a2)
        np.testing.assert_allclose(a1,[10*4/(200e6*.02),5*4**3/(3*200e6*.00012),77*.02*4],rtol=1e-11)
        np.testing.assert_allclose(b1,[10*6/(100e6*.04),5*6**3/(3*100e6*.00024),60*.04*6],rtol=1e-11)
        self.assertEqual(len(core.NODES),861)

    def test_project_load_parameters_drive_bridge_and_survive_reopen(self):
        from bridge_app import SolverApp

        copy=self.folder/"copy"
        copy_project(core.DATA_DIR,copy)
        project=ProjectWorkspace.open(copy)
        with self.assertRaisesRegex(ValueError,"two decimal places"):
            project.set_load_parameters({"deck_dead_kNm":8.001})
        project.set_load_parameters({"deck_dead_kNm":8.0,"railway_live_kNm":4.5})
        project.save()
        self.assertEqual(ProjectWorkspace.open(copy).settings["load_parameters"]["deck_dead_kNm"],8)
        SolverApp._preflight_project(copy)
        code="import bridge_core as c; m,*_=c.run_rev3_workflow(False); print(m.load_cases[1].distributed_loads[0].magnitude)"
        result=subprocess.run([sys.executable,"-B","-c",code],
            env={**os.environ,"FORTH_BRIDGE_MODEL_DATA":str(copy)},capture_output=True,text=True,check=True)
        self.assertEqual(result.stdout.strip(),"8.0")
        self.assertEqual(core.run_rev3_workflow(False)[0].load_cases[1].distributed_loads[0].magnitude,5.0)

    def test_report_benchmarks_do_not_read_current_member_geometry(self):
        import bridge_reports as reports
        with patch.object(core,"MEMBERS",[]):
            beam=reports._benchmark_simply_supported_beam()
            cantilever=reports._benchmark_cantilever()
        e,i,l=200e6,1.2e-4,4.0
        self.assertAlmostEqual(beam["actual_m"],5*3*l**4/(384*e*i),places=12)
        self.assertAlmostEqual(cantilever["actual_m"],10*l**3/(3*e*i),places=12)
