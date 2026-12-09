"""Varian pengayaan P11: app yang sama, tapi endpoint tulisnya dijaga kunci.

Jalankan:  fastapi dev main_pengayaan.py --port 8001
Lalu di /docs kirim header X-Kunci: rahasia-124140013 untuk POST/PUT/DELETE.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from main import beranda
from routers.matkul import router as matkul_router

app = FastAPI(title="API KRS (Pengayaan)")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.get("/")(beranda)
app.include_router(matkul_router)
