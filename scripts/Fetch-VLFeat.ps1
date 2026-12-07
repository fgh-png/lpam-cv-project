$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$thirdParty = Join-Path $projectRoot 'third_party'
New-Item -ItemType Directory -Force -Path $thirdParty | Out-Null
$archive = Join-Path $thirdParty 'vlfeat-0.9.21-bin.tar.gz'
$url = 'https://www.vlfeat.org/download/vlfeat-0.9.21-bin.tar.gz'
$expectedBytes = 12237385
$expectedHash = '91a9dd856210473b1eef7098fa84f3a1e1ac020f2a6e97d1df9727354d47a211'
for ($attempt=1; $attempt -le 12; $attempt++) {
    if ((Test-Path -LiteralPath $archive) -and (Get-Item -LiteralPath $archive).Length -eq $expectedBytes) { break }
    & curl.exe --fail --location --continue-at - --connect-timeout 15 --max-time 120 --output $archive $url
    # Keep partial content on transient network errors; the next attempt resumes.
}
if (-not (Test-Path -LiteralPath $archive)) { throw 'VLFeat download did not create a file.' }
if ((Get-Item -LiteralPath $archive).Length -ne $expectedBytes) { throw 'VLFeat download is incomplete.' }
$actualHash = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actualHash -ne $expectedHash) { throw "Archive differs from the dependency used in this project: $actualHash" }
$destination = Join-Path $thirdParty 'vlfeat-0.9.21'
if (-not (Test-Path -LiteralPath $destination)) {
    # The optional toolbox/doc symlink cannot be created by ordinary Windows
    # users. It is documentation only; exclude it, keeping every executable.
    & tar.exe -xzf $archive -C $thirdParty --exclude=vlfeat-0.9.21/toolbox/doc
    if ($LASTEXITCODE -ne 0) { throw 'VLFeat extraction failed.' }
}
if (-not (Test-Path -LiteralPath (Join-Path $destination 'toolbox/vl_setup.m'))) { throw 'VLFeat setup is missing.' }
if (-not (Test-Path -LiteralPath (Join-Path $destination 'toolbox/mex/mexw64/vl_sift.mexw64'))) { throw 'Windows VLFeat SIFT binary is missing.' }
Write-Output "VLFeat 0.9.21 verified and available: $destination"
