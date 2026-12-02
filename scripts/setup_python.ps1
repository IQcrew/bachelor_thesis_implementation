# Downloads uv, its own Python 3.12 and the Python packages into .tools\, .python\ and .venv\
# inside this repository. No system Python, no change to PATH. The folders are in .gitignore.
# Safe to run again: whatever is already there is kept.
# Usage (from the repository folder):  powershell -ExecutionPolicy Bypass -File scripts\setup_python.ps1

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"   # makes Invoke-WebRequest much faster

$Root     = Split-Path -Parent $PSScriptRoot
$ToolsDir = Join-Path $Root ".tools"
$UvDir    = Join-Path $ToolsDir "uv"
$Uv       = Join-Path $UvDir "uv.exe"
$Venv     = Join-Path $Root ".venv"
$Python   = Join-Path $Venv "Scripts\python.exe"
$Packages = @("xgboost", "numpy", "pandas", "scikit-learn")

# 1. uv: standalone Windows x64 zip from its GitHub releases, checked against the published SHA-256
if (-not (Test-Path $Uv)) {
    New-Item -ItemType Directory -Force -Path $UvDir | Out-Null
    $url = "https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip"
    $zip = Join-Path $ToolsDir "uv.zip"
    $sum = Join-Path $ToolsDir "uv.zip.sha256"
    Invoke-WebRequest $url -OutFile $zip -UseBasicParsing
    Invoke-WebRequest "$url.sha256" -OutFile $sum -UseBasicParsing
    $expected = ((Get-Content $sum -Raw).Trim() -split "\s+")[0]
    if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne $expected) { throw "SHA-256 of $zip does not match $expected" }
    Expand-Archive $zip -DestinationPath $UvDir -Force
    Remove-Item $zip, $sum
}
& $Uv --version
if ($LASTEXITCODE -ne 0) { throw "uv does not run" }

# 2. Python 3.12 in .python\ and the virtual environment in .venv\
$env:UV_PYTHON_INSTALL_DIR = Join-Path $Root ".python"
$env:UV_PYTHON_INSTALL_BIN = "0"           # no python.exe links outside the repository
$env:UV_PYTHON_INSTALL_REGISTRY = "0"      # no entry in the Windows registry
if (-not (Test-Path $Python)) {
    & $Uv venv --managed-python --python 3.12 $Venv
    if ($LASTEXITCODE -ne 0) { throw "uv venv failed" }
}

# 3. Packages, and the tool itself (src	sel, editable) with the dependencies in pyproject.toml
& $Uv pip install --python $Python @Packages -e $Root
if ($LASTEXITCODE -ne 0) { throw "uv pip install failed" }

# 4. Check
& $Python -c "import sys, xgboost, sklearn, yaml, tsel; print('Python', sys.version.split()[0], '| xgboost', xgboost.__version__, '| scikit-learn', sklearn.__version__)"
if ($LASTEXITCODE -ne 0) { throw "The installed packages do not import" }

Write-Host ""
Write-Host "Done. Activate with:  .venv\Scripts\activate"
