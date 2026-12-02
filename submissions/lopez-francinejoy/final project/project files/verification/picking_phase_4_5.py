"""Controlled Qt scale-factor picking probe for Matplotlib Model canvas."""
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
from PyQt6.QtCore import QPoint, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bridge_app import SolverApp

app=QApplication([])
window=SolverApp()
window.tabs.setCurrentWidget(window.tab_model)
window.model_view_settings.renderer="Matplotlib"
window._set_model_renderer("Matplotlib")
app.processEvents()
canvas=window.model_canvas
canvas.draw()
ratio=canvas.device_pixel_ratio
positions=window._model_hit_positions
bounds=window.model_axes.get_window_extent()
for kind in ("node","member"):
    for idx,(item,key) in enumerate(window._model_hit_items):
        if item!=kind:
            continue
        x,y=positions[idx]
        point=QPoint(round(x/ratio), round(canvas.height()-y/ratio))
        physical=np.array([point.x()*ratio,(canvas.height()-point.y())*ratio])
        if not bounds.contains(*physical):
            continue
        distances=np.linalg.norm(positions-physical,axis=1)
        if np.argmin(distances)==idx and np.partition(distances,1)[1] > distances[idx]+ratio:
            with patch.object(window,"_show_detail"), patch.object(window,"_draw_model"):
                QTest.mouseClick(canvas,Qt.MouseButton.LeftButton,pos=point)
                assert window._selected==key,(kind,key,window._selected)
            print(f"scale {ratio:g}: picked {kind} {key}",flush=True)
            break
    else:
        raise AssertionError(f"No isolated projected {kind} target")
window._skip_project_close_prompt=True
window.close()
