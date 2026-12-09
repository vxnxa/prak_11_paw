"""Uji cepat semua endpoint P11 dengan TestClient (tanpa server terpisah).

Jalankan:  .venv/bin/python tests/test_api.py
"""
from fastapi.testclient import TestClient

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app

client = TestClient(app)
ok = []


def cek(nama, kondisi, info=""):
    print(("PASS " if kondisi else "FAIL ") + nama + (f" — {info}" if info else ""))
    ok.append(kondisi)


r = client.get("/")
cek("GET / 200", r.status_code == 200 and r.json() == {"pesan": "API KRS berjalan"}, str(r.json()))

r = client.get("/matkul")
cek("GET /matkul bawaan 8, 4 data awal", r.status_code == 200 and len(r.json()) == 4, str(r.json()))

r = client.get("/matkul", params={"batas": 2})
cek("GET /matkul?batas=2 -> 2 item", len(r.json()) == 2)

r = client.get("/matkul", params={"sks": 3})
cek("GET /matkul?sks=3 -> 3 item", len(r.json()) == 3, str(len(r.json())))

r = client.get("/matkul", params={"sks": 2})
cek("GET /matkul?sks=2 -> 1 item (Kerja Praktik)", len(r.json()) == 1 and r.json()[0]["kode"] == "IF25-21099")

r = client.get("/matkul/IF25-22014")
cek("GET /matkul/IF25-22014 200", r.status_code == 200 and r.json()["nama"] == "Pengembangan Aplikasi Web")

r = client.get("/matkul/IF00-00000")
cek("GET /matkul/IF00-00000 404", r.status_code == 404, str(r.json()))

r = client.get("/matkul", params={"sks": "tiga"})
cek("GET /matkul?sks=tiga 422", r.status_code == 422, str(r.json()))

r = client.get("/halo/Sheiryzka")
cek("GET /halo/Sheiryzka", r.status_code == 200 and r.json() == {"pesan": "Halo, Sheiryzka"}, str(r.json()))

r = client.get("/matkul/cari", params={"q": "pengembangan"})
cek("GET /matkul/cari?q=pengembangan", r.status_code == 200 and len(r.json()) == 2, str(r.json()))

# 4 body salah -> 422, catat loc & msg
salah = [
    ({"kode": "SALAH", "nama": "Basis Data", "sks": 3}, "kode"),
    ({"kode": "IF25-22020", "nama": "AB", "sks": 3}, "nama"),
    ({"kode": "IF25-22020", "nama": "Jaringan Komputer", "sks": 9}, "sks"),
    ({"kode": "IF25-22020", "nama": "Jaringan Komputer", "sks": 0}, "sks"),
]
for i, (body, kolom) in enumerate(salah, 1):
    r = client.post("/matkul", json=body)
    d = r.json().get("detail", [{}])[0]
    cek(f"POST salah #{i} 422 loc={kolom}", r.status_code == 422 and d.get("loc", [])[-1] == kolom, f'{d.get("loc")} / {d.get("msg")}')

r = client.post("/matkul", json={"kode": "IF25-22020", "nama": "Jaringan Komputer", "sks": 3})
cek("POST baru 201", r.status_code == 201 and r.json()["id"] == 5, str(r.json()))

r = client.post("/matkul", json={"kode": "IF25-22020", "nama": "Jaringan Komputer", "sks": 3})
cek("POST duplikat 409", r.status_code == 409, str(r.json()))

r = client.put("/matkul/IF25-22020", json={"kode": "IF25-22020", "nama": "Jaringan Komputer Lanjut", "sks": 4})
cek("PUT ada 200", r.status_code == 200 and r.json()["nama"] == "Jaringan Komputer Lanjut" and r.json()["sks"] == 4, str(r.json()))

r = client.put("/matkul/IF00-00000", json={"kode": "IF00-00000", "nama": "Tidak Ada", "sks": 3})
cek("PUT tidak ada 404", r.status_code == 404, str(r.json()))

r = client.delete("/matkul/IF25-22020")
cek("DELETE ada 204", r.status_code == 204, str(r.status_code))

r = client.delete("/matkul/IF25-22020")
cek("DELETE tidak ada 404", r.status_code == 404, str(r.json()))

r = client.get("/matkul/IF25-22020")
cek("Setelah DELETE, GET 404", r.status_code == 404)

# CORS preflight dari http://localhost:3000
r = client.options("/matkul", headers={"Origin": "http://localhost:3000", "Access-Control-Request-Method": "POST"})
cek("CORS preflight mengizinkan localhost:3000", r.headers.get("access-control-allow-origin") == "http://localhost:3000", str(dict(r.headers)))

print()
print("SEMUA LULUS" if all(ok) else f"ADA {ok.count(False)} GAGAL dari {len(ok)}")
raise SystemExit(0 if all(ok) else 1)
