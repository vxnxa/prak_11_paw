"""API KRS — Praktikum 11 Pengembangan Aplikasi Web (FastAPI).

Nama : Sheiryzka Revania Maharani
NIM  : 124140013
A    : 3  (digit terakhir NIM)
B    : 1  (digit kedua dari belakang NIM)
Batas bawaan GET /matkul = 5 + A = 8

Jalankan:
    python -m venv .venv
    # Windows: .venv\\Scripts\\activate   |   Linux/macOS: source .venv/bin/activate
    pip install -r requirements.txt
    fastapi dev main.py        # http://localhost:8000 , docs di http://localhost:8000/docs

Data disimpan di list Python (DATA) dan hilang saat server dimatikan;
P12 memindahkannya ke PostgreSQL.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="API KRS")

# CORS — Bagian 1 soal 3 / Bagian 4 soal 3.
# Next.js di port 3000 dan FastAPI di port 8000 adalah asal berbeda,
# jadi tanpa izin ini browser memblokir respons walau server membalas 200.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# A = 3, jadi batas bawaan = 5 + A = 8
BATAS_BAWAAN = 5 + 3

DATA: list[dict] = [
    {"id": 1, "kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"id": 2, "kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"id": 3, "kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"id": 4, "kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]


def _cari(kode: str) -> dict | None:
    """Cari satu mata kuliah berdasarkan kode, atau None bila tidak ada."""
    for matkul in DATA:
        if matkul["kode"] == kode:
            return matkul
    return None


# --- Model Pydantic (Bagian 3 soal 1) -------------------------------------
class MatkulIn(BaseModel):
    """Body yang diterima saat tambah/ubah mata kuliah.

    Aturan validasi (ditolak 422 bila dilanggar, sebelum fungsi jalan):
    - kode: pola IF00-00000, contoh IF25-22014
    - nama: minimal 3 huruf
    - sks : 1 sampai 6
    """

    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)


class MatkulOut(MatkulIn):
    """Yang dikirim balik ke client: sama seperti MatkulIn ditambah id."""

    id: int


@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}


# --- Bagian 2 soal 1: TODO 1 ----------------------------------------------
@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(sks: int | None = None, batas: int = BATAS_BAWAAN):
    """Daftar mata kuliah.

    Query opsional:
    - sks   : saring hanya mata kuliah dengan SKS tersebut
    - batas : jumlah maksimum yang dikembalikan, bawaan 5 + A = 8

    Contoh: GET /matkul?sks=3  dan  GET /matkul?batas=2
    /matkul?sks=tiga ditolak 422 karena sks harus angka (type hint int).
    """
    hasil = [m for m in DATA if sks is None or m["sks"] == sks]
    return hasil[:batas]


# Route tetap ditulis SEBELUM /matkul/{kode}, kalau tidak "cari" akan
# tertangkap sebagai kode. (Latihan mandiri Modul 11.)
@app.get("/matkul/cari", response_model=list[MatkulOut])
def cari_matkul(q: str = Query(min_length=2)):
    """Cari berdasarkan nama, tanpa membedakan huruf besar/kecil.

    Contoh: GET /matkul/cari?q=pengembangan
    """
    return [m for m in DATA if q.lower() in m["nama"].lower()]


# --- Bagian 2 soal 2: TODO 2 ----------------------------------------------
@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str):
    """Satu mata kuliah; 404 bila kode tidak ada."""
    matkul = _cari(kode)
    if matkul is None:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    return matkul


# --- Bagian 2 soal 4 -------------------------------------------------------
@app.get("/halo/{nama}")
def halo(nama: str):
    """Sapaan sederhana untuk membuktikan path parameter bekerja."""
    return {"pesan": f"Halo, {nama}"}


# --- Bagian 3 soal 2: TODO 3 ----------------------------------------------
@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(matkul: MatkulIn):
    """Tambah mata kuliah; 201 bila berhasil, 409 bila kode sudah ada."""
    if _cari(matkul.kode) is not None:
        raise HTTPException(status_code=409, detail="Kode mata kuliah sudah ada")
    baru = {"id": max((m["id"] for m in DATA), default=0) + 1, **matkul.model_dump()}
    DATA.append(baru)
    return baru


# --- Bagian 3 soal 4 / TODO 4 ---------------------------------------------
@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, matkul: MatkulIn):
    """Ubah seluruh data satu mata kuliah; 404 bila kode tidak ada.

    Kode di path yang menjadi kunci; kode di body disamakan dengan path
    supaya URL dan isi tetap konsisten. id lama dipertahankan.
    """
    lama = _cari(kode)
    if lama is None:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    baru = {"id": lama["id"], "kode": kode, "nama": matkul.nama, "sks": matkul.sks}
    DATA[DATA.index(lama)] = baru
    return baru


@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str):
    """Hapus satu mata kuliah; 204 (tanpa isi) bila berhasil, 404 bila tidak ada."""
    matkul = _cari(kode)
    if matkul is None:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    DATA.remove(matkul)
    return None
