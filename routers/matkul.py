"""Pengayaan P11 — APIRouter + dependency kunci.

File ini TIDAK dipakai main.py, supaya POST/PUT/DELETE di tugas utama
tetap bisa diuji di /docs tanpa header tambahan (Bagian 3–4).

Cara memakai pengayaan ini: jalankan main_pengayaan.py, lalu kirim
header  X-Kunci: rahasia-124140013  pada POST, PUT, dan DELETE.
Tanpa / dengan kunci salah, FastAPI membalas 401.
"""

from fastapi import APIRouter, Depends, Header, HTTPException

from main import DATA, MatkulIn, MatkulOut, _cari

router = APIRouter(prefix="/matkul", tags=["Mata kuliah"])


def wajib_kunci(x_kunci: str | None = Header(default=None)):
    """Dependency: tolak 401 bila header X-Kunci bukan rahasia-124140013."""
    if x_kunci != "rahasia-124140013":
        raise HTTPException(status_code=401, detail="Kunci tidak sah")
    return x_kunci


@router.get("", response_model=list[MatkulOut])
def daftar(sks: int | None = None, batas: int = 8):
    hasil = [m for m in DATA if sks is None or m["sks"] == sks]
    return hasil[:batas]


@router.post("", response_model=MatkulOut, status_code=201, dependencies=[Depends(wajib_kunci)])
def tambah(matkul: MatkulIn):
    if _cari(matkul.kode) is not None:
        raise HTTPException(status_code=409, detail="Kode mata kuliah sudah ada")
    baru = {"id": max((m["id"] for m in DATA), default=0) + 1, **matkul.model_dump()}
    DATA.append(baru)
    return baru


@router.put("/{kode}", response_model=MatkulOut, dependencies=[Depends(wajib_kunci)])
def ubah(kode: str, matkul: MatkulIn):
    lama = _cari(kode)
    if lama is None:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    baru = {"id": lama["id"], "kode": kode, "nama": matkul.nama, "sks": matkul.sks}
    DATA[DATA.index(lama)] = baru
    return baru


@router.delete("/{kode}", status_code=204, dependencies=[Depends(wajib_kunci)])
def hapus(kode: str):
    matkul = _cari(kode)
    if matkul is None:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    DATA.remove(matkul)
    return None
