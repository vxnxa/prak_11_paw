// Komponen kartu mata kuliah (P7 Tingkat 1).
import styles from "./kartu.module.css";

export default function KartuMatkul({ kode, nama, sks, diambil, disabledAmbil, onAmbil }) {
  return (
    <article className={styles.kartu}>
      <h2>{nama}</h2>
      <p>{kode}</p>
      <p>{sks} SKS</p>
      <button type="button" onClick={onAmbil} disabled={disabledAmbil}>
        {diambil ? "Batal ambil" : "Ambil mata kuliah"}
      </button>
    </article>
  );
}
