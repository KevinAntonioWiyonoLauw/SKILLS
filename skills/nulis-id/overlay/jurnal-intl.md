# Overlay: Jurnal Internasional

Bila naskah ditulis dalam bahasa Inggris untuk venue internasional, aturan
bahasa **beralih ke `references/en/`**. Overlay ini mengatur struktur dan
standar venue, bukan bahasa.

## Struktur IMRaD

```
Title
Abstract (150–250 words, unstructured or structured per venue)
Keywords (4–6)
1. Introduction
2. Related Work / Background        ← sering menyatu ke Introduction
3. Method / Methodology
4. Results
5. Discussion
6. Conclusion
References
Appendix / Supplementary
```

Catatan penting: **Results dan Discussion dipisah** di mayoritas venue
internasional, berbeda dari jurnal SINTA. Menggabungkannya bisa langsung
ditolak editor.

## Introduction: struktur empat gerakan

Pola yang diakui luas (Swales, CARS):

```
1. Establish territory   — apa yang sudah diketahui bidang ini, dengan sitasi
2. Establish niche       — apa yang belum, kontradiktif, atau terbatas
3. Occupy the niche      — apa yang paper ini lakukan
4. Announce findings     — temuan utama dalam satu-dua kalimat
```

Paragraf terakhir Introduction sebaiknya memuat **kontribusi eksplisit**:

```
This paper makes three contributions. First, we provide the first
direct comparison of local and distributed caching under identical
load. Second, we quantify the write-path penalty that prior work
reported only qualitatively. Third, we identify the read-write ratio
at which the advantage disappears.
```

## Method: reproducibility standard

Venue kuat menuntut lebih dari yang lazim di Indonesia:

- Versi persis setiap perangkat lunak (termasuk versi pustaka)
- Hyperparameter lengkap, bukan hanya yang penting
- Seed/random state
- Perangkat keras: CPU/GPU model, RAM, jaringan
- Waktu eksekusi dan jumlah ulangan
- Kode tersedia (repositori dengan DOI/arsip)
- Detail statistik: uji, alpha, koreksi, effect size

```
We ran 30 repetitions per configuration on 3 nodes, each with 4 vCPUs
(Intel Xeon E5-2680 v4) and 8 GB RAM, connected by 1 Gbps. Software:
Ubuntu 22.04.3, Docker 24.0.7, Redis 7.2.3, Python 3.11.6. Random
seeds are fixed at 42. Code and raw traces: https://doi.org/10.5281/…
```

## Results: angka dulu, kalimat kemudian

```
✗ The proposed approach performed very well across all tested
  configurations, demonstrating its effectiveness.

✓ p95 latency fell from 412 ms to 138 ms (−66.5%) while error rate
  dropped from 2.4% to 0.7% (Table 3). The write path, however,
  slowed by 18 ms (+9%), visible only at read-write ratios below 60:40.
```

Aturan: setiap paragraf Results menyebut minimal satu angka dan merujuk
minimal satu tabel/gambar.

## Discussion: empat lapis

```
1. Restate the finding        — what we found, one sentence
2. Explain the mechanism      — why it happens
3. Confront the literature    — agree/disagree with whom, and why
4. Bound the claim            — where it does not hold
```

Lapis ketiga yang paling sering hilang di naskah dari penulis Indonesia.
Tanpa itu, Discussion hanya ringkasan Results dengan kata lain.

## Batas klaim — kosakata yang harus dipakai

| Jangan | Pakai |
|---|---|
| proves | suggests, supports, is consistent with |
| demonstrates that X causes Y | is associated with, correlates with |
| always / never | in all tested configurations / not observed |
| state-of-the-art | exceeds <named baseline> by <amount> |
| novel | (sebutkan apa yang belum diukur) |
| significant | significant (p = …) atau substantial (dengan angka) |
| generalises to | may extend to, but not tested |

## Abstract

Satu paragraf, tanpa sitasi, tanpa rujukan tabel. Harus memuat angka.
Untuk venue dengan structured abstract (Background/Methods/Results/
Conclusions), ikuti labelnya.

## Referensi

- 40–70 entri untuk artikel penuh
- Minimal 70% dari 5 tahun terakhir untuk bidang cepat berubah
- Sitasi ke venue bereputasi; hindari semata-mata arXiv tanpa terbitan
- Gaya sesuai venue (IEEE, ACM, Elsevier, Springer, APA, dsb.)
- Gunakan manajer referensi (Zotero, Mendeley) — daftar manual selalu
  menghasilkan ketidakcocokan

## Supplementary material

Venue kuat mengharapkan:

- Kode sumber (lisensi jelas)
- Dataset atau skrip pembangkit
- Tabel hasil lengkap (yang tidak muat di badan)
- Prosedur tambahan, derivasi, bukti

Rujuk di badan: `(see Supplementary Table S3)`.

## Penolakan paling umum di venue internasional

| Alasan | Perbaikan |
|---|---|
| Kontribusi tidak jelas | Nyatakan di akhir Introduction. |
| Baseline lemah | Bandingkan dengan metode terbaru, bukan yang mudah. |
| Tidak ada perbandingan statistik | Uji + effect size + CI. |
| Klaim melebihi data | Batasi; sebut kondisi. |
| Tidak dapat direplikasi | Lengkapi Method. |
| Terbatas pada satu kasus | Sebut sebagai batas, atau tambah kasus. |
| Bahasa tidak dapat dipahami | Ini penyebab penolakan desk-reject paling sering. |
| Tidak mengikuti format venue | Desk-reject tanpa review. |

## Alur kerja bilingual

Bila naskah berasal dari bahasa Indonesia:

1. Kunci isi dan angka dalam versi Indonesia dulu.
2. Terjemahkan struktur, bukan kalimat — tulis ulang per bagian.
3. Jalankan `specificity_gate.py` pada versi Inggris: klaim dan angka
   harus tetap membawa rujukan.
4. Periksa format angka beralih ke konvensi Inggris (`0.95`, `12,500`).
5. Bandingkan angka versi ID dan EN satu per satu — ini sumber
   ketidakcocokan paling sering.

```bash
python scripts/specificity_gate.py paper_en.md --explain
```

Gerbang klaim bekerja sebagian pada teks Inggris (lihat
`references/en/README.md` untuk batasannya). Untuk pemeriksaan bahasa
Inggris menyeluruh, gunakan alat khusus bahasa Inggris — `lint_id.py`
tidak dirancang untuk itu.

## Sebelum submit

- [ ] Sesuai template venue (LaTeX atau Word)
- [ ] Batas halaman / kata
- [ ] Anonimisasi bila *double-blind*
- [ ] Semua gambar vektor atau ≥ 300 dpi
- [ ] Statistik lengkap: uji, alpha, effect size, CI
- [ ] Kode dan data tersedia, atau alasan eksplisit
- [ ] Pernyataan etik, konflik kepentingan, dana
- [ ] Cover letter menyebut kontribusi dalam tiga kalimat
- [ ] Penulis dan afiliasi sesuai, dengan ORCID bila diminta