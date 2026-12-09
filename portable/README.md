# IA Agente portátil para Windows (SSD externo)

Compilação **a partir de Windows**:

1. Instale Python 3.10+ e conecte o SSD.
2. No PowerShell, dentro da pasta do repositório, execute `powershell -ExecutionPolicy Bypass -File .\portable\build_windows.ps1`.
3. O PyInstaller gera `dist\IA_Agente\IA_Agente.exe` e o script copia os recursos locais disponíveis para a mesma pasta.
4. Certifique-se de que o pacote contenha:
   - `runtime\llama-server.exe` (e respectivas DLLs), `models\<seu-modelo>.gguf`;
   - `stt\whisper\...\whisper-cli.exe`, `stt\models\ggml-base.bin` (ou Tiny);
   - `voice\piper\piper.exe`, `voice\piper\pt_BR-faber-medium.onnx` e seu `.onnx.json`;
   - `IA_Agente.exe` e `Iniciar_IA_Agente.cmd`.
5. Copie a pasta inteira `dist\IA_Agente` para o SSD. Para iniciar, clique duas vezes em `Iniciar_IA_Agente.cmd`.

O inicializador detecta um servidor existente em `127.0.0.1:8080` ou abre o `llama-server.exe`. Aguarda até que ele responda e então inicia o agente com microfone, voz e ponte de estados para Unity na porta 8765.

**Importante:** a interface Unity será um programa separado até que seu projeto seja compilado. Ainda não foi incluído o executável da interface nem o modelo 3D. O pacote atual abre o **terminal** e fornece a ponte para o futuro mascote.

O build `--onedir` é intencional: os modelos e executáveis continuam externos, evitando empacotar vários gigabytes dentro de um único EXE. Não é necessário instalar Unity no computador da escola, mas drivers de áudio, DLLs de runtime e compatibilidade de CPU ainda precisam ser verificados. O Windows da escola pode restringir programas não assinados ou executados de mídia externa. Os dados de voz e inferência ficam locais, desde que não se configure acesso remoto.

**Nota:** não foi executada uma compilação nem um teste real no Windows nesta atualização. Para usar em máquina de escola, valide primeiro num Windows compatível.
