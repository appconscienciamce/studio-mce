# ============================================================================================
#  TU EDITOR CONSCIENTE · by SINAPSIS — instalador para Windows
#  Se corre con doble clic en "Instalar.cmd" (dentro de la carpeta que bajaste del panel).
#  Instala todo en C:\TuEditor: el editor, Python, el motor de IA, ffmpeg, el limpiador de audio y los modelos de voz.
#  Tarda entre 10 y 30 minutos según tu internet (baja unos 4 GB). Se hace UNA sola vez.
# ============================================================================================
param([string]$Raiz = "C:\TuEditor", [string]$Codigo = "", [string]$ApiMart = "", [switch]$SinModelos, [switch]$SinAcceso, [switch]$SinPreguntas)
$ErrorActionPreference = "Continue"   # los programas escriben su avance por stderr: se controla con $LASTEXITCODE
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$Aqui = Split-Path -Parent $MyInvocation.MyCommand.Path
$t0 = Get-Date

function Paso($txt) { Write-Host ""; Write-Host "==> $txt" -ForegroundColor Cyan }
function Falla($txt) { Write-Host ""; Write-Host "XX  $txt" -ForegroundColor Red; Write-Host "Mandanos una captura de esta ventana por WhatsApp."; exit 1 }
function Bajar($url, $destino) {
  for ($i = 1; $i -le 3; $i++) {
    try { Invoke-WebRequest -Uri $url -OutFile $destino -UseBasicParsing; return } catch { Start-Sleep -Seconds 3 }
  }
  Falla "No pude bajar $url. Revisá tu internet y volvé a abrir Instalar.cmd."
}

Write-Host "============================================================"
Write-Host "  Tu Editor Consciente · instalación"
Write-Host "  Carpeta: $Raiz"
Write-Host "============================================================"

# 0. Requisitos
$ram = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 1)
$libre = [math]::Round((Get-PSDrive ($Raiz.Substring(0,1))).Free / 1GB, 1)
Write-Host "Memoria: $ram GB · Disco libre: $libre GB"
if ($libre -lt 10) { Falla "Necesitás al menos 10 GB libres en el disco (tenés $libre GB)." }
if ($ram -lt 7) { Write-Host "Aviso: con menos de 8 GB de memoria el editor puede andar lento. Cerrá otros programas al editar." -ForegroundColor Yellow }
if (-not [Environment]::Is64BitOperatingSystem) { Falla "El editor necesita Windows de 64 bits." }

# 1. Copiar el editor
Paso "1/7 Copiando el editor a $Raiz"
New-Item -ItemType Directory -Force -Path $Raiz, "$Raiz\bin", "$Raiz\datos", "$Raiz\modelos" | Out-Null
if ((Resolve-Path $Aqui).Path -ne (Resolve-Path $Raiz).Path) {
  Copy-Item -Path "$Aqui\*" -Destination $Raiz -Recurse -Force -Exclude "Instalar.cmd" -ErrorAction Stop
}

# 2. Python (con uv: no toca ningún Python que ya tengas)
Paso "2/7 Instalando Python (privado del editor)"
$env:UV_INSTALL_DIR = "$Raiz\bin"
$env:UV_PYTHON_INSTALL_DIR = "$Raiz\python"
$env:UV_CACHE_DIR = "$Raiz\cache-uv"
$env:INSTALLER_NO_MODIFY_PATH = "1"
if (-not (Test-Path "$Raiz\bin\uv.exe")) {
  Bajar "https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip" "$env:TEMP\uv.zip"
  Expand-Archive "$env:TEMP\uv.zip" -DestinationPath "$Raiz\bin" -Force; Remove-Item "$env:TEMP\uv.zip"
}
$uv = "$Raiz\bin\uv.exe"
& $uv python install 3.12 --quiet; if ($LASTEXITCODE) { Falla "No se pudo instalar Python." }
if (-not (Test-Path "$Raiz\venv\Scripts\python.exe")) { & $uv venv "$Raiz\venv" --python 3.12 --quiet; if ($LASTEXITCODE) { Falla "No se pudo crear el entorno." } }
$py = "$Raiz\venv\Scripts\python.exe"

# 3. Motor de IA
Paso "3/7 Instalando el motor de IA (la parte más larga)"
& $uv pip install --quiet --python $py torch==2.8.0 torchaudio==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cpu
if ($LASTEXITCODE) { Falla "No se pudo instalar el motor (torch)." }
& $uv pip install --quiet --python $py whisperx==3.8.6 faster-whisper==1.2.1 mediapipe==1.2.3 opencv-python-headless numpy pillow pillow-heif hf_xet starlette uvicorn python-multipart cryptography
if ($LASTEXITCODE) { Falla "No se pudo instalar el motor (librerías)." }

# 4. ffmpeg
Paso "4/7 Instalando ffmpeg (el programa que arma los videos)"
if (-not (Test-Path "$Raiz\bin\ffmpeg.exe")) {
  Bajar "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip" "$env:TEMP\ffmpeg.zip"
  Expand-Archive "$env:TEMP\ffmpeg.zip" -DestinationPath "$env:TEMP\ffmpeg-x" -Force
  Get-ChildItem "$env:TEMP\ffmpeg-x" -Recurse -Include ffmpeg.exe, ffprobe.exe | Copy-Item -Destination "$Raiz\bin" -Force
  Remove-Item "$env:TEMP\ffmpeg.zip", "$env:TEMP\ffmpeg-x" -Recurse -Force
}

# 5. Limpiador de audio con IA
Paso "5/7 Instalando el limpiador de audio con IA"
New-Item -ItemType Directory -Force -Path "$Raiz\opt\creativos\audio" | Out-Null
if (-not (Test-Path "$Raiz\opt\creativos\audio\deep-filter.exe")) {
  Bajar "https://github.com/Rikorose/DeepFilterNet/releases/download/v0.5.6/deep-filter-0.5.6-x86_64-pc-windows-msvc.exe" "$Raiz\opt\creativos\audio\deep-filter.exe"
}

# 6. Ajustes, llave y modelos de voz
Paso "6/7 Configurando"
& $py "$Raiz\ajustar_rutas.py" $Raiz
$llaves = "$Raiz\opt\estudio-ia\datos\llaves.json"
if (-not (Test-Path $llaves)) {
  $llave = "est_" + (& $py -c "import secrets;print(secrets.token_urlsafe(24))")
  New-Item -ItemType Directory -Force -Path (Split-Path $llaves) | Out-Null
  [IO.File]::WriteAllText($llaves, "{`"$llave`":{`"alumno`":`"$env:USERNAME`",`"plan`":`"completo`",`"activa`":true,`"vence`":`"nunca`"}}")
}
# Licencia: se activa UNA vez en esta compu (si falla, se puede activar después en Ajustes del editor)
$lic = "$Raiz\opt\editor-consciente\licencia_compu.py"
if (-not (Test-Path "$Raiz\datos\licencia.token")) {
  if ($Codigo) { & $py $lic $Raiz $Codigo }
  elseif (-not $SinPreguntas) {
    Write-Host ""
    for ($i = 1; $i -le 3; $i++) {
      $c = Read-Host "Pegá tu código de licencia (SNP-...) y apretá Enter (o solo Enter para activarlo después)"
      if (-not $c) { break }
      & $py $lic $Raiz $c.Trim()
      if (-not $LASTEXITCODE) { break }
    }
  }
  if (-not (Test-Path "$Raiz\datos\licencia.token")) {
    Write-Host "Aviso: el editor quedó sin activar. Activalo cuando quieras en Ajustes (adentro del editor)." -ForegroundColor Yellow
  }
}
if ($ApiMart) { [IO.File]::WriteAllText("$Raiz\datos\apimart.txt", $ApiMart.Trim()) }
elseif (-not $SinPreguntas -and -not (Test-Path "$Raiz\datos\apimart.txt")) {
  Write-Host ""
  Write-Host "Los estilos con IA (imágenes, ilustración, tarjetas) usan TU cuenta de ApiMart."
  $k = Read-Host "Pegá tu llave de ApiMart y apretá Enter (o solo Enter para cargarla después)"
  if ($k) { [IO.File]::WriteAllText("$Raiz\datos\apimart.txt", $k.Trim()) }
}
if (-not $SinModelos) {
  Write-Host "    Bajando los modelos de voz (una sola vez, ~3 GB)..."
  $env:HF_HOME = "$Raiz\modelos"
  $env:TORCH_HOME = "$Raiz\modelos\torch"
  $env:HF_HUB_DISABLE_SYMLINKS_WARNING = "1"
  & $py -c "from faster_whisper import WhisperModel as W; W('medium',device='cpu',compute_type='int8'); W('small',device='cpu',compute_type='int8'); import whisperx; whisperx.load_align_model(language_code='es',device='cpu'); print('    modelos listos')"
  if ($LASTEXITCODE) { Falla "No se pudieron bajar los modelos de voz." }
}

# 7. Ícono en el escritorio
Paso "7/7 Creando el ícono en tu escritorio"
if (-not $SinAcceso) {
  $ws = New-Object -ComObject WScript.Shell
  $lnk = $ws.CreateShortcut([IO.Path]::Combine([Environment]::GetFolderPath("Desktop"), "Tu Editor Consciente.lnk"))
  $lnk.TargetPath = "$Raiz\venv\Scripts\pythonw.exe"
  $lnk.Arguments = "`"$Raiz\arrancar_local.py`""
  $lnk.WorkingDirectory = $Raiz
  $ico = "$Raiz\opt\editor-consciente\web\icono.ico"; if (Test-Path $ico) { $lnk.IconLocation = $ico }
  $lnk.Save()
}

$min = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)
Write-Host ""
Write-Host "============================================================" -ForegroundColor Green
Write-Host "  LISTO · Tu Editor Consciente quedó instalado ($min min)" -ForegroundColor Green
Write-Host "  Abrilo con el ícono 'Tu Editor Consciente' de tu escritorio."
Write-Host "  Se abre en tu navegador y funciona en tu compu."
Write-Host "============================================================" -ForegroundColor Green
