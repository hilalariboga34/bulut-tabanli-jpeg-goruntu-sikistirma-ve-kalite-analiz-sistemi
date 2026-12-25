"""JPEG analiz paneli. HTTP gönderim ucu http_deneyi.py içinde paylaşılır."""

import base64
from pathlib import Path

import cv2
import numpy as np
from fastapi import HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool

from http_deneyi import app

ROOT = Path(__file__).resolve().parent
UI = ROOT / "panel_ui"
DEMO = ROOT / "data" / "reference" / "kodak" / "kodim23.png"
QUALITIES = (95, 75, 50, 25)
MAX_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 4_000_000
DIFFERENCE_LIMIT = 64

app.mount("/panel-static", StaticFiles(directory=UI), name="panel-static")


@app.get("/", include_in_schema=False)
def dashboard():
    page = (UI / "index.html").read_text(encoding="utf-8")
    hidden = "" if DEMO.is_file() else "hidden"
    return HTMLResponse(page.replace("{{KODAK_HIDDEN}}", hidden))


@app.get("/api/panel-demo", include_in_schema=False)
def demo():
    if not DEMO.is_file():
        raise HTTPException(404, "Kodak örneği bulunamadı. Bir PNG veya JPEG seçebilirsin.")
    return FileResponse(DEMO, media_type="image/png")


def encode(extension: str, pixels: np.ndarray, options: list[int]) -> np.ndarray:
    ok, buffer = cv2.imencode(extension, pixels, options)
    if not ok:
        raise HTTPException(500, "Görüntü kodlanamadı.")
    return buffer


def as_base64(buffer: np.ndarray) -> str:
    return base64.b64encode(buffer).decode("ascii")


def analyze_image(raw: bytearray) -> dict:
    if not raw.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")):
        raise HTTPException(415, "PNG veya JPEG biçiminde bir görüntü seç.")

    try:
        reference = cv2.imdecode(np.frombuffer(raw, dtype=np.uint8), cv2.IMREAD_COLOR)
    except cv2.error as exc:
        raise HTTPException(400, "Görüntü okunamadı.") from exc

    if reference is None:
        raise HTTPException(400, "Görüntü okunamadı.")

    height, width = reference.shape[:2]
    if height * width > MAX_PIXELS:
        raise HTTPException(413, "Görüntü en fazla 4 megapiksel olabilir.")

    png_options = [cv2.IMWRITE_PNG_COMPRESSION, 3]
    reference_png = encode(".png", reference, png_options)
    reference_float = reference.astype(np.float64)
    results = []

    for quality in QUALITIES:
        compressed = encode(".jpg", reference, [cv2.IMWRITE_JPEG_QUALITY, quality])
        decoded = cv2.imdecode(compressed, cv2.IMREAD_COLOR)
        if decoded is None or decoded.shape != reference.shape:
            raise HTTPException(500, "JPEG çıktısının boyutları doğrulanamadı.")

        difference = reference_float - decoded
        mse = float(np.mean(difference ** 2))
        psnr = float(10 * np.log10(255 ** 2 / mse)) if mse else None
        pixel_error = np.abs(difference).mean(axis=2)
        grayscale = np.rint(
            np.clip(pixel_error, 0, DIFFERENCE_LIMIT) * (255 / DIFFERENCE_LIMIT)
        ).astype(np.uint8)
        difference_png = encode(".png", grayscale, png_options)

        results.append({
            "quality": quality,
            "jpeg_bytes": int(compressed.nbytes),
            "mse": mse,
            "psnr_db": psnr,
            "jpeg_base64": as_base64(compressed),
            "difference_base64": as_base64(difference_png),
        })

    return {
        "width": width,
        "height": height,
        "input_bytes": len(raw),
        "difference_limit": DIFFERENCE_LIMIT,
        "reference_base64": as_base64(reference_png),
        "results": results,
    }


@app.post("/api/analyze")
async def analyze(request: Request):
    raw = bytearray()
    async for chunk in request.stream():
        if len(raw) + len(chunk) > MAX_BYTES:
            raise HTTPException(413, "Dosya en fazla 10 MiB olabilir.")
        raw.extend(chunk)

    return await run_in_threadpool(analyze_image, raw)