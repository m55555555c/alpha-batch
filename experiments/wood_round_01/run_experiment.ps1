$ErrorActionPreference = "Stop"

$experimentRoot = $PSScriptRoot
$workspaceRoot = (Resolve-Path -LiteralPath (Join-Path $experimentRoot "..\..")).Path
$manifest = Get-Content -Raw -LiteralPath (Join-Path $experimentRoot "manifest.json") | ConvertFrom-Json
$python = Join-Path $workspaceRoot ".venv\Scripts\python.exe"

function Resolve-WorkspacePath([string]$value) {
    if ([System.IO.Path]::IsPathRooted($value)) { return $value }
    return [System.IO.Path]::GetFullPath((Join-Path $workspaceRoot $value))
}
function Quote-ProcessArgument([string]$value) {
    return '"' + $value.Replace('"', '\"') + '"'
}

$zbrushScript = Resolve-WorkspacePath $manifest.zbrush_script
$testZprPath = Resolve-WorkspacePath $manifest.test_zpr_path
$strokePath = Resolve-WorkspacePath $manifest.stroke_path
New-Item -ItemType Directory -Force -Path (Join-Path $experimentRoot "renders"), (Join-Path $experimentRoot "results") | Out-Null

& $python (Join-Path $experimentRoot "scripts\generate_baseline.py")
if ($LASTEXITCODE -ne 0) { throw "Alpha generation failed with exit code $LASTEXITCODE" }
$generated = Get-Content -Raw -LiteralPath (Join-Path $experimentRoot "generated.json") | ConvertFrom-Json

$jobs = @()
foreach ($item in $generated.generated) {
    $renderPath = Join-Path $experimentRoot "renders\$($item.id).png"
    $resultPath = Join-Path $experimentRoot "results\$($item.id).json"
    foreach ($path in @($renderPath, $resultPath)) {
        if (Test-Path -LiteralPath $path) { throw "Refusing to overwrite: $path" }
    }
    $arguments = @(
        "-batch", "-script", $zbrushScript, $item.alpha_path, $renderPath,
        $resultPath, [string]$manifest.z_intensity, $strokePath, $testZprPath
    ) | ForEach-Object { Quote-ProcessArgument ([string]$_) }
    $process = Start-Process -FilePath $manifest.zbrush_executable -ArgumentList $arguments -WindowStyle Hidden -Wait -PassThru
    if (-not (Test-Path -LiteralPath $resultPath -PathType Leaf)) {
        throw "ZBrush did not create result for $($item.id); exit $($process.ExitCode)"
    }
    $result = Get-Content -Raw -LiteralPath $resultPath | ConvertFrom-Json
    if (-not $result.success -or -not (Test-Path -LiteralPath $renderPath -PathType Leaf)) {
        throw "ZBrush failed for $($item.id): $($result.error)"
    }
    $jobs += [PSCustomObject]@{
        id = $item.id
        source_path = $item.source_path
        alpha_path = $item.alpha_path
        render_path = $renderPath
        result_path = $resultPath
        success = $true
    }
    Write-Output "Rendered $($item.id)"
}

$summaryPath = Join-Path $experimentRoot "experiment_result.json"
if (Test-Path -LiteralPath $summaryPath) { throw "Refusing to overwrite: $summaryPath" }
[PSCustomObject]@{
    experiment = "wood_round_01"
    method = $manifest.method
    preset = $manifest.preset
    options = $manifest.options
    z_intensity = $manifest.z_intensity
    jobs = $jobs
} | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $summaryPath -Encoding utf8
