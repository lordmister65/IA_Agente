"""Captura do microfone e transcrição offline com whisper.cpp."""
from pathlib import Path
import subprocess
import tempfile
import wave

ROOT = Path(__file__).resolve().parent.parent
WHISPER_DIR = ROOT / "stt" / "whisper"
MODEL = ROOT / "stt" / "models" / "ggml-tiny.bin"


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
        raise MicrophoneError("Modelo não encontrado em stt\\models\\ggml-tiny.bin")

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

        print("Reconhecendo sua fala...")
        command = [
            str(cli_files[0]), "-m", str(MODEL), "-f", str(recording),
            "-l", "pt", "-otxt", "-of", str(output_prefix),
        ]
        try:
            result = subprocess.run(
                command, cwd=str(cli_files[0].parent), capture_output=True,
                timeout=180, check=False
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise MicrophoneError(f"Falha ao executar Whisper: {exc}") from exc
        transcript_file = Path(str(output_prefix) + ".txt")
        if result.returncode != 0 or not transcript_file.is_file():
            details = result.stderr.decode("utf-8", errors="replace").strip()
            raise MicrophoneError("Whisper não conseguiu transcrever: " + details[-600:])
        return transcript_file.read_text(encoding="utf-8-sig").strip()
