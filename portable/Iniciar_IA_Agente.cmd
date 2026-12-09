@echo off
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"
set "IA_ASSET_ROOT=%CD%"
set "IA_SERVER_URL=http://127.0.0.1:8080"
if not exist "IA_Agente.exe" (
  echo ERRO: IA_Agente.exe nao encontrado. Execute o script de compilacao no Windows.
  pause
  exit /b 1
)
if not exist "runtime\llama-server.exe" (
  echo ERRO: runtime\llama-server.exe nao encontrado.
  pause
  exit /b 1
)
if not exist "voice\piper\piper.exe" (
  echo ERRO: voice\piper\piper.exe nao encontrado.
  pause
  exit /b 1
)
if not exist "stt\models\ggml-base.bin" if not exist "stt\models\ggml-tiny.bin" (
  echo ERRO: modelo Whisper nao encontrado em stt\models.
  pause
  exit /b 1
)
if not exist "voice\piper\pt_BR-faber-medium.onnx" (
  echo ERRO: modelo Piper nao encontrado.
  pause
  exit /b 1
)
set "MODEL="
for %%F in ("models\*.gguf") do (
  if exist "%%~fF" if not defined MODEL set "MODEL=%%~fF"
)
if not defined MODEL (
  echo ERRO: nenhum arquivo .gguf encontrado em models.
  pause
  exit /b 1
)
"IA_Agente.exe" --check >nul 2>&1
if errorlevel 1 (
  echo Iniciando motor Qwen3 local...
  start "IA Agente - Motor LLM" /min "%CD%\runtime\llama-server.exe" -m "!MODEL!" --host 127.0.0.1 --port 8080 -c 2048 -t 4
)
set /a ATTEMPT=0
:health
"IA_Agente.exe" --check >nul 2>&1
if not errorlevel 1 goto ready
set /a ATTEMPT+=1
if !ATTEMPT! GEQ 30 (
  echo ERRO: servidor de IA nao respondeu. Verifique CPU, DLLs e modelo GGUF.
  pause
  exit /b 1
)
timeout /t 2 /nobreak >nul
goto health
:ready
echo Servidor pronto. Abrindo IA Agente...
"IA_Agente.exe" --mic --voice --auto --avatar
if errorlevel 1 (
  echo O IA Agente encerrou com erro.
  pause
)
endlocal
