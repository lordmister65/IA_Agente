"""Síntese de fala offline com Piper para Windows (sem dependências Python extras)."""
from pathlib import Path
import os
import subprocess
import tempfile
import sys

ROOT = Path(os.environ["IA_ASSET_ROOT"]).resolve() if os.environ.get("IA_ASSET_ROOT") else (Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent.parent)
PIPER = ROOT / "voice" / "piper" / "piper.exe"
MODEL = ROOT / "voice" / "piper" / "pt_BR-faber-medium.onnx"
CONFIG = ROOT / "voice" / "piper" / "pt_BR-faber-medium.onnx.json"

class VoiceError(RuntimeError):
    pass

def speak(text):
    """Gera áudio WAV no Piper e reproduz no próprio Windows."""
    if not sys.platform.startswith("win"):
        raise VoiceError("A reprodução por voz desta versão requer Windows.")
    for filename in (PIPER, MODEL, CONFIG):
        if not filename.is_file():
            raise VoiceError(f"Arquivo de voz não encontrado: {filename}")

    import winsound
    with tempfile.TemporaryDirectory(prefix="ia_agente_") as directory:
        wav = Path(directory) / "resposta.wav"
        command = [
            str(PIPER), "--model", str(MODEL), "--config", str(CONFIG),
            "--output_file", str(wav),
        ]
        try:
            result = subprocess.run(
                command, input=text.encode("utf-8"), capture_output=True,
                timeout=120, cwd=str(PIPER.parent), check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise VoiceError(f"Não foi possível executar o Piper: {exc}") from exc
        if result.returncode != 0 or not wav.is_file() or wav.stat().st_size == 0:
            details = result.stderr.decode("utf-8", errors="replace").strip()
            raise VoiceError("O Piper não gerou o áudio. " + details[-500:])
        try:
            winsound.PlaySound(str(wav), winsound.SND_FILENAME)
        except RuntimeError as exc:
            raise VoiceError(f"Não foi possível reproduzir o áudio: {exc}") from exc
