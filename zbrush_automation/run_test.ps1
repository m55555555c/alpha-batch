$ErrorActionPreference = "Stop"

$automationRoot = $PSScriptRoot
$workspaceRoot = (Resolve-Path -LiteralPath (Join-Path $automationRoot "..")).Path
$configPath = Join-Path $automationRoot "config\test_job.json"
$scriptPath = Join-Path $automationRoot "scripts\test_alpha.py"
$job = Get-Content -Raw -LiteralPath $configPath | ConvertFrom-Json

function Resolve-WorkspacePath([string]$value) {
    if ([System.IO.Path]::IsPathRooted($value)) { return $value }
    return [System.IO.Path]::GetFullPath((Join-Path $workspaceRoot $value))
}

$alphaPath = Resolve-WorkspacePath $job.alpha_path
$testZprPath = Resolve-WorkspacePath $job.test_zpr_path
$outputRenderPath = Resolve-WorkspacePath $job.output_render_path
$resultJsonPath = Resolve-WorkspacePath $job.result_json_path
$strokePath = if ($job.stroke_path) { Resolve-WorkspacePath $job.stroke_path } else { $null }

foreach ($path in @($job.zbrush_executable, $alphaPath, $testZprPath, $scriptPath)) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
        throw "Required file does not exist: $path"
    }
}

foreach ($outputPath in @($outputRenderPath, $resultJsonPath)) {
    if (Test-Path -LiteralPath $outputPath) {
        throw "Refusing to overwrite existing result: $outputPath"
    }
}

$arguments = @(
    "-batch"
    "-script", $scriptPath
    $alphaPath
    $outputRenderPath
    $resultJsonPath
    [string]$job.z_intensity
)

if ($null -ne $strokePath) {
    $arguments += $strokePath
}

# Maxon requires the project path to be the final command-line argument.
$arguments += $testZprPath

function Quote-ProcessArgument([string]$value) {
    return '"' + $value.Replace('"', '\"') + '"'
}

$quotedArguments = $arguments | ForEach-Object { Quote-ProcessArgument ([string]$_) }
$process = Start-Process `
    -FilePath $job.zbrush_executable `
    -ArgumentList $quotedArguments `
    -WindowStyle Hidden `
    -Wait `
    -PassThru

if (-not (Test-Path -LiteralPath $resultJsonPath -PathType Leaf)) {
    throw "ZBrush exited without creating result.json (exit code $($process.ExitCode))"
}

$result = Get-Content -Raw -LiteralPath $resultJsonPath | ConvertFrom-Json
if (-not $result.success) {
    throw "ZBrush Alpha test failed: $($result.error)"
}
if (-not (Test-Path -LiteralPath $outputRenderPath -PathType Leaf)) {
    throw "ZBrush reported success but did not create the render"
}

exit $process.ExitCode
