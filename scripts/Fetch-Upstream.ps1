param([string]$Destination=(Join-Path (Split-Path -Parent $PSScriptRoot) 'third_party'))
$ErrorActionPreference='Stop'
$commit='c82c91a7817035a49c74783590cb534676480092'
$checkout=Join-Path $Destination 'LPAM_seam-cutting-main'
if(Test-Path -LiteralPath $checkout){throw "Destination already exists; preserve it: $checkout"}
New-Item -ItemType Directory -Force -Path $Destination | Out-Null
$archive=Join-Path $Destination "LPAM_$commit.zip"
& curl.exe --location --fail --connect-timeout 20 --max-time 300 --output $archive "https://codeload.github.com/tlliao/LPAM_seam-cutting/zip/$commit"
if($LASTEXITCODE -ne 0){throw 'Source download failed'}
Expand-Archive -LiteralPath $archive -DestinationPath $Destination
Rename-Item -LiteralPath (Join-Path $Destination "LPAM_seam-cutting-$commit") -NewName 'LPAM_seam-cutting-main'
Write-Output "Pinned upstream source ready: $checkout"
