"""Multimodal helpers for images, audio, and uploaded files."""

from __future__ import annotations

import base64
import json
from pathlib import Path
from typing import Iterable

from .types import AttachmentSummary


def summarize_image(image_path: str | Path | None) -> AttachmentSummary | None:
    """Inspect an image locally and return metadata useful to a text model."""

    if not image_path:
        return None
    path = Path(image_path)
    if not path.exists():
        return AttachmentSummary("image", f"Image path not found: {path}", {"path": str(path)})
    try:
        from PIL import Image, ImageStat

        with Image.open(path) as img:
            img = img.convert("RGB")
            stat = ImageStat.Stat(img.resize((1, 1)))
            color = tuple(int(v) for v in stat.mean)
            summary = (
                f"Uploaded image: {path.name}, {img.width}x{img.height}px, RGB. "
                f"Approximate dominant color: rgb{color}."
            )
            return AttachmentSummary(
                "image",
                summary,
                {"path": str(path), "width": img.width, "height": img.height, "dominant_rgb": color},
            )
    except Exception as exc:
        return AttachmentSummary("image", f"Could not inspect image {path.name}: {exc}", {"path": str(path)})


def image_to_ollama_base64(image_path: str | Path | None) -> str | None:
    if not image_path:
        return None
    path = Path(image_path)
    if not path.exists():
        return None
    return base64.b64encode(path.read_bytes()).decode("ascii")


def transcribe_audio(audio_path: str | Path | None) -> AttachmentSummary | None:
    """Transcribe audio if faster-whisper is installed, otherwise return metadata."""

    if not audio_path:
        return None
    path = Path(audio_path)
    if not path.exists():
        return AttachmentSummary("audio", f"Audio path not found: {path}", {"path": str(path)})
    try:
        from faster_whisper import WhisperModel

        model = WhisperModel("base", device="cpu", compute_type="int8")
        segments, info = model.transcribe(str(path), beam_size=3)
        text = " ".join(segment.text.strip() for segment in segments).strip()
        if not text:
            text = "[No speech detected.]"
        return AttachmentSummary(
            "audio",
            f"Audio transcription ({info.language}, p={info.language_probability:.2f}): {text}",
            {"path": str(path), "language": info.language, "text": text},
        )
    except Exception as exc:
        return AttachmentSummary(
            "audio",
            f"Audio uploaded: {path.name}. Install faster-whisper for transcription. Detail: {exc}",
            {"path": str(path), "transcribed": False},
        )


def summarize_files(files: Iterable[str | Path] | None, max_bytes: int = 12000) -> list[AttachmentSummary]:
    """Summarize uploaded project files without loading huge binaries."""

    summaries: list[AttachmentSummary] = []
    if not files:
        return summaries
    for item in files:
        path = Path(item)
        if not path.exists() or path.is_dir():
            continue
        metadata = {"path": str(path), "bytes": path.stat().st_size}
        try:
            if path.suffix.lower() in {".txt", ".md", ".py", ".js", ".ts", ".tsx", ".json", ".yaml", ".yml", ".toml", ".html", ".css"}:
                text = path.read_text(encoding="utf-8", errors="replace")[:max_bytes]
                preview = text.replace("\r", "")[:1200]
                if path.suffix.lower() == ".json":
                    try:
                        json.loads(text)
                        metadata["json_valid"] = True
                    except Exception:
                        metadata["json_valid"] = False
                summaries.append(AttachmentSummary("file", f"{path.name}: {preview}", metadata))
            else:
                summaries.append(AttachmentSummary("file", f"{path.name}: binary or unsupported preview skipped.", metadata))
        except Exception as exc:
            summaries.append(AttachmentSummary("file", f"{path.name}: could not read file: {exc}", metadata))
    return summaries
