param(
  [string]$ModelName = "santora-omni:7.8.9",
  [string]$GgufPath = ".\models\gguf\santora-omni-7.8.9.Q4_K_M.gguf"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$ModelFile = Join-Path $Root "ollama\Modelfile"
$ResolvedGguf = Resolve-Path -Path (Join-Path $Root $GgufPath) -ErrorAction SilentlyContinue

if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
  throw "Ollama is not installed. Install it from https://ollama.com/download, then rerun this script."
}

if (-not $ResolvedGguf) {
  throw "GGUF not found at $GgufPath. Run fine_tune.py with --save-gguf or place the GGUF there."
}

$TempModelFile = Join-Path $env:TEMP "SantoraOmni.Modelfile"
(Get-Content $ModelFile) -replace "^\s*FROM\s+.*$", "FROM $($ResolvedGguf.Path)" | Set-Content $TempModelFile -Encoding UTF8
ollama create $ModelName -f $TempModelFile
ollama show $ModelName
Write-Host "Run: ollama run $ModelName"
