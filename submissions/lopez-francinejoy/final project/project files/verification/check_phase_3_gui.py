"""Controlled Windows project editor and loaded-model renderer checks."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def renderer_probe():
    from PyQt6.QtCore import QSettings, qVersion
    from PyQt6.QtWidgets import QMessageBox
    import bridge_app as bridge
    from bridge_core import DATA_DIR, NODES, MEMBERS, SUPPORTS, member_properties
    from OpenGL import GL
    app=bridge.QApplication([])
    settings=os.environ["FORTH_PHASE3_QT"]
    QSettings.setDefaultFormat(QSettings.Format.IniFormat)
    QSettings.setPath(QSettings.Format.IniFormat,QSettings.Scope.UserScope,settings)
    callbacks=[]
    sys.excepthook=lambda kind,value,trace: callbacks.append(str(value))
    window=bridge.SolverApp()
    app.processEvents()
    assert window._active_renderer=="Matplotlib" and qVersion()=="6.10.2"
    assert window.tabs.currentWidget() is window.tab_loads
    assert window.canvas.figure.axes
    window.tabs.setCurrentWidget(window.tab_model)
    window._draw_model()
    window.model_canvas.draw()
    assert window.model_canvas.figure.axes
    window.model_view_settings.renderer="OpenGL"
    window._set_model_renderer("OpenGL")
    window._draw_model()
    app.processEvents()
    renderer=window._renderer_widgets["OpenGL"]
    framebuffer=renderer.grabFramebuffer()
    assert renderer.isValid() and not framebuffer.isNull()
    colors={framebuffer.pixel(x,y) for x in range(0,framebuffer.width(),17)
                                   for y in range(0,framebuffer.height(),17)}
    assert len(colors)>1
    renderer.makeCurrent()
    assert GL.glGetError()==0
    renderer.doneCurrent()
    window.model_view_settings.renderer="Matplotlib"
    window._set_model_renderer("Matplotlib")
    window.tabs.setCurrentWidget(window.tab_loads)
    window.update()
    app.processEvents()

    assert window.model.load_cases[1].distributed_loads[0].magnitude==window.param_deck_dead.value()
    with patch.object(QMessageBox,"critical") as error:
        window.run_analysis()
        error.assert_not_called()
    assert len(window.analysis_results)==9
    window.tabs.setCurrentWidget(window.tab_results)
    app.processEvents()
    assert window.reaction_table.rowCount()==16 and window.member_force_table.rowCount()==2008
    member_a=member_properties("M1")["A"]
    signature={"directory":str(DATA_DIR),"coordinate":NODES[1],"member":member_a,
               "support":SUPPORTS[638],"load":window.param_deck_dead.value(),
               "cases":9,"members":len(MEMBERS),"renderer_colors":len(colors),
               "response":sha256(window.analysis_results[1].displacements.tobytes()).hexdigest()}
    # Current results must disappear when analytical parameters change.
    window.param_deck_dead.setValue(window.param_deck_dead.value()+.5)
    assert window._analysis_state()=="stale"
    assert not window.export_results_button.isEnabled()
    with patch.object(QMessageBox,"question",return_value=QMessageBox.StandardButton.Cancel):
        assert not window._confirm_project_close()
    with patch.object(QMessageBox,"question",return_value=QMessageBox.StandardButton.Save), \
         patch.object(window,"_save_project",return_value=False):
        assert not window._confirm_project_close()
    with patch.object(bridge,"run_rev3_workflow",side_effect=RuntimeError("Controlled invalid model")), \
         patch.object(QMessageBox,"critical") as error:
        window.run_analysis()
        assert window.analysis_results is None and not window.results_by_case
        error.assert_called_once()
    window._skip_project_close_prompt=True
    window.close()
    app.processEvents()
    assert not window.isVisible() and not callbacks, callbacks
    print(json.dumps(signature))


def main():
    from PyQt6.QtWidgets import QApplication, QMessageBox
    from PyQt6.QtCore import QSettings
    import bridge_app as bridge
    from model_editor import copy_project
    from project_editor_dialog import ProjectEditor
    from project_workspace import ProjectWorkspace
    from bridge_core import DATA_DIR
    with TemporaryDirectory(prefix="forth-phase3-gui-") as tmp:
        root=Path(tmp)
        app=QApplication.instance() or QApplication([])
        QSettings.setDefaultFormat(QSettings.Format.IniFormat)
        QSettings.setPath(QSettings.Format.IniFormat,QSettings.Scope.UserScope,tmp)
        draft=ProjectWorkspace.new("Empty editor project")
        dialog=ProjectEditor(draft)
        assert dialog.table.rowCount()==0
        with patch.object(QMessageBox,"question",return_value=QMessageBox.StandardButton.Cancel):
            assert not dialog._guard()
        with patch.object(QMessageBox,"question",return_value=QMessageBox.StandardButton.Save), \
             patch.object(dialog,"save",return_value=False):
            assert not dialog._guard()
        with patch.object(QMessageBox,"question",return_value=QMessageBox.StandardButton.Discard):
            assert dialog._guard()
        draft.save(root/"empty")
        assert not ProjectWorkspace.open(root/"empty").validate()[0].nodes
        print("New empty project, save/reopen, dirty Cancel/Discard, and failed-save protection passed.")

        a=root/"A"
        copy_project(DATA_DIR,a)
        original=ProjectWorkspace.open(a)
        original.set_load_parameters({"deck_dead_kNm":5})
        original.save()
        b=original.save(root/"B")
        dialog=ProjectEditor(ProjectWorkspace.open(b))
        dialog.show()
        app.processEvents()
        work=dialog.workspace
        edits=[
            ("Nodes","nodes.csv",0,{"y_m":-9.25}),
            ("Supports","supports.csv",0,{"RX":1}),
            ("Sections","sections.csv",0,{"area_m2":.61}),
            ("Materials","materials.csv",0,{"E_MPa":199000}),
            ("Members","members.csv",0,{"section_id":"PIER"}),
        ]
        for label,table,index,values in edits:
            dialog.table_choice.setCurrentText(label)
            dialog.table.selectRow(index)
            assert dialog.selected()==[index]
            work.edit(table,index,{**work.rows[table][index],**values})
            dialog.refresh()
        dialog.search.setText("BridgeSteel")
        assert dialog.table.rowCount()>0
        dialog.search.clear()
        assert dialog.save()
        work.set_load_parameters({"deck_dead_kNm":8})
        assert dialog.save()
        assert work.validate()[0].supports[638][3]==1
        with patch("project_editor_dialog.QFileDialog.getExistingDirectory",return_value=str(root/"invalid")), \
             patch.object(QMessageBox,"warning") as warning:
            dialog.open_project()
            warning.assert_called_once()
        assert dialog.workspace.path==b
        dialog.close()
        print("All five tables, selection/filter, assignments, save/Save As and failed open checked.")

        def gui(path):
            env={**os.environ,"FORTH_BRIDGE_MODEL_DATA":str(path),"FORTH_PHASE3_QT":tmp}
            process=subprocess.run([sys.executable,"-B",str(Path(__file__).resolve()),"--renderer"],
                    env=env,capture_output=True,text=True,timeout=90)
            assert process.returncode==0, process.stdout+process.stderr
            return json.loads(process.stdout.strip().splitlines()[-1])

        # Verify the production switching path requests an isolated process.
        primary=bridge.SolverApp()
        with patch.object(bridge.QProcess,"startDetached",return_value=(True,123)) as start, \
             patch.object(primary,"close"):
            assert primary._start_database(a)
            assert Path(start.call_args.args[1][-1]).resolve() == a.resolve()
        primary._skip_project_close_prompt=True
        primary.close()
        signatures=[gui(path) for path in (a,b,a)]
        assert signatures[0]==signatures[2]
        assert signatures[0]["coordinate"]!=signatures[1]["coordinate"]
        assert signatures[0]["member"]!=signatures[1]["member"]
        assert signatures[0]["support"]!=signatures[1]["support"]
        assert signatures[0]["response"]!=signatures[1]["response"]
        print("A/B/A fresh Windows renderer and result probes: "+json.dumps(signatures))

        report_code="""
import csv
from pathlib import Path
import bridge_core as core
import bridge_reports as reports
from forth_bridge_calculation_report import write_calculation_report
root=Path(core.DATA_DIR)
out=root/'verified_report'
reports.ROOT=root
reports.OUTPUT=out
reports.generate()
with (out/'load_cases.csv').open(encoding='utf-8-sig',newline='') as f:
    rows={row['case_id']:row for row in csv.DictReader(f)}
m,_,_,results,_=core.run_rev3_workflow()
assert m.load_cases[1].distributed_loads[0].magnitude==8.0
assert float(rows['2']['distributed_kN'])==results[1].totals['distributed']
assert 'Deck dead load is 8 kN/m' in (out/'analysis_report.txt').read_text(encoding='utf-8')
assert (out/'Forth_Bridge_Calculation_Report.pdf').read_bytes().startswith(b'%PDF')
print('Edited project report uses the saved 8 kN/m settings and exact independent fresh solve loads.')
"""
        proc=subprocess.run([sys.executable,"-B","-c",report_code],
              env={**os.environ,"FORTH_BRIDGE_MODEL_DATA":str(b)},
              capture_output=True,text=True,timeout=150)
        assert proc.returncode==0,proc.stdout+proc.stderr
        print(proc.stdout.strip().splitlines()[-1])


if __name__=="__main__":
    if "--renderer" in sys.argv:
        renderer_probe()
    else:
        main()
