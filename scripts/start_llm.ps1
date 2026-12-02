# Starts the local model as a small HTTP server on http://127.0.0.1:8080 (OpenAI-compatible API).
# The tool talks to this address. Stop it with Ctrl+C.
$Root   = Split-Path -Parent $PSScriptRoot
$Server = Get-ChildItem (Join-Path $Root "llm\llama.cpp") -Recurse -Filter "llama-server.exe" | Select-Object -First 1
if (-not $Server) { throw "llama-server.exe not found. Run scripts\setup_llm.ps1 first." }
& $Server.FullName -m (Join-Path $Root "llm\model.gguf") --host 127.0.0.1 --port 8080 -c 8192
