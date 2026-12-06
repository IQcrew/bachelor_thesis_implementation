@rem Quick functional check of the tool (about 2 minutes, not a benchmark): smoke.cmd [--fast] [--only PATTERN] [--list]
@"%~dp0.venv\Scripts\python.exe" "%~dp0scripts\smoke.py" %*
