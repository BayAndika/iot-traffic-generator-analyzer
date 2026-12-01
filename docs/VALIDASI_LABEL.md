# Validasi Label Dataset

**Dataset:** data/traffic_dataset.csv (6462 baris)
**Pemilik:** Bayu Andika Wibisono
**Pemeriksa kedua:** ____ (belum ada. Isi dengan nama anggota yang benar-benar memeriksa)

## 1. Pemeriksaan otomatis

- Perintah: `python3 scripts/validate_dataset.py data/traffic_dataset.csv`
- Hasil: LULUS
- Tanggal: 06 November 2026

## 2. Distribusi label

| Skenario | Normal | Anomali | Keterangan |
|---|---|---|---|
| S1_normal | 1079 | 0 | Semua normal (sesuai rancangan) |
| S2_connburst | 971 | 108 | 12 jendela burst × 3 protokol × 3 run |
| S3_pubreq | 971 | 108 | Sama seperti S2 |
| S4_subpoll | 1000 | 72 | 12 jendela × 2 protokol (MQTT, CoAP) × 3 run. HTTP tidak dijalankan sebagai S4 |
| S5_topic | 969 | 108 | Sama seperti S2 |
| S6_campuran | 642 | 434 | Dua fase 120 detik per protokol per run. Jumlah 434 (bukan 432) karena pembulatan batas jendela 5 detik |
| **Total** | **5632** | **830** | **6462** |

Jumlah dihitung ulang: normal 5632 dan anomali 830, total 6462.

## 3. Parameter utama per skenario (MQTT, rata-rata per label)

| Skenario | Parameter utama | Normal | Anomali | Keterangan |
|---|---|---|---|---|
| S2_connburst | connection_rate | 0,194 | 18,106 | Terlihat |
| S3_pubreq | frekuensi_request | 0,222 | 2,000 | Terlihat |
| S4_subpoll | subscribe_observe | 0,111 | 9,000 | Terlihat |
| S5_topic | topic_resource_unik | 1,096 | 10,139 | Terlihat |
| S6_campuran | connection_rate dan frekuensi_request | 0,473 dan 0,229 | 9,172 dan 1,152 | Terlihat |

Catatan:
- S3 `topic_resource_unik` naik kecil (1,01 ke 1,94) karena topik `sensor/anomali/suhu` ikut dipublish.
- Normal S4 sedikit di atas nol karena SUBSCRIBE awal dari ESP#1 saat reconnect.

## 4. Pemeriksaan label terhadap jadwal

- Mode: semua baris (`python3 scripts/cek_label.py all`)
- Total diperiksa: 6462
- Cocok: 6462
- Tidak cocok: 0
- Tanggal pemeriksaan: 06 November 2026

Aturan: jendela dianggap anomali jika awal jendela berada di dalam [mulai, selesai) untuk run dan protokol yang sama, dari `metadata/anomali_interval.csv`.

Pemeriksaan tambahan:
- Sampel acak 50 baris (seed 7): 50 cocok, 0 tidak cocok.
- Sampel anomali 20 baris (seed 9): 20 cocok, 0 tidak cocok.

Catatan: pemeriksaan awal dengan 20 sampel acak hanya memuat dua baris anomali. Karena itu pemeriksaan dilakukan pada seluruh baris, tidak hanya sampel.

## 5. Kesimpulan

- Status: lulus (pemeriksaan otomatis dan pemeriksaan jadwal).
- Keterbatasan:
  - CoAP tidak memiliki durasi sesi (UDP), sehingga `durasi_sesi_rata` kosong untuk CoAP.
  - Dataset sintetis dari generator di jaringan uji, bukan data serangan nyata.
  - Normal S4 sedikit di atas nol karena SUBSCRIBE awal dari ESP#1.
  - Baris HTTP S4 berlabel normal berasal dari traffic normal ESP#3, bukan burst.
  - Label mengikuti jadwal dari log generator. Keakuratan label bergantung pada waktu yang dicatat generator. Selisih jam dapat menggeser label sekitar satu jendela di tepi burst.
  - Ambang "terlihat" menggunakan rasio 2 kali baseline, sesuai keputusan tim.

## 6. Tanda tangan

- Pemeriksa 1 (Bayu): 06 November 2026
- Pemeriksa 2 (anggota lain): ____ (belum). Tanggal: ____