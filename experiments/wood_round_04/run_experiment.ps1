$ErrorActionPreference = "Stop"
$experimentRoot = $PSScriptRoot
$workspaceRoot = (Resolve-Path -LiteralPath (Join-Path $experimentRoot "..\..")).Path
$manifest = Get-Content -Raw "$experimentRoot\manifest.json" | ConvertFrom-Json
$python = "$workspaceRoot\.venv\Scripts\python.exe"
function Resolve-WorkspacePath([string]$v) { if ([IO.Path]::IsPathRooted($v)) { return $v }; return [IO.Path]::GetFullPath((Join-Path $workspaceRoot $v)) }
function Q([string]$v) { return '"' + $v.Replace('"', '\"') + '"' }
$script=Resolve-WorkspacePath $manifest.zbrush_script; $zpr=Resolve-WorkspacePath $manifest.test_zpr_path; $stroke=Resolve-WorkspacePath $manifest.stroke_path
New-Item -ItemType Directory -Force -Path "$experimentRoot\renders", "$experimentRoot\results" | Out-Null
& $python "$experimentRoot\scripts\generate_comparison.py"
if($LASTEXITCODE -ne 0){throw "Generation failed: $LASTEXITCODE"}
$generated=Get-Content -Raw "$experimentRoot\generated.json"|ConvertFrom-Json
$jobs=@()
foreach($item in $generated.generated){
    $render="$experimentRoot\renders\$($item.id).png"; $resultPath="$experimentRoot\results\$($item.id).json"
    foreach($path in @($render,$resultPath)){if(Test-Path $path){throw "Refusing to overwrite: $path"}}
    $args=@("-batch","-script",$script,$item.alpha_path,$render,$resultPath,[string]$manifest.z_intensity,$stroke,$zpr)|ForEach-Object{Q ([string]$_)}
    $process=Start-Process -FilePath $manifest.zbrush_executable -ArgumentList $args -WindowStyle Hidden -Wait -PassThru
    if(-not(Test-Path $resultPath)){throw "No result for $($item.id); exit $($process.ExitCode)"}
    $result=Get-Content -Raw $resultPath|ConvertFrom-Json
    if(-not $result.success -or -not(Test-Path $render)){throw "ZBrush failed for $($item.id): $($result.error)"}
    $jobs += [PSCustomObject]@{id=$item.id;source_name=$item.source_name;variant=$item.variant;alpha_path=$item.alpha_path;render_path=$render;success=$true}
    Write-Output "Rendered $($item.id)"
}
[PSCustomObject]@{experiment="wood_round_04";jobs=$jobs}|ConvertTo-Json -Depth 5|Set-Content "$experimentRoot\experiment_result.json" -Encoding utf8
