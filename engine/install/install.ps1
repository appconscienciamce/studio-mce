# studio-engine local mode installer for Windows (no Docker). One command (PowerShell):
#   powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/appconscienciamce/studio-mce/<tag>/engine/install/install.ps1 | iex"
# Options (environment): STUDIO_ENGINE_SOURCE (local engine\ folder), STUDIO_ENGINE_REF (tag),
# STUDIO_ENGINE_ML=0 (no transcription or gaze), STUDIO_ENGINE_DATA_DIR (install folder).
# Same steps as install.sh: pinned uv (sha256), private Python 3.12, hashed locks, launcher, then `setup`
# (pinned ffmpeg build, checked, and the selftest). Models download on first use.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$Repo = 'appconscienciamce/studio-mce'
$DefaultRef = 'studio-engine-v0.4.1'
# sha256 of GitHub's source archive of $DefaultRef, written in the commit after the tag (an archive cannot hold it).
$DefaultSha256 = 'af08b36a939ce4e41aa2f8d181d9ad0ccba0bebab1179a5c2222f8085fafa2e6'
$Ref = if ($env:STUDIO_ENGINE_REF) { $env:STUDIO_ENGINE_REF } else { $DefaultRef }
$UvVersion = '0.9.18'
$Ml = if ($env:STUDIO_ENGINE_ML -eq '0') { '0' } else { '1' }
$Data = if ($env:STUDIO_ENGINE_DATA_DIR) { $env:STUDIO_ENGINE_DATA_DIR } else { Join-Path $env:LOCALAPPDATA 'studio-engine' }

function Say([string]$m) { [Console]::Error.WriteLine("studio-engine: $m") }

$arch = $env:PROCESSOR_ARCHITECTURE
if ($arch -eq 'ARM64') {
  $UvAsset = 'uv-aarch64-pc-windows-msvc.zip'
  $UvSha = 'fadb43ba13091f44e1786fc3967e65c7786d86192aa205d718307c649927cfc2'
} elseif ($arch -eq 'AMD64') {
  $UvAsset = 'uv-x86_64-pc-windows-msvc.zip'
  $UvSha = '28cbe5d30907a774bfe27a517a39b494ec6f7d3816bda8bbf6f9645490449182'
} else { throw "unsupported machine: $arch" }

New-Item -ItemType Directory -Force -Path $Data | Out-Null
$Tmp = Join-Path ([IO.Path]::GetTempPath()) ("studio-engine-" + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $Tmp | Out-Null

function Get-File([string]$Url, [string]$Out) {
  [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
  Invoke-WebRequest -Uri $Url -OutFile $Out -UseBasicParsing
}

try {
  # 1. uv, pinned and checked.
  $BinDir = Join-Path $Data 'bin'
  $Uv = Join-Path $BinDir 'uv.exe'
  $have = if (Test-Path $Uv) { (& $Uv --version).Split(' ')[1] } else { '' }
  if ($have -ne $UvVersion) {
    Say "getting uv $UvVersion"
    $zip = Join-Path $Tmp 'uv.zip'
    Get-File "https://github.com/astral-sh/uv/releases/download/$UvVersion/$UvAsset" $zip
    if ((Get-FileHash -Algorithm SHA256 $zip).Hash.ToLower() -ne $UvSha) { throw 'uv download does not match its checksum' }
    Expand-Archive -Path $zip -DestinationPath (Join-Path $Tmp 'uv') -Force
    New-Item -ItemType Directory -Force -Path $BinDir | Out-Null
    Copy-Item (Join-Path $Tmp 'uv\uv.exe') $Uv -Force
  }

  # 2. The engine source.
  if ($env:STUDIO_ENGINE_SOURCE) {
    $Src = $env:STUDIO_ENGINE_SOURCE
  } else {
    # Only a pinned download: the sha256 of that tag's source archive must be given (the one-command Studio
    # installer passes a local folder instead, from its own checked release archive).
    $Want = if ($env:STUDIO_ENGINE_SHA256) { $env:STUDIO_ENGINE_SHA256.ToLower() } elseif ($Ref -eq $DefaultRef) { $DefaultSha256 } else { '' }
    if ($Want -notmatch '^[0-9a-f]{64}$') { throw "set STUDIO_ENGINE_SOURCE, or STUDIO_ENGINE_SHA256 for $Ref" }
    Say "getting studio-engine $Ref"
    $tgz = Join-Path $Tmp 'src.tar.gz'
    Get-File "https://github.com/$Repo/archive/refs/tags/$Ref.tar.gz" $tgz
    if ((Get-FileHash -Algorithm SHA256 $tgz).Hash.ToLower() -ne $Want) { throw 'the engine source does not match its checksum' }
    $SrcRoot = Join-Path $Tmp 'src'
    New-Item -ItemType Directory -Force -Path $SrcRoot | Out-Null
    & tar.exe -xzf $tgz -C $SrcRoot --strip-components 1
    if ($LASTEXITCODE -ne 0) { throw 'could not unpack the engine source' }
    $Src = Join-Path $SrcRoot 'engine'
  }
  if (-not (Test-Path (Join-Path $Src 'requirements.lock'))) { throw 'engine source not found' }

  # 3. Private Python 3.12 and the locked dependencies (hashes required).
  $env:UV_PYTHON_INSTALL_DIR = Join-Path $Data 'python'
  $Venv = Join-Path $Data 'venv'
  $Py = Join-Path $Venv 'Scripts\python.exe'
  Say 'installing Python 3.12 and dependencies'
  & $Uv python install 3.12 | Out-Null
  if (Test-Path $Venv) { Remove-Item -Recurse -Force $Venv }
  & $Uv venv --quiet --python 3.12 $Venv
  if ($LASTEXITCODE -ne 0) { throw 'could not create the Python environment' }
  $reqs = @('-r', (Join-Path $Src 'requirements.lock'))
  if ($Ml -eq '1') { $reqs += @('-r', (Join-Path $Src 'requirements-ml.lock')) }
  & $Uv pip install --quiet --python $Py --require-hashes --no-deps --only-binary ':all:' @reqs
  if ($LASTEXITCODE -ne 0) { throw 'could not install the dependencies' }
  $App = Join-Path $Data 'app'
  if (Test-Path $App) { Remove-Item -Recurse -Force $App }
  New-Item -ItemType Directory -Force -Path $App | Out-Null
  Copy-Item -Recurse (Join-Path $Src 'studio_engine') (Join-Path $App 'studio_engine')
  Get-ChildItem -Path $App -Recurse -Directory -Filter '__pycache__' | Remove-Item -Recurse -Force

  # 4. Launcher in %USERPROFILE%\.local\bin (where uv puts its own tools).
  $UserBin = Join-Path $env:USERPROFILE '.local\bin'
  New-Item -ItemType Directory -Force -Path $UserBin | Out-Null
  $Launcher = Join-Path $UserBin 'studio-engine.cmd'
  $cmd = @"
@echo off
set "STUDIO_ENGINE_MODE=local"
set "STUDIO_ENGINE_DATA_DIR=$Data"
if not defined STUDIO_ENGINE_LOCAL_TRANSCRIPTION set "STUDIO_ENGINE_LOCAL_TRANSCRIPTION=$Ml"
if not defined STUDIO_ENGINE_GAZE_DETECTION set "STUDIO_ENGINE_GAZE_DETECTION=$Ml"
set "MPLCONFIGDIR=$Data\tmp\matplotlib"
set "PYTHONPATH=$App"
"$Py" -P -m studio_engine %*
"@
  Set-Content -Path $Launcher -Value $cmd -Encoding ascii
  $Version = (& $Launcher --version)
  $info = [ordered]@{ launcher = $Launcher; data = $Data; version = $Version; ml = ($Ml -eq '1') }
  ($info | ConvertTo-Json -Compress) | Set-Content -Path (Join-Path $Data 'engine.json') -Encoding utf8

  # 5. ffmpeg (pinned, checked) and the selftest.
  Say 'preparing ffmpeg and running the selftest'
  & $Launcher setup
  if ($LASTEXITCODE -ne 0) { throw 'setup failed' }
  Say "ready: $Launcher ($Version)"
  $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
  if (-not ($userPath -split ';' | Where-Object { $_ -eq $UserBin })) {
    Say "add $UserBin to your PATH to call studio-engine by name"
  }
} finally {
  Remove-Item -Recurse -Force $Tmp -ErrorAction SilentlyContinue
}
