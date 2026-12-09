"""Captura do microfone e transcrição offline com whisper.cpp."""
from pathlib import Path
import os
import sys
import subprocess
import tempfile
import wave
from time import perf_counter

ROOT = Path(os.environ["IA_ASSET_ROOT"]).resolve() if os.environ.get("IA_ASSET_ROOT") else (Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent.parent)
WHISPER_DIR = ROOT / "stt" / "whisper"
BASE_MODEL = ROOT / "stt" / "models" / "ggml-base.bin"
TINY_MODEL = ROOT / "stt" / "models" / "ggml-tiny.bin"
MODEL = BASE_MODEL if BASE_MODEL.is_file() else TINY_MODEL


class MicrophoneError(RuntimeError):
    pass


def listen():
    """Enter inicia/paralisa a gravação; retorna texto em português."""
    try:
        import sounddevice as sd
    except ImportError as exc:
        raise MicrophoneError("Instale a biblioteca: python -m pip install sounddevice") from exc

    cli_files = list(WHISPER_DIR.rglob("whisper-cli.exe"))
    if not cli_files:
        raise MicrophoneError("whisper-cli.exe não encontrado em stt\\whisper")
    if not MODEL.is_file():
        raise MicrophoneError(f"Modelo de voz não encontrado: {MODEL}")

    with tempfile.TemporaryDirectory(prefix="ia_agente_mic_") as folder:
        recording = Path(folder) / "pergunta.wav"
        output_prefix = Path(folder) / "transcricao"
        chunks = []
        sample_rate = 16000
        max_bytes = sample_rate * 2 * 60  # máximo de 60 segundos de áudio
        stored_bytes = 0

        def callback(indata, frames, time_info, status):
            nonlocal stored_bytes
            if stored_bytes < max_bytes:
                audio = indata.tobytes()
                chunks.append(audio[:max_bytes - stored_bytes])
                stored_bytes += min(len(audio), max_bytes - stored_bytes)

        print("Gravando... fale sua pergunta. Pressione Enter para terminar (máx. 60 s).")
        try:
            with sd.InputStream(samplerate=sample_rate, channels=1,
                                dtype="int16", callback=callback):
                input()
        except (sd.PortAudioError, OSError) as exc:
            raise MicrophoneError(f"Não foi possível acessar o microfone: {exc}") from exc

        if stored_bytes < sample_rate * 2 // 4:
            raise MicrophoneError("Gravação muito curta. Tente falar por pelo menos um segundo.")

        with wave.open(str(recording), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)
            wav.writeframes(b"".join(chunks))

        print(f"Reconhecendo sua fala com {MODEL.name}...")
        command = [
            str(cli_files[0]), "-m", str(MODEL), "-f", str(recording),
            "-l", "pt", "-otxt", "-of", str(output_prefix),
        ]
        whisper_start = perf_counter()
        try:
            result = subprocess.run(
                command, cwd=str(cli_files[0].parent), capture_output=True,
                timeout=180, check=False
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise MicrophoneError(f"Falha ao executar Whisper: {exc}") from exc
        print(f"[Whisper (transcrição): {perf_counter() - whisper_start:.2f} s]")
        transcript_file = Path(str(output_prefix) + ".txt")
        if result.returncode != 0 or not transcript_file.is_file():
            details = result.stderr.decode("utf-8", errors="replace").strip()
            raise MicrophoneError("Whisper não conseguiu transcrever: " + details[-600:])
        return transcript_file.read_text(encoding="utf-8-sig").strip()


def listen_auto():
    """Escuta uma pergunta automaticamente por nível de áudio, sem apertar Enter."""
    import queue
    import time
    try:
        import numpy as np
        import sounddevice as sd
    except ImportError as exc:
        raise MicrophoneError("Instale: python -m pip install numpy sounddevice") from exc

    sample_rate = 16000
    blocksize = 1600
    q = queue.Queue(maxsize=200)
    chunks = []
    pre_roll = []
    started = False
    voiced = 0
    silence = 0
    noise = 0.003
    max_record_blocks = 300  # 30 segundos
    max_wait = 20

    def callback(indata, frames, time_info, status):
        try:
            q.put_nowait(indata.copy())
        except queue.Full:
            pass

    print("\nEscutando... fale sua pergunta. Ctrl+C para sair.")
    try:
        with sd.InputStream(samplerate=sample_rate, channels=1, blocksize=blocksize,
                            dtype="int16", callback=callback):
            deadline = time.monotonic() + max_wait
            while True:
                if not started and time.monotonic() >= deadline:
                    return ""
                try:
                    frame = q.get(timeout=0.5)
                except queue.Empty:
                    continue
                rms = float(np.sqrt(np.mean((frame.astype(np.float32) / 32768.0) ** 2)))
                loud = rms > max(0.015, noise * 3.5)
                if not started:
                    pre_roll.append(frame.tobytes())
                    pre_roll = pre_roll[-5:]
                    if loud:
                        voiced += 1
                    else:
                        voiced = 0
                        noise = 0.97 * noise + 0.03 * rms
                    if voiced >= 3:
                        started = True
                        chunks.extend(pre_roll)
                        print("Fala detectada. Aguardando você terminar...")
                else:
                    chunks.append(frame.tobytes())
                    silence = 0 if loud else silence + 1
                    if silence >= 12 or len(chunks) >= max_record_blocks:
                        break
    except (sd.PortAudioError, OSError) as exc:
        raise MicrophoneError(f"Falha ao acessar microfone: {exc}") from exc

    if len(chunks) < 5:
        return ""
    with tempfile.TemporaryDirectory(prefix="ia_auto_") as folder:
        recording = Path(folder) / "pergunta.wav"
        output_prefix = Path(folder) / "transcricao"
        with wave.open(str(recording), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)
            wav.writeframes(b"".join(chunks))
        cli_files = list(WHISPER_DIR.rglob("whisper-cli.exe"))
        if not cli_files or not MODEL.is_file():
            raise MicrophoneError(f"Whisper ou modelo não encontrado nas pastas stt: {MODEL.name}")
        print(f"Reconhecendo sua fala com {MODEL.name}...")
        command = [str(cli_files[0]), "-m", str(MODEL), "-f", str(recording),
                   "-l", "pt", "-otxt", "-of", str(output_prefix)]
        whisper_start = perf_counter()
        try:
            result = subprocess.run(command, cwd=str(cli_files[0].parent),
                                    capture_output=True, timeout=180, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise MicrophoneError(f"Falha ao executar Whisper: {exc}") from exc
        print(f"[Whisper (transcrição): {perf_counter() - whisper_start:.2f} s]")
        transcript_file = Path(str(output_prefix) + ".txt")
        if result.returncode != 0 or not transcript_file.is_file():
            details = result.stderr.decode("utf-8", errors="replace").strip()
            raise MicrophoneError("Whisper não conseguiu transcrever: " + details[-600:])
        return transcript_file.read_text(encoding="utf-8-sig").strip()
