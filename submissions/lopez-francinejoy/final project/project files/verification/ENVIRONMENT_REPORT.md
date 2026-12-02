# Windows environment verification

Date: 2026-11-25 (Asia/Manila)

The approved project-specific .venv was installed with `python -m pip install -r requirements.txt PyOpenGL pyqtgraph`. The OpenGL renderer imports pyqtgraph.opengl and uses PyOpenGL. The unchanged manifest declares NumPy, SciPy and Matplotlib and pins PyQt6 to 6.10.2 for Windows Application Control compatibility. Global packages were left untouched.

The import probe used the isolated interpreter, created QApplication on the Windows platform, drew a QtAgg figure and made a Qt OpenGL context current on an offscreen surface. The Qt compile-time version below is reported by QT_VERSION_STR. PyQt6 and its Qt wheel versions were 6.10.2.

```text
No broken requirements found.
C:\Projects\Forth_Bridge\.venv\Scripts\python.exe 3.14.7 (tags/v3.14.7:823f032, Aug  5 2026, 10:51:32) [MSC v.1944 64 bit (AMD64)] isolated: True
numpy 2.5.5
scipy 1.18.1
matplotlib 3.11.2
PyQt6 6.10.2
PyOpenGL 3.1.10
pyqtgraph 0.14.0
Qt 6.10.0 6.10.2 windows
Matplotlib canvas draw QtAgg
OpenGL context created/current: True True
OpenGL version/renderer: b'4.6.0 - Build 32.0.101.6733' b'Intel(R) UHD Graphics'
```

The application's OpenGL paint check is recorded separately in GUI_BASELINE_REPORT.md.
