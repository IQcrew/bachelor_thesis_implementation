@echo off
rem Runs setup.py with Python 3.12 or newer. Without one, first gets uv and a Python into this folder.
rem A batch file: the PowerShell execution policy does not apply to it.
setlocal
set "ROOT=%~dp0.."
set "CHECK=import sys; sys.exit(sys.version_info < (3, 12))"
py -3 -c "%CHECK%" >nul 2>&1
if not errorlevel 1 goto with_py
python -c "%CHECK%" >nul 2>&1
if not errorlevel 1 goto with_python

set "UV=%ROOT%\.tools\uv\uv.exe"
if exist "%UV%" goto with_uv
set "ZIP=%ROOT%\.tools\uv.zip"
set "URL=https://github.com/astral-sh/uv/releases/download/0.13.12/uv-x86_64-pc-windows-msvc.zip"
set "SHA=12c4aa5774d2924cbc8b9b7a6b351951f9dfc5d7f11995742ed558434114bd1d"
echo No Python 3.12 or newer found, downloading %URL%
if not exist "%ROOT%\.tools\uv" mkdir "%ROOT%\.tools\uv"
"%SystemRoot%\System32\curl.exe" -fL -o "%ZIP%" "%URL%" || goto no_uv
"%SystemRoot%\System32\certutil.exe" -hashfile "%ZIP%" SHA256 | "%SystemRoot%\System32\findstr.exe" /i /x "%SHA%" >nul || goto no_uv
"%SystemRoot%\System32\tar.exe" -xf "%ZIP%" -C "%ROOT%\.tools\uv" || goto no_uv
del "%ZIP%"

:with_uv
set "UV_PYTHON_INSTALL_DIR=%ROOT%\.python"
set "UV_PYTHON_INSTALL_BIN=0"
set "UV_PYTHON_INSTALL_REGISTRY=0"
set "UV_CACHE_DIR=%ROOT%\.tools\uv-cache"
set "UV_SYSTEM_CERTS=1"
"%UV%" run --no-project --managed-python --python 3.12 "%~dp0setup.py" %*
exit /b

:with_py
py -3 "%~dp0setup.py" %*
exit /b

:with_python
python "%~dp0setup.py" %*
exit /b

:no_uv
echo setup: could not get uv. Install Python 3.12 or newer, then run setup again. 1>&2
exit /b 1
