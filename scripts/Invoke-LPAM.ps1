param(
    [ValidateSet('Check','Baseline')][string]$Mode='Check',
    [string]$MatlabPath='D:\MATLAB\R2024b\bin\matlab.exe',
    [ValidatePattern('^[0-9]+$')][string]$Pair='10',
    [ValidateRange(0,10000)][int]$MaxWidth=0,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$RunName=('run_'+(Get-Date -Format 'yyyyMMdd_HHmmss'))
)
$ErrorActionPreference='Stop'
$projectRoot=Split-Path -Parent $PSScriptRoot
if(-not (Test-Path -LiteralPath $MatlabPath)){throw "MATLAB not found: $MatlabPath"}
$matlabDir=(Join-Path $projectRoot 'matlab').Replace('\','/').Replace("'","''")
if($Mode -eq 'Check'){$action='check_environment;'}
else{$action="run_baseline('$Pair',$MaxWidth,'$RunName');"}
& $MatlabPath -batch "addpath('$matlabDir'); $action"
if($LASTEXITCODE -ne 0){throw "MATLAB failed with exit code $LASTEXITCODE"}
