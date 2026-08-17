$ErrorActionPreference = "Stop"
$experimentRoot = $PSScriptRoot
$workspaceRoot = (Resolve-Path -LiteralPath (Join-Path $experimentRoot "..\..")).Path
$manifest = Get-Content -Raw -LiteralPath "$experimentRoot\manifest.json" | ConvertFrom-Json
$python = "$workspaceRoot\.venv\Scripts\python.exe"
function Resolve-WorkspacePath([string]$value) { if ([IO.Path]::IsPathRooted($value)) { return $value }; return [IO.Path]::GetFullPath((Join-Path $workspaceRoot $value)) }
function Q([string]$value) { return '"' + $value.Replace('"', '\"') + '"' }
$script=Resolve-WorkspacePath $manifest.zbrush_script; $zpr=Resolve-WorkspacePath $manifest.test_zpr_path; $stroke=Resolve-WorkspacePath $manifest.stroke_path
New-Item -ItemType Directory -Force -Path "$experimentRoot\renders", "$experimentRoot\results" | Out-Null
& $python "$experimentRoot\scripts\generate_variants.py"
if($LASTEXITCODE -ne 0){throw "Alpha generation failed: $LASTEXITCODE"}
$jobs=@()
foreach($variant in $manifest.variants){
    $alpha="$experimentRoot\alphas\$($variant.id).tif"; $render="$experimentRoot\renders\$($variant.id).png"; $resultPath="$experimentRoot\results\$($variant.id).json"
    foreach($path in @($render,$resultPath)){if(Test-Path -LiteralPath $path){throw "Refusing to overwrite: $path"}}
    $args=@("-batch","-script",$script,$alpha,$render,$resultPath,[string]$manifest.z_intensity,$stroke,$zpr)|ForEach-Object{Q ([string]$_)}
    $process=Start-Process -FilePath $manifest.zbrush_executable -ArgumentList $args -WindowStyle Hidden -Wait -PassThru
    if(-not(Test-Path -LiteralPath $resultPath)){throw "No result for $($variant.id); exit $($process.ExitCode)"}
    $result=Get-Content -Raw -LiteralPath $resultPath|ConvertFrom-Json
    if(-not $result.success -or -not(Test-Path -LiteralPath $render)){throw "ZBrush failed for $($variant.id): $($result.error)"}
    $jobs += [PSCustomObject]@{id=$variant.id;alpha_path=$alpha;render_path=$render;result_path=$resultPath;success=$true}
    Write-Output "Rendered $($variant.id)"
}
[PSCustomObject]@{experiment="fur_round_04";source_path=$manifest.source_path;test_zpr_path=$manifest.test_zpr_path;stroke_path=$manifest.stroke_path;z_intensity=$manifest.z_intensity;fixed_options=$manifest.fixed_options;jobs=$jobs}|ConvertTo-Json -Depth 5|Set-Content "$experimentRoot\experiment_result.json" -Encoding utf8
& $python "$experimentRoot\scripts\compare_outputs.py"
if($LASTEXITCODE -ne 0){throw "Comparison failed: $LASTEXITCODE"}
