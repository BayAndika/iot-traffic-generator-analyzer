# Uji Batas Pembacaan

**Pemilik:** Bayu Andika Wibisono (Network Capture & Dataset Engineer)
**Permintaan:** dosen pembimbing (Ayu Rosyida Zain S.ST., M.T.)
**Status dokumen:** Bagian 1 sampai 4 dikerjakan. Persetujuan tertulis spesifik belum ada (lihat 1.5).
**Terakhir diperbarui:** 21 November 2026

> Angka pada dokumen ini diverifikasi ulang dari file `docs/titik_kritis_loo.csv`, `docs/uji/analisis_per_run.csv`, dan catatan run. Angka yang tidak bisa dicek ulang diberi tanda.

---

## Bagian 1: Titik kritis dan ambang

### 1.1 Metode

- Data: `data/traffic_dataset.csv` (6462 jendela 5 detik, 3 protokol, skenario S1 sampai S6).
- Evaluasi per skenario sasaran:
  - `connection_rate` untuk S2 (burst koneksi)
  - `frekuensi_request` untuk S3 (publish berulang)
  - `subscribe_observe` untuk S4 (subscribe dan observe)
  - `topic_resource_unik` untuk S5 (topik tidak wajar)
- Positif: jendela anomali skenario sasaran. Negatif: jendela normal skenario sasaran dan jendela normal S1.
- Ambang: k kali baseline, dengan k dari 1,00 sampai 20.
- Baseline dengan leave-one-out pada tiga run S1. Setiap lipatan menilai satu run, dengan baseline dari dua run lainnya. Contoh terverifikasi: baseline MQTT `connection_rate` untuk lipatan run1 = rata-rata run2b (0,0033) dan run3 (0,0017) = 0,0025, sesuai `titik_kritis_loo.csv`.
- Rentang k "baik": Youden (TPR − FPR) dalam 0,01 dari maksimum lipatan. Rentang dihitung ulang dari csv dan sesuai dengan `titik_kritis_loo.txt`.
- Skrip: `scripts/titik_kritis_loo.py`. Hasil final: `docs/titik_kritis_loo.csv` dan `docs/titik_kritis_loo.txt`.
- Versi awal (satu baseline, dan kriteria awal yang menilai semua anomali) ada di `docs/titik_kritis_arsip/`. Tidak dipakai untuk keputusan.

### 1.2 Hasil

Rentang k baik sama di ketiga lipatan untuk setiap kombinasi di bawah ini.

| Parameter | Protokol | Rentang k baik (3 lipatan) | 2× masuk di ketiga lipatan? | Keputusan ambang |
|---|---|---|---|---|
| connection_rate | MQTT | 1,00 sampai 20 | Ya | Ada atau tidak ada koneksi baru (lihat 1.3) |
| connection_rate | CoAP | 1,00 sampai 20 | Ya | Ada atau tidak ada koneksi baru (lihat 1.3) |
| connection_rate | HTTP | 1,05 sampai 20 | Ya | 2× |
| frekuensi_request | MQTT | 1,05 sampai 2,00 | Ya (di batas atas) | 2×, dicatat sebagai batas |
| frekuensi_request | CoAP | 1,00 sampai 3,75 | Ya | 2× |
| frekuensi_request | HTTP | 1,05 sampai 4,00 | Ya | 2× |
| topic_resource_unik | MQTT | 1,00 sampai 2,75 | Ya | 2× |
| topic_resource_unik | CoAP | 1,00 sampai 1,75 | **Tidak** (2× di luar rentang di ketiga lipatan) | 1,5 |
| topic_resource_unik | HTTP | 1,00 sampai 3,75 | Ya | 2× |
| subscribe_observe | MQTT | 1,00 sampai 20 | Tidak relevan | Ada atau tidak ada SUBSCRIBE |
| subscribe_observe | CoAP | 1,00 sampai 20 | Tidak relevan | Ada atau tidak ada observe |
| interval_std | semua | tidak diuji | - | Dikeluarkan (TPR nol di semua k) |

### 1.3 Penjelasan keputusan

- **2× stabil untuk `frekuensi_request` ketiga protokol dan `topic_resource_unik` MQTT dan HTTP.** Untuk `frekuensi_request` MQTT, batas atas rentang tepat 2,00. Normal bisa mencapai 2 publish per jendela (0,4 per detik), yaitu dua kali baseline 0,2. Ambang ini berada di tepi perilaku normal.
- **2× tidak cocok untuk `topic_resource_unik` CoAP.** Rentang baiknya 1,00 sampai 1,75 di ketiga lipatan. Diambil 1,5.
- **`connection_rate` MQTT dan CoAP tidak memakai ambang relatif.** Baseline normal sekitar 0,0017 sampai 0,0033 koneksi per detik (sekitar satu koneksi per run; baseline rata-rata dari `BASELINE_S1.csv` 0,0028). Ambang `k × baseline` hampir nol, sehingga rentang "1 sampai 20" tidak berarti bukti 2×. Keputusan: jendela dinyatakan anomali jika ada koneksi baru di dalamnya.
- **`subscribe_observe` tidak memakai ambang relatif.** Baseline MQTT sekitar 0,004 sampai 0,008, dan CoAP nol. Keputusan: ada atau tidak ada SUBSCRIBE (MQTT) atau observe (CoAP).
- **`interval_std` dikeluarkan.** TPR nol di semua k untuk semua protokol.

### 1.4 Batasan

- Skenario sasaran hanya tiga run per protokol, sehingga estimasi FPR kasar.
- Baseline dari tiga run S1. Leave-one-out menunjukkan stabilitas terhadap pemilihan baseline, bukan validasi pada data baru.
- Jendela yang dinilai sama dengan jendela yang dipakai memilih k. Hasilnya bisa optimistis.
- Kriteria "baik" (Youden dalam 0,01 dari maksimum) adalah pilihan tim.
- Aturan MQTT "ada koneksi baru" sensitif terhadap satu koneksi normal (lihat 2.4).

### 1.5 Persetujuan

- Aslan: membalas "mengikuti saja" melalui ____ pada tanggal ____. Bukti: ____. Persetujuan tertulis spesifik (menyebut angka ambang): **belum ada**.
- Dosen: membalas "mengikuti saja" melalui ____ pada tanggal ____. Bukti: ____. Persetujuan tertulis spesifik: **belum ada**.

### 1.6 Revisi metode FPR

Tanggal revisi: ____.

Hasil awal `analisis_membaca.py` menghitung FPR per run. Untuk MQTT, setiap run hanya memiliki 3 sampai 4 jendela normal, sehingga FPR per run tidak stabil (0 atau 1). Hasil awal ini disimpan di `docs/uji/analisis_per_run.csv`.

Revisi: FPR MQTT dihitung dari seluruh jendela normal MQTT pada data uji, sebagai proporsi. Aturan ambang tidak diubah. Revisi dilakukan setelah melihat hasil awal per run, dan dicatat di sini agar tercatat.

---

## Bagian 2: Burst bertahap (MQTT)

### 2.1 Kriteria

Kriteria yang diusulkan dan dikirim ke dosen dan Aslan:
- Terbaca: TPR ≥ 80%
- Batas: 20% < TPR < 80%
- Luput: TPR ≤ 20%

Persetujuan: "mengikuti saja" (lihat 1.5). Persetujuan tertulis spesifik: belum ada.

### 2.2 Data

Sembilan run burst MQTT, masing-masing 60 detik, di dalam capture 600 detik. Setiap burst dimulai setelah tunda 240 detik.

| Sesi | Rate (aksi/detik) | Run | SYN ke port 1883 (terverifikasi) | Aksi di log |
|---|---|---|---|---|
| A | 3 | uji_S2_rate3_run1b, run2, run3 | 180, 180, 180 | 180, 180, 180 |
| B | 5 | uji_S2_rate5_run1, run2, run3 | 298, 299, 298 | 298, 299, 298 |
| C | 10 | uji_S2_rate10_run1, run2, run3 | 593, 594, 592 | 593, 594, 592 |

Run yang dibatalkan: `uji_S2_rate3_run1`. Jam Pi belum sinkron saat itu. Dipindah ke `pcap/batal/` dan tidak dipakai.

### 2.3 Hasil

| Rate (aksi/detik) | Jendela anomali MQTT | TPR per run (3 run) | Status |
|---|---|---|---|
| 3 | 35 | 1,0 / 1,0 / 1,0 | terbaca |
| 5 | 36 | 1,0 / 1,0 / 1,0 | terbaca |
| 10 | 35 | 1,0 / 1,0 / 1,0 | terbaca |

Jumlah jendela anomali total 106 (35 + 36 + 35). Jumlah ini sesuai dengan yang tercatat di keluaran `analisis_membaca.py`.

FPR keseluruhan MQTT (seluruh 242 jendela normal MQTT pada data uji): **0,07** (17 jendela dari 242; 17/242 = 0,070). FPR ini tidak dihitung per rate.

### 2.4 Pembacaan dan keterbatasan desain

- Semua rate terbaca dengan TPR 1,0. Burst 3 aksi/detik atau lebih selalu menghasilkan koneksi yang terbaca oleh aturan "ada koneksi baru".
- **Batas bawah belum diukur.** Satu jendela 5 detik pada rate 3 berisi sekitar 15 koneksi, jauh di atas satu koneksi. Uji ini tidak bisa menunjukkan pada rate berapa burst berhenti terbaca. Untuk itu diperlukan rate lebih kecil, misalnya 0,2 dan 0,5 aksi/detik, dengan keputusan tim.
- FPR 0,07 terjadi karena koneksi kecil dari ESP (misalnya saat reconnect) juga dibaca anomali oleh aturan ini. Itu harga dari aturan "ada koneksi baru".
- Satu jendela di tepi awal burst per run berlabel normal, karena selisih jam Pi dan laptop serta pembulatan 5 detik. Tidak diperbaiki, dicatat sebagai batasan.
- Angka TPR 0,972 pada k = 2 di `titik_kritis_loo.csv` menggunakan aturan ambang 2× baseline, bukan aturan "ada koneksi baru". Angka itu bukan hasil Bagian 2 dan tidak dibandingkan langsung dengan tabel 2.3.

### 2.5 Catatan run

- `uji_S2_rate5_run2`: waktu mulai dan selesai yang tampil di layar Pi terbawa dari run1, karena variabel shell belum diperbarui. Waktu sebenarnya diambil dari PCAP. Data tidak terpengaruh.
- Jumlah SYN di bawah target (298 sampai 299 dari 300, 592 sampai 594 dari 600) wajar, karena jadwal per aksi tidak presisi.

---

## Bagian 3: Potensi error

| Uji | Hasil | Status |
|---|---|---|
| E1: ESP#1 mati 60 detik | Jeda 64,5 detik. CoAP dan HTTP tetap berjalan | Berhasil |
| E2: broker Mosquitto restart | Putus 181 detik, reconnect 186 detik, jeda publish 8,1 detik | Berhasil |
| E3: packet loss 2% | Tidak dikerjakan | Rencana lanjutan |
| E4: kapasitas tcpdump | Tidak dikerjakan | Rencana lanjutan |

### 3.1 E1: ESP#1 mati 60 detik

- Run: `uji_err_E1_run1b`. Run pertama (`uji_err_E1_run1`) dibatalkan karena ESP#1 belum mengirim sebelum sekitar 300 detik. Dipindah ke `pcap/batal/`.
- Paket ESP#1 pada run valid: 192. Paket pertama ESP#1 pada 1,5 detik sejak awal capture.
- Jeda ESP#1: **64,5 detik, dari detik 194,3 sampai 258,8 relatif terhadap awal capture** (selisih 258,8 − 194,3 = 64,5, terverifikasi).
- Protokol lain: ESP#2 (CoAP) mengirim 13 paket di jendela jeda (total 118). ESP#3 (HTTP) mengirim 88 paket di jendela jeda (total 769). Gangguan tidak memengaruhi keduanya.
- Waktu cabut dan pasang dari catatan lapangan: ____. Jeda dari PCAP di atas bisa dibandingkan dengan waktu ini.

### 3.2 E2: broker restart

- Run: `uji_err_E2_run1`.
- Waktu restart yang dicatat: 17:53:26 WIB, yaitu **191 detik** sejak awal capture (17:50:14,97 WIB; selisih terverifikasi 191,03 detik).
- Penutupan koneksi oleh broker terlihat di PCAP pada detik 181,0 (FIN+ACK) dan 181,1 (RST+ACK). Ada selisih 10 detik dengan waktu restart yang dicatat. Penyebab belum dipastikan. Kemungkinan karena waktu dicatat setelah perintah selesai.
- CONNACK baru dari broker pada detik 186,1 (5,1 detik setelah penutupan). Jeda publish ESP#1: 8,1 detik (178,0 sampai 186,1).
- Ada CONNECT sesi awal pada detik 124,6, dan satu FIN+ACK dari broker pada detik 144,1 yang belum dijelaskan (lihat catatan terbuka di `SETUP_LOG.md`).

Kriteria E2 terpenuhi: ada penutupan dari broker, lalu CONNECT dan CONNACK baru, dan publish berlanjut.

---

## Bagian 4: Kesimpulan

1. **Ambang per parameter:** 2× stabil untuk `frekuensi_request` (ketiga protokol) dan `topic_resource_unik` (MQTT dan HTTP). `topic_resource_unik` CoAP menggunakan 1,5. `connection_rate` MQTT dan CoAP menggunakan aturan ada atau tidak ada koneksi baru. `subscribe_observe` menggunakan aturan ada atau tidak ada kejadian. `interval_std` dikeluarkan.
2. **Pembacaan burst MQTT:** terbaca pada rate 3, 5, dan 10 aksi/detik (TPR 1,0 di semua sembilan run). Kesimpulan "terbaca" hanya berlaku untuk rate yang diuji. Batas bawah belum diukur.
3. **FPR MQTT keseluruhan:** 0,07, karena koneksi kecil dari ESP ikut dibaca anomali oleh aturan "ada koneksi baru".
4. **Gangguan:** ESP#1 mati dan broker restart dapat dideteksi dari PCAP. Gangguan ESP#1 tidak memengaruhi CoAP dan HTTP. ESP#1 reconnect 8,1 detik setelah restart broker.
5. **Yang belum dikerjakan:** E3, E4, dan uji rate rendah untuk batas bawah (lihat 2.4). Jika dilakukan, perlu keputusan tim dan run baru dengan prefix `uji_*`.
6. **Batasan umum:** data sintetis dari generator di jaringan uji. Baseline dari tiga run. Evaluasi pada data yang sama dengan pemilihan k. Jam Pi dan laptop tidak sinkron penuh, sehingga label burst bisa bergeser sekitar satu jendela di tepi.