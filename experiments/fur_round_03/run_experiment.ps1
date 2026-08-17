$ErrorActionPreference = "Stop"
$experimentRoot = $PSScriptRoot
$workspaceRoot = (Resolve-Path -LiteralPath (Join-Path $experimentRoot "..\..")).Path
$manifest = Get-Content -Raw -LiteralPath (Join-Path $experimentRoot "manifest.json") | ConvertFrom-Json
$python = Join-Path $workspaceRoot ".venv\Scripts\python.exe"
function Resolve-WorkspacePath([string]$value) { if ([IO.Path]::IsPathRooted($value)) { return $value }; return [IO.Path]::GetFullPath((Join-Path $workspaceRoot $value)) }
function Quote-ProcessArgument([string]$value) { return '"' + $value.Replace('"', '\"') + '"' }
$zbrushScript=Resolve-WorkspacePath $manifest.zbrush_script; $testZprPath=Resolve-WorkspacePath $manifest.test_zpr_path; $strokePath=Resolve-WorkspacePath $manifest.stroke_path
New-Item -ItemType Directory -Force -Path "$experimentRoot\renders", "$experimentRoot\results" | Out-Null
& $python "$experimentRoot\scripts\generate_variants.py"
if ($LASTEXITCODE -ne 0) { throw "Alpha generation failed: $LASTEXITCODE" }
$jobs=@()
foreach($variant in $manifest.variants){
    $alphaPath="$experimentRoot\alphas\$($variant.id).tif"; $renderPath="$experimentRoot\renders\$($variant.id).png"; $resultPath="$experimentRoot\results\$($variant.id).json"
    foreach($path in @($renderPath,$resultPath)){if(Test-Path -LiteralPath $path){throw "Refusing to overwrite: $path"}}
    $arguments=@("-batch","-script",$zbrushScript,$alphaPath,$renderPath,$resultPath,[string]$manifest.z_intensity,$strokePath,$testZprPath)|ForEach-Object{Quote-ProcessArgument ([string]$_)}
    $process=Start-Process -FilePath $manifest.zbrush_executable -ArgumentList $arguments -WindowStyle Hidden -Wait -PassThru
    if(-not(Test-Path -LiteralPath $resultPath)){throw "No ZBrush result for $($variant.id); exit $($process.ExitCode)"}
    $result=Get-Content -Raw -LiteralPath $resultPath|ConvertFrom-Json
    if(-not $result.success -or -not(Test-Path -LiteralPath $renderPath)){throw "ZBrush failed for $($variant.id): $($result.error)"}
    $jobs += [PSCustomObject]@{id=$variant.id;alpha_path=$alphaPath;render_path=$renderPath;result_path=$resultPath;success=$true}
    Write-Output "Rendered $($variant.id)"
}
[PSCustomObject]@{experiment="fur_round_03";source_path=$manifest.source_path;test_zpr_path=$manifest.test_zpr_path;stroke_path=$manifest.stroke_path;z_intensity=$manifest.z_intensity;fixed_options=$manifest.fixed_options;jobs=$jobs}|ConvertTo-Json -Depth 5|Set-Content "$experimentRoot\experiment_result.json" -Encoding utf8
& $python "$experimentRoot\scripts\compare_outputs.py"
if ($LASTEXITCODE -ne 0) { throw "Comparison failed: $LASTEXITCODE" }
