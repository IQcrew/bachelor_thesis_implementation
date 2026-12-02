# Downloads a portable llama.cpp (CPU build for Windows x64) and the Qwen3.5 4B model
# into llm\ inside this repository. No installation, no account. llm\ is in .gitignore.
# Usage (from the repository folder):  powershell -ExecutionPolicy Bypass -File scripts\setup_llm.ps1

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"   # makes Invoke-WebRequest much faster

$Root   = Split-Path -Parent $PSScriptRoot
$LlmDir = Join-Path $Root "llm"
$BinDir = Join-Path $LlmDir "llama.cpp"
$ModelRepo = "unsloth/Qwen3.5-4B-GGUF"      # Apache 2.0
$Quant  = "Q4_K_M"                           # about 2.7 GB

New-Item -ItemType Directory -Force -Path $BinDir | Out-Null

# 1. llama.cpp: latest release, Windows CPU x64 zip
$rel = Invoke-RestMethod "https://api.github.com/repos/ggml-org/llama.cpp/releases/latest"
# A stable release (vX.Y.Z) holds only nightly-tag.txt, naming the build (bNNNNN) that has the binaries.
$ptr = $rel.assets | Where-Object { $_.name -eq "nightly-tag.txt" } | Select-Object -First 1
if ($ptr) {
    $tagFile = Join-Path $LlmDir "nightly-tag.txt"
    Invoke-WebRequest $ptr.browser_download_url -OutFile $tagFile -UseBasicParsing
    $tag = (Get-Content $tagFile -Raw).Trim()
    Remove-Item $tagFile
    if ($tag -notmatch "^b\d+$") { throw "Unexpected build tag in release $($rel.tag_name): $tag" }
    $rel = Invoke-RestMethod "https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/$tag"
}
$asset = $rel.assets | Where-Object { $_.name -match "bin-win-cpu-x64\.zip$" } | Select-Object -First 1
if (-not $asset) { throw "No Windows CPU zip in release $($rel.tag_name). Assets: $($rel.assets.name -join ', ')" }
Write-Host "llama.cpp $($rel.tag_name): $($asset.name)"
$zip = Join-Path $LlmDir $asset.name
Invoke-WebRequest $asset.browser_download_url -OutFile $zip
Expand-Archive $zip -DestinationPath $BinDir -Force
Remove-Item $zip
Set-Content (Join-Path $LlmDir "llama_cpp_version.txt") $rel.tag_name

# 2. Model: the GGUF file for the chosen quantisation
$info = Invoke-RestMethod "https://huggingface.co/api/models/$ModelRepo"
$file = $info.siblings.rfilename | Where-Object { $_ -match "$Quant\.gguf$" } | Select-Object -First 1
if (-not $file) { throw "No $Quant file in $ModelRepo. Files: $($info.siblings.rfilename -join ', ')" }
Write-Host "Model: $ModelRepo/$file"
$modelPath = Join-Path $LlmDir "model.gguf"
Invoke-WebRequest "https://huggingface.co/$ModelRepo/resolve/main/$file" -OutFile $modelPath
Set-Content (Join-Path $LlmDir "model_source.txt") "$ModelRepo/$file"

Write-Host ""
Write-Host "Done. Start the model with:  powershell -File scripts\start_llm.ps1"
