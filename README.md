# IA Agente — assistente escolar offline

Protótipo de assistente educacional em **português brasileiro**, destinado a máquinas Windows com cerca de 16 GB de RAM e vídeo integrado. Esta versão já prepara a **conversa por texto**, sem exigir Ollama, conexão com a nuvem ou bibliotecas extras no Python.

## O que já existe
- Cliente Python para o servidor HTTP local do **llama.cpp**.
- Chat interativo em português, com histórico limitado e comando para limpar.
- Verificação de conexão e teste de tempo de resposta.
- Testes unitários da lógica de conversação.

**Ainda não há IA embutida no repositório.** Para gerar respostas é preciso baixar, em um local com internet, os executáveis do llama.cpp e um modelo GGUF compatível com a licença de uso.

## Preparar em um computador com internet
1. Instale Python 3.10 ou mais recente e obtenha os executáveis Windows do llama.cpp em https://github.com/ggml-org/llama.cpp/releases. Escolha uma compilação CPU compatível com o computador de destino (algumas exigem AVX2; verifique se o processador suporta).
2. Baixe um modelo de instruções GGUF pequeno, quantizado em Q4, por exemplo uma variante **1B–3B**. Confirme a licença e se o modelo funciona bem em português.
3. Copie para um pendrive este repositório, os executáveis e o arquivo `.gguf`. Evite copiar só o atalho: os arquivos reais precisam acompanhar.
4. Na escola, coloque o modelo em `models\modelo.gguf` e os executáveis em `runtime\` (essas pastas não são versionadas).
5. Abra um terminal na pasta do projeto. Inicie o servidor com algo como:
   `runtime\llama-server.exe -m models\modelo.gguf --host 127.0.0.1 --port 8080 -c 2048 -t 4`
6. Em outro terminal, rode `python main.py --check` e depois `python main.py`.

Caso o nome ou localização do executável seja diferente, ajuste o comando. Se o servidor não abrir, confirme compatibilidade da compilação e eventuais DLLs redistribuíveis.

## Comandos do projeto
- `python main.py` — conversa com a IA
- `python main.py --check` — verifica API local
- `python main.py --benchmark` — mede o tempo de uma resposta
- `python -m unittest discover -s tests -v` — testes automáticos
- Na conversa: `/limpar` e `/sair`

## Configuração opcional
- `IA_SERVER_URL`: padrão `http://127.0.0.1:8080`
- `IA_MODEL`: padrão `local-model`, nome de modelo usado no pedido à API
- `IA_TIMEOUT`: padrão `180` segundos
- `IA_HISTORY_TURNS`: padrão `4` turnos anteriores

**Segurança e privacidade:** mantenha o servidor apenas em `127.0.0.1`. Evite inserir dados pessoais de estudantes. Não exponha a API à rede escolar sem controles de acesso.

## Próximas etapas
1. Testar velocidade e precisão em CPU real.
2. Integrar reconhecimento de voz offline com whisper.cpp.
3. Integrar sintetizador de voz pt-BR com Piper.
4. Exportar personagem animado do Blender para Unity e sincronizar a boca com áudio.
5. Adicionar base de conhecimento local com fontes verificáveis.
6. Empacotar uma versão para Windows e documentar a instalação sem internet.
