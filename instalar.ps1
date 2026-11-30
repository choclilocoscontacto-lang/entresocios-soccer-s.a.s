# Instala el sistema de video en este computador.
# Uso: descomprime paquete-sistema-video.zip en Documentos y ejecuta:
#   powershell -ExecutionPolicy Bypass -File instalar.ps1
$ErrorActionPreference = "Continue"
$src  = Split-Path -Parent $MyInvocation.MyCommand.Path
$dest = Join-Path ([Environment]::GetFolderPath("MyDocuments")) "sistema-video"
$home_claude = Join-Path $env:USERPROFILE ".claude"

# 1. Programas
winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
$env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")
python -m pip install --upgrade pip
python -m pip install yt-dlp faster-whisper rembg onnxruntime pillow google-api-python-client google-auth-oauthlib google-auth-httplib2

# 2. Proyecto
if ($src -ne $dest) {
  New-Item -ItemType Directory -Force $dest | Out-Null
  Copy-Item "$src\sistema\*" $dest -Recurse -Force
}

# 3. Skills de Claude
New-Item -ItemType Directory -Force "$home_claude\skills" | Out-Null
Copy-Item "$src\skills\*" "$home_claude\skills" -Recurse -Force

# 4. Memoria (la carpeta depende de la ruta del proyecto)
$slug = ($dest -replace '[:\\/ ]','-')
$mem = Join-Path $home_claude "projects\$slug\memory"
New-Item -ItemType Directory -Force $mem | Out-Null
Copy-Item "$src\memoria\*" $mem -Recurse -Force

Write-Host "`nListo. Abre Claude (pestaña Code) en: $dest"
