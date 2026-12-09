"use client";

// P11 — halaman KRS (P7) yang datanya diambil dari FastAPI, bukan lagi /matkul.json.
// NIM 124140013: A = 3, B = 1, jadi batas ambil = 20 + B = 21 SKS.
// Sebelum CORS dipasang di FastAPI, fetch ini gagal di Console dengan
// "Failed to fetch" / CORS error; sesudah CORSMiddleware dipasang untuk
// http://localhost:3000, data tampil.
import { useEffect, useState } from "react";
import KartuMatkul from "../components/KartuMatkul";

const API = "http://localhost:8000/matkul";
const BATAS_SKS = 20 + 1; // 20 + B

export default function Beranda() {
  const [data, setData] = useState([]);
  const [memuat, setMemuat] = useState(true);
  const [gagal, setGagal] = useState("");
  const [diambil, setDiambil] = useState([]); // kode mata kuliah yang diambil

  // Form tambah mata kuliah (formulir terkendali)
  const [kode, setKode] = useState("");
  const [nama, setNama] = useState("");
  const [sks, setSks] = useState(3);
  const [galat, setGalat] = useState({}); // { kode: msg, nama: msg, sks: msg }
  const [pesan, setPesan] = useState("");

  async function muat() {
    setMemuat(true);
    setGagal("");
    try {
      const res = await fetch(API);
      if (!res.ok) throw new Error(`Server membalas ${res.status}`);
      setData(await res.json());
    } catch (e) {
      // Inilah yang terlihat sebelum CORS: "Failed to fetch".
      setGagal("Gagal memuat. Pastikan API FastAPI jalan di http://localhost:8000 dan CORS untuk http://localhost:3000 sudah dipasang.");
      console.error(e);
    } finally {
      setMemuat(false);
    }
  }

  useEffect(() => {
    muat();
  }, []);

  const totalSks = data
    .filter((m) => diambil.includes(m.kode))
    .reduce((jumlah, m) => jumlah + m.sks, 0);

  function toggleAmbil(matkul) {
    setDiambil((sebelum) =>
      sebelum.includes(matkul.kode)
        ? sebelum.filter((k) => k !== matkul.kode)
        : totalSks + matkul.sks > BATAS_SKS
          ? sebelum // melewati batas 21 SKS: tombol sudah disabled, jadi tidak sampai sini
          : [...sebelum, matkul.kode]
    );
  }

  async function tambah(e) {
    e.preventDefault();
    setGalat({});
    setPesan("");
    const res = await fetch(API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ kode, nama, sks: Number(sks) }),
    });
    if (res.status === 422) {
      // Bagian 4 soal 4: tampilkan pesan 422 dari FastAPI di dekat kolomnya.
      // Respons FastAPI: { detail: [{ loc: ["body", "sks"], msg: "...", ... }] }
      const { detail } = await res.json();
      const perKolom = {};
      for (const d of detail) {
        const kolom = d.loc[d.loc.length - 1];
        perKolom[kolom] = d.msg;
      }
      setGalat(perKolom);
      return;
    }
    if (res.status === 409) {
      const { detail } = await res.json();
      setGalat({ kode: detail });
      return;
    }
    if (!res.ok) {
      setGalat({ umum: "Gagal menyimpan. Coba lagi." });
      return;
    }
    setPesan("Mata kuliah tersimpan.");
    setKode("");
    setNama("");
    setSks(3);
    muat();
  }

  return (
    <main>
      <h1>Mata kuliah</h1>
      <p>
        Total SKS diambil: {totalSks} / {BATAS_SKS} SKS
      </p>

      {memuat && <p>Memuat…</p>}
      {gagal && <p role="alert">{gagal}</p>}

      {!memuat &&
        !gagal &&
        data.map((m) => (
          <KartuMatkul
            key={m.kode}
            kode={m.kode}
            nama={m.nama}
            sks={m.sks}
            diambil={diambil.includes(m.kode)}
            disabledAmbil={
              !diambil.includes(m.kode) && totalSks + m.sks > BATAS_SKS
            }
            onAmbil={() => toggleAmbil(m)}
          />
        ))}

      <h2>Tambah mata kuliah</h2>
      <form onSubmit={tambah}>
        <div>
          <label htmlFor="kode">Kode</label>
          <input
            id="kode"
            value={kode}
            onChange={(e) => setKode(e.target.value)}
            placeholder="IF25-22014"
          />
          {galat.kode && <p role="alert">{galat.kode}</p>}
        </div>
        <div>
          <label htmlFor="nama">Nama</label>
          <input
            id="nama"
            value={nama}
            onChange={(e) => setNama(e.target.value)}
            placeholder="Pengembangan Aplikasi Web"
          />
          {galat.nama && <p role="alert">{galat.nama}</p>}
        </div>
        <div>
          <label htmlFor="sks">SKS</label>
          <input
            id="sks"
            type="number"
            value={sks}
            onChange={(e) => setSks(e.target.value)}
          />
          {galat.sks && <p role="alert">{galat.sks}</p>}
        </div>
        {galat.umum && <p role="alert">{galat.umum}</p>}
        {pesan && <p>{pesan}</p>}
        <button type="submit">Simpan</button>
      </form>
    </main>
  );
}
