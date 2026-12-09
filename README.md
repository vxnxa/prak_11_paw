# Prak 11 PAW — Kerangka Kerja FastAPI

Nama: Sheiryzka Revania Maharani
NIM: 124140013
Mata kuliah: IF25-22014 Pengembangan Aplikasi Web — Kelas RA
Pertemuan 11: Kerangka Kerja FastAPI

Angka dari NIM: **A = 3** (digit terakhir), **B = 1** (digit kedua dari
belakang). Jadi batas bawaan `GET /matkul` adalah **5 + A = 8**, dan batas
ambil SKS di halaman KRS adalah **20 + B = 21 SKS**.

Referensi: starter code hands-on P11 dan P7 dari
[informatika-itera/IF25-22014-Pengembangan-Aplikasi-Web](https://github.com/informatika-itera/IF25-22014-Pengembangan-Aplikasi-Web).

## Yang dikerjakan

- `main.py` — API KRS lengkap (lihat “Endpoint” di bawah), CORS untuk
  `http://localhost:3000`, model Pydantic `MatkulIn`/`MatkulOut`.
- `web/` — halaman KRS Next.js dari P7 yang datanya diambil dari
  `http://localhost:8000/matkul`, lengkap dengan formulir tambah yang
  menampilkan pesan 422 dari FastAPI di dekat kolomnya.
- `routers/matkul.py` + `main_pengayaan.py` — pengayaan: APIRouter
  (`prefix="/matkul"`) dan dependency yang mewajibkan header
  `X-Kunci: rahasia-124140013` untuk POST/PUT/DELETE (401 bila salah).
  Sengaja dipisah dari `main.py` supaya POST/PUT/DELETE di tugas utama
  tetap bisa diuji di `/docs` tanpa header tambahan.
- `tests/test_api.py` — uji otomatis semua endpoint (23 pemeriksaan).

## Cara menjalankan

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
fastapi dev main.py
# API: http://localhost:8000   |   Docs: http://localhost:8000/docs
```

Halaman KRS (terminal kedua, API harus jalan dulu):

```bash
cd web
npm install
npm run dev
# http://localhost:3000
```

Data disimpan di list Python (`DATA` di `main.py`) dan hilang saat server
dimatikan; P12 memindahkannya ke PostgreSQL.

## Endpoint

| Metode | Path | Berhasil | Bila gagal |
|---|---|---|---|
| GET | `/` | 200 `{"pesan": "API KRS berjalan"}` | — |
| GET | `/matkul` | 200, query `sks` opsional, `batas` bawaan 8 | 422 bila `sks` bukan angka |
| GET | `/matkul/cari?q=...` | 200, cari nama (min. 2 huruf, tak peduli huruf besar) | 422 bila `q` kurang dari 2 huruf |
| GET | `/matkul/{kode}` | 200 | 404 “Mata kuliah tidak ditemukan” |
| GET | `/halo/{nama}` | 200 `{"pesan": "Halo, {nama}"}` | — |
| POST | `/matkul` | 201 | 422 bila body tak lolos validasi, 409 bila kode sudah ada |
| PUT | `/matkul/{kode}` | 200 | 404 bila kode tidak ada, 422 bila body salah |
| DELETE | `/matkul/{kode}` | 204 (tanpa isi) | 404 bila kode tidak ada |

Validasi `MatkulIn`: kode berpola `IF00-00000` (`^IF\d{2}-\d{5}$`),
nama minimal 3 huruf, SKS 1–6.

## Bukti uji (local, 9 Des 2026)

` .venv/bin/python tests/test_api.py` — **23/23 lulus**, antara lain:

- `GET /matkul?sks=3` → 3 item; `?sks=2` → 1 item (Kerja Praktik).
- `GET /matkul?sks=tiga` → **422**
  `{"detail": [{"type": "int_parsing", "loc": ["query", "sks"], "msg": "Input should be a valid integer, unable to parse string as an integer", "input": "tiga"}]}`
- `POST /matkul` body salah → **422**, masing-masing:
  - kode `"SALAH"` → `loc: ["body", "kode"]`, `msg: "String should match pattern '^IF\\d{2}-\\d{5}$'"`
  - nama `"AB"` → `loc: ["body", "nama"]`, `msg: "String should have at least 3 characters"`
  - sks `9` → `loc: ["body", "sks"]`, `msg: "Input should be less than or equal to 6"`
  - sks `0` → `loc: ["body", "sks"]`, `msg: "Input should be greater than or equal to 1"`
- `POST {"kode": "IF25-22020", "nama": "Jaringan Komputer", "sks": 3}` → **201**, `id: 5`; dikirim lagi → **409** `{"detail": "Kode mata kuliah sudah ada"}`.
- `PUT /matkul/IF25-22020` → **200** (nama jadi “Jaringan Komputer Lanjut”, sks 4); PUT kode tak ada → **404**.
- `DELETE /matkul/IF25-22020` → **204**; dihapus lagi → **404**; GET sesudahnya → **404**.
- Preflight CORS dari `http://localhost:3000` → `access-control-allow-origin: http://localhost:3000`.
- Server live (`uvicorn main:app --port 8000`): `GET /` dan `GET /matkul?sks=3` → 200.
- `web/`: `npm run build` berhasil (Next.js 15.5.29, route `/` 1.41 kB), `npm run start` → `http://localhost:3000` membalas **200** bersamaan dengan API 200.

Sebelum CORS dipasang, halaman KRS menampilkan “Gagal memuat” dan Console
menulis `Failed to fetch` / CORS error walau server membalas 200 di tab
Network; sesudah `CORSMiddleware` dipasang untuk `http://localhost:3000`,
data dari `/matkul` tampil dan formulir POST berhasil (201) dengan pesan
“Mata kuliah tersimpan.”, sedangkan body salah menampilkan pesan 422
(`detail[0].msg`) di dekat kolom yang salah.
