from fastapi import FastAPI, HTTPException, Request

app = FastAPI(title="JPEG HTTP Deneyi")


@app.post("/api/upload-test")
async def upload_test(request: Request) -> dict[str, int]:
    if request.headers.get("content-type") != "image/jpeg":
        raise HTTPException(status_code=415, detail="Content-Type image/jpeg olmali.")

    received_bytes = 0
    async for chunk in request.stream():
        received_bytes += len(chunk)

    if received_bytes == 0:
        raise HTTPException(status_code=400, detail="Istek govdesi bos.")

    return {"received_bytes": received_bytes}