from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from .routes import router

app = FastAPI(title="Pustaka Hukum API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.middleware("http")
async def security_headers(request, call_next):
    res = await call_next(request)
    res.headers.setdefault("X-Content-Type-Options", "nosniff")
    res.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    res.headers.setdefault("Referrer-Policy", "same-origin")
    return res


# Mode produksi: bila UI sudah di-build, satu proses melayani UI dan API.
DIST = Path(__file__).resolve().parents[2] / "dist"
if DIST.is_dir():
    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str) -> FileResponse:
        if path.startswith("api/"):
            raise HTTPException(404, "Tidak ditemukan")
        target = (DIST / path).resolve()
        ok = target.is_file() and target.is_relative_to(DIST.resolve())
        return FileResponse(target if ok else DIST / "index.html")
