"""IA Agente escolar offline: python main.py [--check | --benchmark | --voice | --mic]."""
import argparse
import sys
from time import perf_counter

from agent.conversation import Conversation
from agent.local_llm import LocalLLM, LocalLLMError
from config import Settings

def main():
    parser = argparse.ArgumentParser(description="IA Agente — chat offline")
    parser.add_argument("--check", action="store_true", help="Verifica o servidor local")
    parser.add_argument("--benchmark", action="store_true", help="Mede uma resposta")
    parser.add_argument("--voice", action="store_true", help="Lê respostas em voz alta pelo Piper")
    parser.add_argument("--mic", action="store_true", help="Perguntas por microfone com Whisper.cpp")
    parser.add_argument("--auto", action="store_true", help="Detecta sua fala automaticamente; requer --mic")
    parser.add_argument("--avatar", action="store_true", help="Expõe estados para Unity em 127.0.0.1:8765")
    args = parser.parse_args()
    if args.auto and not args.mic:
        parser.error("--auto requer --mic")
    try:
        settings = Settings()
        llm = LocalLLM(settings.url, settings.timeout)
        llm.health()
        if args.check:
            print("Servidor llama.cpp acessível em", settings.url)
            return 0
        avatar = None
        if args.avatar:
            from agent.avatar_bridge import AvatarBridge
            avatar = AvatarBridge()
            print("Avatar Unity: http://127.0.0.1:8765/state")
        conversation = Conversation(settings.history_turns)
        if args.benchmark:
            question = "Em duas frases, explique o que é um computador."
            if avatar:
                avatar.set_state("thinking")
            start = perf_counter()
            answer = llm.chat(settings.model, conversation.messages(question))
            print("Pergunta:", question)
            print("Resposta:", answer)
            print(f"Tempo total: {perf_counter() - start:.2f} segundos")
            return 0
        if args.voice:
            from agent.speech import VoiceError, speak
        if args.mic:
            from agent.listening import MicrophoneError, listen, listen_auto
        print("IA Agente offline — chat em português" + (" + microfone" if args.mic else "") + (" + voz" if args.voice else ""))
        print("Modo automático: fale sua pergunta; Ctrl+C para sair." if args.auto else "Comandos: /limpar, /sair")
        while True:
            try:
                if args.mic:
                    command = "" if args.auto else input("\nEnter para falar (/sair para encerrar, /limpar para limpar): ").strip().lower()
                    if command in ("/sair", "sair", "/exit"):
                        return 0
                    if command == "/limpar":
                        conversation.clear()
                        print("Histórico limpo.")
                        continue
                    try:
                        if avatar:
                            avatar.set_state("listening")
                        audio_start = perf_counter()
                        question = listen_auto() if args.auto else listen()
                        audio_elapsed = perf_counter() - audio_start
                        print("Você:", question)
                        print(f"[Escuta + transcrição: {audio_elapsed:.2f} s (inclui tempo falando e silêncio)]")
                    except MicrophoneError as error:
                        if avatar:
                            avatar.set_state("error")
                        print("Aviso: falha no microfone/transcrição:", error, file=sys.stderr)
                        continue
                else:
                    question = input("\nVocê: ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\nAté logo!")
                return 0
            if not question:
                if avatar:
                    avatar.set_state("idle")
                continue
            if question.lower() in ("/sair", "sair", "/exit"):
                return 0
            if question.lower() == "/limpar":
                conversation.clear()
                print("Histórico limpo.")
                continue
            start = perf_counter()
            answer = llm.chat(settings.model, conversation.messages(question))
            conversation.remember(question, answer)
            print("\nAgente:", answer)
            llm_elapsed = perf_counter() - start
            print(f"[Qwen3 (geração da resposta): {llm_elapsed:.2f} s]")
            if args.voice:
                if avatar:
                    avatar.set_state("talking")
                voice_start = perf_counter()
                try:
                    speak(answer)
                    print(f"[Piper (geração + reprodução): {perf_counter() - voice_start:.2f} s]")
                except VoiceError as error:
                    if avatar:
                        avatar.set_state("error")
                    print("Aviso: falha na voz:", error, file=sys.stderr)
            if avatar:
                avatar.set_state("idle")

    except (LocalLLMError, ValueError) as error:
        print("Erro:", error, file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
