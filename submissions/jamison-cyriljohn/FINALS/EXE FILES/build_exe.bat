@echo off
REM Builds Solver5.exe (single file, no console window, red "T" icon). Run on Windows with Python 3.9+.
cd /d "%~dp0"
python -m pip install --upgrade pip pyinstaller pyqt6 matplotlib numpy openpyxl pillow
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name Solver5 --icon solver_icon.ico ^
  --add-data "solver_icon.ico;." ^
  SOLVER.py
echo.
echo Done. Your program is dist\Solver5.exe
pause
