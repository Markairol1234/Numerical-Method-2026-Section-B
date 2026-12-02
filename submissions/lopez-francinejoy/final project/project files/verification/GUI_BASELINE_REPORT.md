# Windows GUI startup verification

Date: 2026-11-25 (Asia/Manila)

A controlled automated probe created QApplication and the existing SolverApp with the Fusion style. It used temporary settings, pumped Qt events, selected the Loads and Model tabs, drew their Matplotlib canvases, switched the Model tab to OpenGL, requested a repaint, and closed the window. The probe captured Python callback exceptions and Qt messages. Manual interactive testing was outside this run.

The isolated environment offered Matplotlib and OpenGL. The optional PyVista dependencies were absent from this environment. Matplotlib started and drew both requested tabs. The OpenGL widget acquired a valid context, then paint failed twice in `GLBridgeView.projectionMatrix`. pyqtgraph 0.14.0 passed a tuple for `viewport`, and the application's override called `viewport.width()`. The automated GUI probe exited 1. No Qt warnings or warning dialogs were captured.

```text
QApplication platform: windows
Window visible: True
Tabs: ['Loads', 'Validation', 'Combinations', 'Results', 'Model']
Renderer options: ['Matplotlib', 'OpenGL']
Initial renderer: Matplotlib
Loads active: True canvas: ViewerCanvas axes: 1
Model active: True first display: True Matplotlib canvas: ViewerCanvas axes: 2
Active renderer: OpenGL OpenGL widget valid: True
Widget GL version: b'4.6.0 - Build 32.0.101.6733' GL error: 0
Elapsed seconds: 11.09
Python warnings: []
Qt messages: []
Dialogs: []
Unhandled callback exceptions: ['Traceback (most recent call last):\n  File "C:\\Projects\\Forth_Bridge\\.venv\\Lib\\site-packages\\pyqtgraph\\opengl\\GLViewWidget.py", line 217, in paintGL\n    self.paint(region=region, viewport=region)\n    ~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File "C:\\Projects\\Forth_Bridge\\.venv\\Lib\\site-packages\\pyqtgraph\\opengl\\GLViewWidget.py", line 224, in paint\n    self.setProjection(region, viewport)\n    ~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^\n  File "C:\\Projects\\Forth_Bridge\\.venv\\Lib\\site-packages\\pyqtgraph\\opengl\\GLViewWidget.py", line 141, in setProjection\n    m = self.projectionMatrix(region, viewport)\n  File "C:\\Projects\\Forth_Bridge\\bridge_app.py", line 1331, in projectionMatrix\n    aspect = max(float(viewport.width()) / max(viewport.height(), 1), 1e-6)\n                       ^^^^^^^^^^^^^^\nAttributeError: \'tuple\' object has no attribute \'width\'\n', 'Traceback (most recent call last):\n  File "C:\\Projects\\Forth_Bridge\\.venv\\Lib\\site-packages\\pyqtgraph\\opengl\\GLViewWidget.py", line 217, in paintGL\n    self.paint(region=region, viewport=region)\n    ~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File "C:\\Projects\\Forth_Bridge\\.venv\\Lib\\site-packages\\pyqtgraph\\opengl\\GLViewWidget.py", line 224, in paint\n    self.setProjection(region, viewport)\n    ~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^\n  File "C:\\Projects\\Forth_Bridge\\.venv\\Lib\\site-packages\\pyqtgraph\\opengl\\GLViewWidget.py", line 141, in setProjection\n    m = self.projectionMatrix(region, viewport)\n  File "C:\\Projects\\Forth_Bridge\\bridge_app.py", line 1331, in projectionMatrix\n    aspect = max(float(viewport.width()) / max(viewport.height(), 1), 1e-6)\n                       ^^^^^^^^^^^^^^\nAttributeError: \'tuple\' object has no attribute \'width\'\n']
```
