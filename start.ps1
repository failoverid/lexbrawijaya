# Jalankan app dalam satu proses di http://127.0.0.1:8000 (UI + API).
#   .\start.ps1                 build UI lalu jalankan
#   .\start.ps1 -AddUser nama   buat akun (kata sandi diketik saat diminta)
param([string]$AddUser)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if ($AddUser) { Set-Location backend; python -m app.manage add-user $AddUser; exit $LASTEXITCODE }
if (-not (Get-Command agy -ErrorAction SilentlyContinue)) { $env:PATH = "$env:LOCALAPPDATA\agy\bin;$env:PATH" }
if (-not (Get-Command agy -ErrorAction SilentlyContinue)) { throw "agy (antigravity-cli) tidak ditemukan di PATH." }
if (-not (Test-Path node_modules)) { npm install }
npm run build
if ($LASTEXITCODE -ne 0) { throw "Build UI gagal." }
Set-Location backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
