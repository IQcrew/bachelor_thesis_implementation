# Starts the local model as a small HTTP server on http://127.0.0.1:8080 (OpenAI-compatible API).
# The tool talks to this address. Stop it with Ctrl+C.
# Runs on the NVIDIA GPU if there is one and setup_llm.ps1 got the CUDA build; -Cpu forces the CPU.
param([switch]$Cpu, [int]$Port = 8080)

$Root = Split-Path -Parent $PSScriptRoot

function Find-Server($folder) {
    Get-ChildItem (Join-Path $Root "llm\$folder") -Recurse -Filter "llama-server.exe" -ErrorAction SilentlyContinue |
        Select-Object -First 1
}

$Server = $null
$Options = @()
if (-not $Cpu -and (Get-Command nvidia-smi -ErrorAction SilentlyContinue)) {
    $Server = Find-Server "llama.cpp-cuda"
    # all layers on the GPU; the prompt cache is kept small, as it takes ordinary memory
    if ($Server) { $Options = @("-ngl", "99", "--cache-ram", "512") }
}
if (-not $Server) { $Server = Find-Server "llama.cpp" }
if (-not $Server) { throw "llama-server.exe not found. Run scripts\setup_llm.ps1 first." }
Write-Host "Model server: $($Server.FullName)"
& $Server.FullName -m (Join-Path $Root "llm\model.gguf") --host 127.0.0.1 --port $Port -c 8192 @Options
