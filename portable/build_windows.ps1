$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $root
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Python nao encontrado. Instale Python e execute novamente no Windows."
}
python -m pip install --upgrade pyinstaller numpy sounddevice
if ($LASTEXITCODE -ne 0) { throw "Falha ao instalar dependencias." }
python -m PyInstaller --noconfirm --clean --onedir --name IA_Agente --collect-all sounddevice --collect-all numpy main.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller falhou." }
$target = Join-Path $root "dist\IA_Agente"
Copy-Item (Join-Path $root "portable\Iniciar_IA_Agente.cmd") (Join-Path $target "Iniciar_IA_Agente.cmd") -Force
foreach ($folder in @("runtime", "models", "stt", "voice")) {
    $source = Join-Path $root $folder
    if (Test-Path $source) {
        Copy-Item $source (Join-Path $target $folder) -Recurse -Force
    } else {
        Write-Warning "Pasta ausente: $folder. Copie os arquivos antes de executar no computador de destino."
    }
}
Write-Host "Pacote gerado em: $target"
Write-Host "Execute Iniciar_IA_Agente.cmd para iniciar o servidor e o agente."
Write-Host "O executavel ainda exige validacao num computador Windows com os modelos."
