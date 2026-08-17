$ErrorActionPreference = "Stop"

$experimentRoot = $PSScriptRoot
$workspaceRoot = (Resolve-Path -LiteralPath (Join-Path $experimentRoot "..\..")).Path
$manifest = Get-Content -Raw -LiteralPath (Join-Path $experimentRoot "manifest.json") | ConvertFrom-Json
$python = Join-Path $workspaceRoot ".venv\Scripts\python.exe"

function Resolve-WorkspacePath([string]$value) {
    if ([System.IO.Path]::IsPathRooted($value)) { return $value }
    return [System.IO.Path]::GetFullPath((Join-Path $workspaceRoot $value))
}

$zbrushScript = Resolve-WorkspacePath $manifest.zbrush_script
$testZprPath = Resolve-WorkspacePath $manifest.test_zpr_path
$strokePath = Resolve-WorkspacePath $manifest.stroke_path

& $python (Join-Path $experimentRoot "scripts\generate_variants.py")
if ($LASTEXITCODE -ne 0) {
    throw "Alpha variant generation failed with exit code $LASTEXITCODE"
}

function Quote-ProcessArgument([string]$value) {
    return '"' + $value.Replace('"', '\"') + '"'
}

$jobResults = @()
foreach ($variant in $manifest.variants) {
    $alphaPath = Join-Path $experimentRoot "alphas\$($variant.id).tif"
    $renderPath = Join-Path $experimentRoot "renders\$($variant.id).png"
    $resultPath = Join-Path $experimentRoot "results\$($variant.id).json"
    foreach ($outputPath in @($renderPath, $resultPath)) {
        if (Test-Path -LiteralPath $outputPath) {
            throw "Refusing to overwrite experiment artifact: $outputPath"
        }
    }

    $arguments = @(
        "-batch"
        "-script", $zbrushScript
        $alphaPath
        $renderPath
        $resultPath
        [string]$manifest.z_intensity
        $strokePath
        $testZprPath
    )
    $quotedArguments = $arguments | ForEach-Object { Quote-ProcessArgument ([string]$_) }
    $process = Start-Process `
        -FilePath $manifest.zbrush_executable `
        -ArgumentList $quotedArguments `
        -WindowStyle Hidden `
        -Wait `
        -PassThru

    if (-not (Test-Path -LiteralPath $resultPath -PathType Leaf)) {
        throw "ZBrush did not create a result for $($variant.id); exit code $($process.ExitCode)"
    }
    $result = Get-Content -Raw -LiteralPath $resultPath | ConvertFrom-Json
    if (-not $result.success -or -not (Test-Path -LiteralPath $renderPath -PathType Leaf)) {
        throw "ZBrush test failed for $($variant.id): $($result.error)"
    }
    $jobResults += [PSCustomObject]@{
        id = $variant.id
        success = $result.success
        render_path = $renderPath
        result_path = $resultPath
        render_bytes = (Get-Item -LiteralPath $renderPath).Length
    }
    Write-Output "Rendered $($variant.id)"
}

$summaryPath = Join-Path $experimentRoot "experiment_result.json"
if (Test-Path -LiteralPath $summaryPath) {
    throw "Refusing to overwrite experiment summary: $summaryPath"
}
[PSCustomObject]@{
    source_path = $manifest.source_path
    test_zpr_path = $manifest.test_zpr_path
    stroke_path = $manifest.stroke_path
    z_intensity = $manifest.z_intensity
    jobs = $jobResults
} | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $summaryPath -Encoding utf8
