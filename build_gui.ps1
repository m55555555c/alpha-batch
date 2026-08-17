$ErrorActionPreference = "Stop"

$workspaceRoot = $PSScriptRoot
$python = Join-Path $workspaceRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    throw "Virtual environment not found. Create .venv and install the build dependencies first."
}

& $python -m PyInstaller `
    --noconfirm `
    --clean `
    --windowed `
    --onedir `
    --name alpha-batch `
    --distpath (Join-Path $workspaceRoot "dist") `
    --workpath (Join-Path $workspaceRoot "build") `
    --specpath $workspaceRoot `
    (Join-Path $workspaceRoot "src\alpha_batch\gui.py")

if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed with exit code $LASTEXITCODE"
}

Write-Output "Built: $(Join-Path $workspaceRoot 'dist\alpha-batch\alpha-batch.exe')"
