# Studio MCE, one command on Windows 10 or newer (PowerShell, no administrator):
#   powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/appconscienciamce/studio-mce/<commit>/entrega/editor-mce-actual/install/install.ps1 | iex"
# Same steps as install.sh: ONE pinned archive checked against the sha256 written here, then studio-engine (its own
# Python, pinned ffmpeg, models before the first video), the editor (hashed lockfile), Node 22 and the animated
# styles with their pinned browser, and the editor running on 127.0.0.1:8800.
# Run from inside an unpacked archive (-File <folder>\install\install.ps1), that folder is used on its own: an
# archive cannot carry its own sha256, and it was already verified when unpacked.
# Options (environment): STUDIO_HOME, STUDIO_SOURCE (local editor-mce-actual\ folder), STUDIO_ENGINE_SOURCE,
# STUDIO_ANIMATED=0 (no animated styles), STUDIO_NO_START=1 (install only).
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$ReleaseRepo = 'appconscienciamce/studio-mce'
$ReleaseTag = 'engine-v1.1.0'
$ReleaseAsset = 'studio-engine-v1.1.0.tar.gz'
$ReleaseSha256 = 'c72ef700409c99b945b297f2db6b33ce06aa7e419c079d1f325c831622512f00'
$UvVersion = '0.9.18'
$NodeVersion = '22.24.0'

function Say([string]$m) { [Console]::Error.WriteLine("studio-mce: $m") }
function Get-File([string]$Url, [string]$Out) {
  [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
  Invoke-WebRequest -Uri $Url -OutFile $Out -UseBasicParsing
}
function Get-Sha([string]$Path) { (Get-FileHash -Algorithm SHA256 $Path).Hash.ToLower() }
function Assert-Ok([string]$What) { if ($LASTEXITCODE -ne 0) { throw $What } }

$arch = $env:PROCESSOR_ARCHITECTURE
if ($arch -eq 'ARM64') {
  # The editor's image library publishes no Windows-on-ARM build yet (DECISIONS S-054).
  throw 'Windows on ARM is not supported yet: use a Windows x64, macOS or Linux computer'
  $UvAsset = 'uv-aarch64-pc-windows-msvc.zip'; $UvSha = 'fadb43ba13091f44e1786fc3967e65c7786d86192aa205d718307c649927cfc2'
  $NodeAsset = "node-v$NodeVersion-win-arm64.zip"; $NodeSha = '05f458a6f16a9f035b1ee8e007416892b081fc3e3ce89f8f60feba99a8efae61'
} elseif ($arch -eq 'AMD64') {
  $UvAsset = 'uv-x86_64-pc-windows-msvc.zip'; $UvSha = '28cbe5d30907a774bfe27a517a39b494ec6f7d3816bda8bbf6f9645490449182'
  $NodeAsset = "node-v$NodeVersion-win-x64.zip"; $NodeSha = '4263b6f719b291ceec663d4416100e745429f3981e76eb97d362409e635e3366'
} else { throw "unsupported machine: $arch" }

$HomeDir = if ($env:STUDIO_HOME) { $env:STUDIO_HOME } else { Join-Path $env:LOCALAPPDATA 'StudioMCE' }
$Tools = Join-Path $HomeDir 'herramientas'
New-Item -ItemType Directory -Force -Path $Tools | Out-Null
$Tmp = Join-Path ([IO.Path]::GetTempPath()) ("studio-mce-" + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $Tmp | Out-Null

try {
  # 0. The code: a local folder, the unpacked archive this script sits in, or the pinned release archive.
  $HereSrc = ''
  if ($PSScriptRoot -and (Split-Path -Leaf $PSScriptRoot) -eq 'install') {
    $cand = Split-Path -Parent $PSScriptRoot
    if ((Test-Path (Join-Path $cand 'servidor.py')) -and (Test-Path (Join-Path $cand 'studio-engine'))) { $HereSrc = $cand }
  }
  if ($env:STUDIO_SOURCE) {
    $Src = (Resolve-Path $env:STUDIO_SOURCE).Path
  } elseif ($HereSrc) {
    $Src = $HereSrc
    Say "installing from the unpacked archive in $Src"
  } else {
    if ($ReleaseSha256 -notmatch '^[0-9a-f]{64}$') { throw 'this installer is not pinned to a release yet' }
    Say "getting Studio MCE ($ReleaseTag)"
    $tgz = Join-Path $Tmp 'studio.tar.gz'
    Get-File "https://github.com/$ReleaseRepo/releases/download/$ReleaseTag/$ReleaseAsset" $tgz
    if ((Get-Sha $tgz) -ne $ReleaseSha256) { throw 'the download does not match its checksum' }
    $SrcRoot = Join-Path $Tmp 'src'
    New-Item -ItemType Directory -Force -Path $SrcRoot | Out-Null
    & tar.exe -xzf $tgz -C $SrcRoot; Assert-Ok 'could not unpack Studio MCE'
    $Src = Join-Path $SrcRoot 'editor-mce-actual'
  }
  if (-not (Test-Path (Join-Path $Src 'servidor.py'))) { throw 'editor source not found' }
  $EngineSrc = if ($env:STUDIO_ENGINE_SOURCE) { $env:STUDIO_ENGINE_SOURCE } else { Join-Path $Src 'studio-engine' }
  if (-not (Test-Path (Join-Path $EngineSrc 'install\install.ps1'))) { throw 'engine source not found' }

  # 1. uv, pinned and checked (it brings the private Python 3.12).
  $Uv = Join-Path $Tools 'uv.exe'
  $have = if (Test-Path $Uv) { (& $Uv --version).Split(' ')[1] } else { '' }
  if ($have -ne $UvVersion) {
    Say "getting uv $UvVersion"
    $zip = Join-Path $Tmp 'uv.zip'
    Get-File "https://github.com/astral-sh/uv/releases/download/$UvVersion/$UvAsset" $zip
    if ((Get-Sha $zip) -ne $UvSha) { throw 'uv download does not match its checksum' }
    Expand-Archive -Path $zip -DestinationPath (Join-Path $Tmp 'uv') -Force
    Copy-Item (Join-Path $Tmp 'uv\uv.exe') $Uv -Force
  }

  # 2. studio-engine inside STUDIO_HOME\motor, then its models before the first video (with progress).
  Say 'installing studio-engine'
  $env:STUDIO_ENGINE_SOURCE = $EngineSrc
  $env:STUDIO_ENGINE_DATA_DIR = Join-Path $HomeDir 'motor'
  & powershell -NoProfile -ExecutionPolicy ByPass -File (Join-Path $EngineSrc 'install\install.ps1'); Assert-Ok 'studio-engine did not install'
  $info = Get-Content -Raw (Join-Path $HomeDir 'motor\engine.json') | ConvertFrom-Json
  $Engine = $info.launcher
  Say 'downloading and checking the engine models (about 1.6 GB, once)'
  & $Engine setup --models; Assert-Ok 'the engine models did not install'
  & $Engine doctor | Out-Null; Assert-Ok 'studio-engine is not ready (run: studio-engine doctor)'
  Remove-Item Env:STUDIO_ENGINE_SOURCE, Env:STUDIO_ENGINE_DATA_DIR -ErrorAction SilentlyContinue

  # 3. Python 3.12 for the editor (same pinned uv) and the editor itself.
  # The editor reuses the private Python 3.12 the engine installer already placed (nothing downloaded twice).
  $env:UV_PYTHON_INSTALL_DIR = Join-Path $HomeDir 'motor\python'
  $Py = (& $Uv python find --no-project --python-preference only-managed 3.12).Trim(); Assert-Ok 'Python 3.12 not found'
  $env:STUDIO_HOME = $HomeDir
  Say 'installing the editor'
  & $Py (Join-Path $Src 'opt\estudio-ia\paquete\instalar.py') --source $Src; Assert-Ok 'the editor did not install'
  $VenvPy = Join-Path $HomeDir 'venv\Scripts\python.exe'

  # 4. Node 22 (pinned, checked) and the animated styles with their pinned browser.
  if ($env:STUDIO_ANIMATED -ne '0') {
    $NodeDir = Join-Path $Tools 'node'
    $nodeExe = Join-Path $NodeDir 'node.exe'
    $haveNode = if (Test-Path $nodeExe) { (& $nodeExe --version) } else { '' }
    if ($haveNode -ne "v$NodeVersion") {
      Say "getting Node $NodeVersion"
      $nzip = Join-Path $Tmp 'node.zip'
      Get-File "https://nodejs.org/dist/v$NodeVersion/$NodeAsset" $nzip
      if ((Get-Sha $nzip) -ne $NodeSha) { throw 'Node download does not match its checksum' }
      Expand-Archive -Path $nzip -DestinationPath (Join-Path $Tmp 'node') -Force
      if (Test-Path $NodeDir) { Remove-Item -Recurse -Force $NodeDir }
      Move-Item (Join-Path $Tmp ("node\" + [IO.Path]::GetFileNameWithoutExtension($NodeAsset))) $NodeDir
    }
    $env:PATH = "$NodeDir;$env:PATH"
    & $VenvPy (Join-Path $HomeDir 'estudio-ia\paquete\animados.py') instalar; Assert-Ok 'the animated styles did not install'
  }

  # 5. A launcher and the editor running on 127.0.0.1.
  $UserBin = Join-Path $env:USERPROFILE '.local\bin'
  New-Item -ItemType Directory -Force -Path $UserBin | Out-Null
  $launcher = "@echo off`r`nset `"STUDIO_HOME=$HomeDir`"`r`n`"$VenvPy`" `"$HomeDir\editor\servidor.py`" %*`r`n"
  Set-Content -Path (Join-Path $UserBin 'studio-mce.cmd') -Value $launcher -Encoding ascii -NoNewline
  & $VenvPy (Join-Path $HomeDir 'estudio-ia\paquete\chequeo.py'); Assert-Ok 'the check found something missing (see above)'
  if ($env:STUDIO_NO_START -ne '1') {
    $setup = Join-Path $Src 'install\studio_setup.py'
    if (-not (Test-Path $setup)) { $setup = Join-Path $Src '..\..\plugin\studio-mce\scripts\studio_setup.py' }
    & $VenvPy $setup start; Assert-Ok "the editor did not start (see $HomeDir\servidor.log)"
  }
  Say "ready. Studio MCE lives in $HomeDir"
} finally {
  Remove-Item -Recurse -Force $Tmp -ErrorAction SilentlyContinue
}
