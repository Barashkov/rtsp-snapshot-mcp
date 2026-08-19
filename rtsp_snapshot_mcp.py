#!/usr/bin/env python3
import base64
import json
import os
import subprocess
import tempfile
from typing import Optional

from fastmcp import FastMCP

try:
    from fastmcp.utilities.types import Image as FastMCPImage
except ImportError:
    FastMCPImage = None

FFMPEG_BIN = os.getenv("FFMPEG_BIN", "ffmpeg")
DEFAULT_RTSP_URL = os.getenv("RTSP_URL", "")
RTSP_TRANSPORT = os.getenv("RTSP_TRANSPORT", "tcp")
FFMPEG_TIMEOUT = int(os.getenv("FFMPEG_TIMEOUT", "20"))

# Значение по умолчанию, если max_width не передан в вызове
DEFAULT_MAX_WIDTH = int(os.getenv("MAX_IMAGE_DIMENSION", "512"))

# Разумные границы, чтобы никто не попросил 10000px
MIN_WIDTH = 64
MAX_WIDTH_LIMIT = 2560

mcp = FastMCP("rtsp-snapshot-mcp")


def grab_frame(url: str, max_width: int) -> bytes:
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
        out_path = tmp.name

    # rtsp_transport работает только с rtsp:// URL
    is_rtsp = url.startswith("rtsp://") or url.startswith("rtsps://")
    
    cmd = [
        FFMPEG_BIN,
        "-y",
        "-hide_banner",
        "-loglevel", "error",
        "-nostdin",
    ]
    
    if is_rtsp:
        cmd.extend(["-rtsp_transport", RTSP_TRANSPORT])
    
    cmd.extend([
        "-i", url,
        "-frames:v", "1",
        "-an",
        "-vf", f"scale='min({max_width},iw)':-2",
        "-q:v", "5",
        out_path,
    ])

    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=FFMPEG_TIMEOUT)
        if proc.returncode != 0:
            err = proc.stderr.decode(errors="ignore").strip()
            raise RuntimeError(f"ffmpeg failed: {err}")
        with open(out_path, "rb") as f:
            return f.read()
    finally:
        try:
            os.unlink(out_path)
        except OSError:
            pass


@mcp.tool()
def rtsp_snapshot(
    rtsp_url: Optional[str] = None,
    max_width: Optional[int] = None,
):
    """
    Делает снимок с RTSP-камеры и возвращает его для анализа LLM.

    Параметры:
      rtsp_url: RTSP-адрес камеры. Если не указан — используется RTSP_URL из env.
      max_width: максимальная ширина кадра в пикселях (64–2560).
                 Если не указан — берётся MAX_IMAGE_DIMENSION из env (по умолчанию 512).
                 Больше ширина = больше деталей, но и больше токенов.
    """
    url = rtsp_url or DEFAULT_RTSP_URL
    if not url:
        raise ValueError("Не указан RTSP URL. Передай rtsp_url или задай RTSP_URL.")

    width = DEFAULT_MAX_WIDTH
    if max_width is not None:
        width = max(MIN_WIDTH, min(int(max_width), MAX_WIDTH_LIMIT))

    jpeg_bytes = grab_frame(url, width)
    jpeg_b64 = base64.b64encode(jpeg_bytes).decode("ascii")

    if FastMCPImage is not None:
        image_block = FastMCPImage(data=jpeg_bytes, format="jpeg")
    else:
        image_block = {
            "type": "image",
            "data": jpeg_b64,
            "mimeType": "image/jpeg",
        }

    return [
        json.dumps({
            "format": "jpeg",
            "size": len(jpeg_bytes),
            "max_width": width,
            "source": "rtsp-snapshot",
        }),
        image_block,
    ]


if __name__ == "__main__":
    mcp.run(transport="stdio")
