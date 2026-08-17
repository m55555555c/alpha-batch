$ErrorActionPreference = "Stop"
$root=$PSScriptRoot; $workspace=(Resolve-Path -LiteralPath "$root\..\..").Path
$manifest=Get-Content -Raw -LiteralPath "$root\manifest.json"|ConvertFrom-Json
$python="$workspace\.venv\Scripts\python.exe"
function Resolve-W([string]$v){if([IO.Path]::IsPathRooted($v)){return $v};return [IO.Path]::GetFullPath((Join-Path $workspace $v))}
function Q([string]$v){return '"'+$v.Replace('"','\"')+'"'}
$script=Resolve-W $manifest.zbrush_script; $zpr=Resolve-W $manifest.test_zpr_path; $stroke=Resolve-W $manifest.stroke_path
New-Item -ItemType Directory -Force -Path "$root\renders","$root\results"|Out-Null
& $python "$root\scripts\generate_variants.py"
if($LASTEXITCODE -ne 0){throw "Generation failed: $LASTEXITCODE"}
$jobs=@()
foreach($variant in $manifest.generated_variants){
    $alpha="$root\alphas\$($variant.id).tif";$render="$root\renders\$($variant.id).png";$resultPath="$root\results\$($variant.id).json"
    foreach($path in @($render,$resultPath)){if(Test-Path -LiteralPath $path){throw "Refusing to overwrite: $path"}}
    $args=@("-batch","-script",$script,$alpha,$render,$resultPath,[string]$manifest.z_intensity,$stroke,$zpr)|ForEach-Object{Q ([string]$_)}
    $process=Start-Process -FilePath $manifest.zbrush_executable -ArgumentList $args -WindowStyle Hidden -Wait -PassThru
    if(-not(Test-Path -LiteralPath $resultPath)){throw "No result for $($variant.id); exit $($process.ExitCode)"}
    $result=Get-Content -Raw -LiteralPath $resultPath|ConvertFrom-Json
    if(-not $result.success -or -not(Test-Path -LiteralPath $render)){throw "ZBrush failed for $($variant.id): $($result.error)"}
    $jobs += [PSCustomObject]@{id=$variant.id;alpha_path=$alpha;render_path=$render;result_path=$resultPath;success=$true}
    Write-Output "Rendered $($variant.id)"
}
$old=$manifest.existing_baseline
$jobs += [PSCustomObject]@{id=$old.id;alpha_path=(Resolve-W $old.alpha_path);render_path=(Resolve-W $old.render_path);result_path=(Resolve-W $old.result_path);success=$true;reused=$true}
[PSCustomObject]@{experiment="fur_source_02_validation";source_path=$manifest.source_path;test_zpr_path=$manifest.test_zpr_path;stroke_path=$manifest.stroke_path;z_intensity=$manifest.z_intensity;fixed_options=$manifest.fixed_options;jobs=$jobs}|ConvertTo-Json -Depth 5|Set-Content "$root\experiment_result.json" -Encoding utf8
& $python "$root\scripts\compare_outputs.py"
if($LASTEXITCODE -ne 0){throw "Comparison failed: $LASTEXITCODE"}
