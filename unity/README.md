# Integração do mascote 3D com Unity

Esta integração é **opcional** e não modifica os modelos Whisper, Qwen3 ou Piper.

## Iniciar

No computador que executa o agente e a Unity:

```powershell
python main.py --mic --voice --auto --avatar
```

A ponte local disponibiliza `http://127.0.0.1:8765/state`. Exemplo de resposta:

```json
{"state":"thinking","text":"","updated_at":0}
```

Estados: `idle` (parado), `listening` (escutando), `thinking` (gerando resposta), `talking` (gerando/reproduzindo voz), `error` (falha).

## Unity

1. Copie `unity/IAAvatarBridge.cs` para `Assets/Scripts/`.
2. Adicione o componente a um GameObject e associe o **Animator** do mascote.
3. No Animator, crie um parâmetro **int** chamado `AvatarState`. Configure transições para estados de animação de acordo com: 0 Idle, 1 Listening, 2 Thinking, 3 Talking, 4 Error. Desative **Has Exit Time** nas transições controladas por esse parâmetro.
4. Importe o FBX do Blender, associe as animações aos estados e teste com o agente executando.
5. Configure o contorno preto na Unity com um shader Toon Outline apropriado ao render pipeline escolhido. Materiais de contorno do Blender não são garantidos na exportação FBX.

A ligação atual sincroniza **estados gerais**, não fonemas. O movimento labial exato exigirá uma integração posterior com o áudio do Piper. Unity e Python precisam executar no mesmo computador, pois o servidor escuta apenas em `127.0.0.1`. A ponte é somente leitura, não aceita comandos remotos e não expõe o histórico de conversa.
