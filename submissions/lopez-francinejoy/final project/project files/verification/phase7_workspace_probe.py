"""Native/offscreen structural workspace integration probe."""
import os
from tempfile import TemporaryDirectory
from PyQt6.QtCore import QSettings
import sys
from pathlib import Path
from unittest.mock import patch
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge_app import SolverApp
from project_editor_dialog import ProjectEditor
from project_workspace import ProjectWorkspace
import bridge_core as core

app = QApplication([])
prefs = TemporaryDirectory()
with patch("structural_workspace.QSettings",
           return_value=QSettings(prefs.name + "/layout.ini", QSettings.Format.IniFormat)):
    window = SolverApp()
window.resize(int(os.environ.get("FORTH_PHASE7_WIDTH","1150")), 770)
app.processEvents()
assert [window.ribbon.tabText(i) for i in range(window.ribbon.count())] == [
    "Home", "Modify", "View", "Drawing", "Spreadsheets", "Advanced", "Results"]
assert [window.tabs.tabText(i) for i in range(window.tabs.count())] == [
    "Loads", "Validation", "Combinations", "Results", "Model"]
with patch.object(window, "_show_project_editor") as open_editor:
    window._workspace_actions["Members"].trigger()
    assert open_editor.call_args.kwargs == {"table": "Members"}
tree = window.structural_explorer
node = tree.topLevelItem(0).child(0).child(0).child(0)
tree.itemClicked.emit(node, 0)
assert window._selected == 1 and "NODE N1" in window.structural_properties.toPlainText()
assert tree.currentItem() == node
assert "analysis none" in window.workspace_status.text()
from PyQt6.QtWidgets import QScrollArea
overflow = next(widget for widget in window.tab_model.findChildren(QScrollArea)
                if widget.widget() is not None and widget.widget().objectName() == "ModelToolbar")
assert overflow.widget().width() >= overflow.widget().minimumWidth()
print("Model command overflow maximum:", overflow.horizontalScrollBar().maximum())
if os.environ.get("FORTH_PHASE7_CAPTURE"):
    app.processEvents()
    assert window.grab().save(os.environ["FORTH_PHASE7_CAPTURE"])
case_item = tree.topLevelItem(0).child(2).child(0).child(0)
tree.itemClicked.emit(case_item, 0)
assert window.tabs.currentWidget() is window.tab_loads and window._current()[0].id == 1
editor = ProjectEditor(ProjectWorkspace.open(core.DATA_DIR))
editor.search.setText("NONSENSE_IMPOSSIBLE")
assert editor.table.model().rowCount() == 0
editor.search.clear()
editor.table.sortByColumn(0, Qt.SortOrder.DescendingOrder)
editor.table.selectRow(0)
index, = editor.selected()
row = editor.workspace.rows["nodes.csv"][index]
assert editor.table.model().index(0,0).data() == row["node_id"]
editor.copy_rows()
assert row["node_id"] in app.clipboard().text()
from io import StringIO
import csv
fields=editor.workspace.headers["nodes.csv"]
def paste(row):
    stream=StringIO()
    csv.writer(stream,delimiter="\t").writerow(row[field] for field in fields)
    editor.paste_selected_records(stream.getvalue())
try:
    paste({**row,"x_m":"nan"})
except ValueError:
    assert editor.workspace.rows["nodes.csv"][index] == row
else:
    raise AssertionError("Invalid paste accepted")
paste({**row,"x_m":str(float(row["x_m"])+0.1)})
assert editor.workspace.dirty
print("Seven ribbon categories, five workspaces, routed editor, Explorer selection, proxy sort/filter, clipboard copy and validated draft paste passed.")
editor.done(0)
window._skip_project_close_prompt=True
window.close()
