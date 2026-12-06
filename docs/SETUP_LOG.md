# Setup Log

**Proyek:** IoT Traffic Generator dan Analyzer
**Peran:** Network Capture dan Dataset Engineer
**Pemilik catatan:** Bayu Andika Wibisono
**Terakhir diperbarui:** 1 Desember 2026

Nilai yang belum diketahui ditulis `____`. Jangan diisi dengan perkiraan. Setiap perubahan konfigurasi dicatat dengan tanggal dan alasannya.

---

## 1. Perangkat

| Item | Nilai | Cara cek |
|---|---|---|
| Model Raspberry Pi | Raspberry Pi 3 Model B | `cat /proc/device-tree/model` |
| Hostname Pi | ragoon-broker | `hostname` |
| User Pi | ragoon | - |
| OS Pi | Debian GNU/Linux 13 (trixie), versi 13.7 | `cat /etc/os-release` |
| Kernel Pi | 6.18.50+rpt-rpi-v8 | `uname -r` |
| IP Pi | 192.168.10.199 | `hostname -I` |
| Mosquitto | 2.0.21 | `mosquitto -h` |
| tcpdump (Pi) | 4.99.5 (libpcap 1.10.5, OpenSSL 3.5.7) | `tcpdump --version` |
| MikroTik | hAP ac lite, switch1 (Atheros 8227) | `/system resource print` |
| RouterOS | 7.16.2 | `/system resource print` |

## 2. Laptop dan WSL

| Item | Nilai | Cara cek |
|---|---|---|
| Windows | 10 (21H2, build 19044) | `winver` |
| WSL | versi 2, Ubuntu 22.04 | `wsl -l -v` |
| Zeek | 9.0.0 | `zeek --version` |
| Wireshark | 4.6.9 | Help, About |
| Npcap | ____ | Wireshark, Help, About, Folders |
| Python WSL (venv-proyek) | ____ (target 3.12) | `python3 --version` |
| Python Windows (generator) | ____ | `python --version` |
| Git | 2.34.1 | `git --version` |
| tshark | dipasang di WSL untuk menghitung retransmisi | `tshark --version` |
| Interface laptop ke ether3 | Ethernet (Realtek GbE) | Wireshark, Capture, Options |

## 3. Jaringan

| Item | Nilai |
|---|---|
| Subnet Pi | 192.168.10.0/24 |
| Subnet laptop | 192.168.11.x |
| Subnet ESP | 192.168.12.x |
| Subnet di proposal | 192.168.1.0/24 (belum diselaraskan) |
| Gateway laptop | 192.168.11.1 (MikroTik) |

Pi, laptop, dan ESP berada di subnet berbeda. Trafik antar subnet dirutekan MikroTik. Identifikasi perangkat memakai MAC address, karena IP dari DHCP bisa berubah.

### Identitas perangkat

| IP | MAC | Host | Identitas | Status lease | Cara konfirmasi |
|---|---|---|---|---|---|
| 192.168.12.234 | E0:8C:FE:5D:03:68 | esp32-5D0368 | ESP#1, MQTT, topik `sensor/node1/fc28` | bound, static | Lease static, publish berkala terlihat |
| 192.168.12.233 | E0:8C:FE:5C:95:48 | esp32-5C9548 | ESP#3, HTTP, `node_02_http` | bound, static | Lease static, POST ke port 80 dengan respons 200 |
| 192.168.12.236 | E0:8C:FE:5C:75:00 | esp32-5C7500 | ESP#2, CoAP, `node_03_coap` | bound, static | Lease static, PUT ke UDP 5683 dengan respons 2.04 |
| 192.168.11.253 | 08:97:98:7E:AF:CA | NITRO-5 | Laptop, generator anomali | - | `ipconfig /all` dan lease MikroTik |
| 192.168.12.242 | ____ | ____ | Dugaan ESP#3 lama, tidak dipakai sekarang | ____ | Belum dikonfirmasi |
| 192.168.12.251 | ____ | ____ | Dugaan laptop sesi lama | ____ | Belum dikonfirmasi |
| 192.168.12.238 | ____ | ____ | Dugaan laptop sesi lama | ____ | Belum dikonfirmasi |
| 192.168.11.254 dan 192.168.12.254 | B8:27:EB:CB:6A:9C dan B8:27:EB:9E:3F:C9 | ragoon-broker | Lease waiting dari interface Pi yang tidak aktif | waiting | Belum dihapus. Cek dulu sebelum dihapus |

Catatan:
- IP laptop berubah antar sesi (.252, .253). IP HTTP pernah `.242`, sekarang `.233`.
- Kolom LAST-SEEN di MikroTik tidak dipakai untuk menilai aktivitas. Yang dipakai adalah status lease dan trafik di Pi.
- Trafik anomali berasal dari laptop, trafik normal dari ESP. Sumber ini dicatat di `anomali_log.csv`.

## 4. Layanan di Raspberry Pi

| Layanan | Port | Status | Keterangan |
|---|---|---|---|
| Mosquitto | TCP 1883 | Aktif, PID 1301 (systemd) | `allow_anonymous true`, hanya untuk jaringan uji |
| Server CoAP | UDP dan TCP 5683 | Aktif di tmux `coap`, PID 4538 | Listener TCP 5683 kemungkinan dari library |
| Server HTTP | TCP 80 | Aktif di tmux `http`, PID 4585 | Dijalankan dengan sudo dan Python dari venv |

Respons yang sudah diuji:
- CoAP PUT `/motion`: sekarang 2.04 Changed (kode 68), payload `OK`. Sebelumnya 4.05 karena server belum benar.
- HTTP POST `/api/sensor/http`: 200 OK dengan payload `{"status":"ok"}`. Sebelumnya 404.

Catatan operasional:
- Masuk ke tmux: `tmux attach -t coap` atau `tmux attach -t http`. Keluar tanpa mematikan server: Ctrl+B lalu D.
- Sebelum run, cek: `tmux ls` dan `sudo ss -tulnp | grep -E '1883|5683|:80 '`.
- Uji lokal memakai `127.0.0.1`, karena `localhost` di-resolve ke IPv6 sedangkan server berjalan di IPv4.
- `apt install` di Pi belum bisa dipakai karena DNS. Ping ke 8.8.8.8 berhasil, tapi nama domain gagal. Penyebabnya: "Allow Remote Requests" di `/ip dns` MikroTik belum aktif.

## 5. Konfigurasi

**Mosquitto** (`/etc/mosquitto/conf.d/lab.conf`):
```
listener 1883 0.0.0.0
allow_anonymous true
```

**Sudoers** (`/etc/sudoers.d/tcpdump`):
```
ragoon ALL=(root) NOPASSWD: /usr/sbin/tcpdump
```

**Port mirror MikroTik:**
- Switch: switch1 (Atheros 8227)
- Source: ether2 (Raspberry Pi)
- Target: ether3 (laptop)
- Arah mirror (ingress, egress, atau keduanya): ____ (belum dibaca dari GUI)

Capture di Pi tidak bisa membuktikan arah mirror, karena Pi merekam eth0-nya sendiri. Arah hanya bisa dibaca dari GUI MikroTik atau dari capture di ether3.

Hasil pengecekan:
- 29 Oktober 2026: filter `ip.addr == 192.168.12.234 && tcp.port == 1883` di laptop menampilkan publish dan keep-alive ESP. Lulus.
- 29 Oktober 2026: pengecekan duplikasi 60 detik. Pi 38 captured, 40 received, 0 dropped. Wireshark ether3 untuk filter ESP#1: 138 paket dalam 200,7 detik. Rasio sekitar 1,1. Lulus, tidak ada duplikasi.
- Wireshark ether3 tanpa filter menangkap 28.666 paket dalam 206,9 detik. Belum dijelaskan.

Filter capture:
- Dipakai untuk S1 sampai S6 dan uji: `tcp port 1883 or udp port 5683 or tcp port 80`
- Fallback MQTT saja (tidak dipakai di dataset): `tcp port 1883`

Ruang disk Pi: 104 GB tersedia (29 Oktober 2026), cukup untuk semua run.

Waktu Pi: pada 21 November 2026 jam Pi sempat berbeda sekitar 10 hari dari laptop. Pi disinkronkan dengan NTP. Sebelum setiap run, jam Pi dan laptop dicek.

Generator anomali (laptop, Windows):
- Skrip: `anomali.py` di `C:\PBL\iot-traffic`, dijalankan dari venv Windows.
- Pemakaian: `python anomali.py <mqtt|http|coap> <burst|publish|subscribe|topic> <durasi> --rate N --tunda N --run <run_id> --log anomali_log.csv`
- Skrip menolak tujuan di luar 192.168.10.0/24.
- Setiap eksekusi menambah satu baris ke `anomali_log.csv`.
- Dependensi: `paho-mqtt` dan `requests` harus terpasang di venv Windows. Sebelum 21 November 2026, `paho` belum terpasang, sehingga pilot awal gagal dengan galat.

## 6. Keputusan

**Dataset dan run resmi**
- Capture resmi dilakukan dengan tcpdump di Pi, disimpan sebagai PCAP.
- Remote capture RPCAP tidak dipakai karena Pi tidak menjalankan rpcapd.
- Zeek dijalankan offline di WSL, bukan di Pi.
- Dataset final memakai tiga protokol (tiga port) untuk S1 sampai S6.
- Durasi nominal 600 detik. Durasi nyata sedikit lebih panjang (611 sampai 653 detik) karena jeda perintah.
- Pemetaan skenario sesuai Rencana Pengujian di proposal:
  - S1: traffic normal
  - S2: connection burst
  - S3: publish atau request abnormal
  - S4: subscribe, observe, atau polling abnormal
  - S5: topic, resource, atau endpoint abnormal
  - S6: campuran
- Parameter yang dijalankan (disetujui, lihat ruang lingkup di bawah):
  - S2 burst: 20 aksi per detik, 60 detik, tunda 240 detik, MQTT, HTTP, CoAP
  - S3 publish: 2 aksi per detik, 60 detik, tunda 240 detik, MQTT, HTTP, CoAP
  - S4 subscribe: 2 aksi per detik, 60 detik, tunda 240 detik, MQTT dan CoAP (HTTP tidak dijalankan)
  - S5 topic: 2 aksi per detik, 60 detik, tunda 240 detik, MQTT, HTTP, CoAP
  - S6 campuran: burst 20 aksi per detik selama 120 detik (detik 120 sampai 240), lalu publish 2 aksi per detik selama 120 detik (detik 360 sampai 480), per protokol
- Persetujuan parameter oleh koordinator proyek (Aslan Hakeem) dan dosen pembimbing pada ____ (bentuk persetujuan: ____).
- Pilot 2 menit tidak dihitung sebagai run dan tidak masuk dataset.
- Run dianggap valid jika hash Pi dan WSL sama, ketiga protokol punya paket, dan dropped by kernel nol.
- Run yang gagal tidak dihapus. Dipindah ke folder `batal/` dengan alasan tertulis, atau tetap di `runs.csv` dengan status GAGAL.

**Pelabelan dan ambang**
- S1 seluruhnya normal.
- S2 sampai S5: jendela anomali jika awal jendela berada di dalam jadwal burst, publish, subscribe, atau topic untuk run dan protokol yang sama.
- S6: anomali per bagian sesuai `anomali_interval.csv`.
- Ukuran jendela 5 detik.
- Ambang "terlihat": 2 kali baseline S1.

**Titik kritis dan ambang (permintaan dosen pembimbing)**
- Ruang lingkup yang disetujui dosen pembimbing pada ____: penentuan titik kritis dan ambang per parameter. Uji burst bertahap dan uji error dikerjakan sebagai pengujian tambahan.
- Metode: titik kritis dihitung dengan leave-one-out pada tiga run S1. Setiap run dinilai dengan baseline dari dua run lain.
- Rentang k baik: Youden (TPR dikurangi FPR) dalam 0,01 dari maksimum.
- Hasil ada di `docs/titik_kritis_loo.csv` dan `docs/titik_kritis_loo.txt`. Versi awal disimpan di `docs/titik_kritis_arsip/`.
- Keputusan ambang per parameter:
  - frekuensi_request (MQTT, CoAP, HTTP): 2 kali baseline. Untuk MQTT, rentang baik berhenti tepat di 2,00.
  - topic_resource_unik (MQTT, HTTP): 2 kali baseline.
  - topic_resource_unik (CoAP): 1,5 kali baseline. Rentang baik CoAP 1,00 sampai 1,75.
  - connection_rate (HTTP): 2 kali baseline.
  - connection_rate (MQTT, CoAP): ada atau tidak ada koneksi baru. Baseline hampir nol.
  - subscribe_observe (MQTT, CoAP): ada atau tidak ada kejadian. Baseline hampir nol.
  - interval_std: dikeluarkan. TPR nol di semua k.

**Pelaporan uji batas (tanggal ____)**
- Hasil uji burst dilaporkan sebagai TPR dan FPR. Kategori terbaca, batas, dan luput tidak digunakan.
- Alasan: pada data uji semua rate menghasilkan TPR 1,0, sehingga kategori tidak menambah informasi. Angka TPR dan FPR tidak berubah.

**Revisi metode FPR (tanggal ____)**
- Hasil awal `analisis_membaca.py` menghitung FPR per run. Untuk MQTT, tiap run hanya punya 3 sampai 4 jendela normal, sehingga FPR per run tidak stabil.
- Revisi: FPR MQTT dihitung dari seluruh jendela normal MQTT di data uji (242 jendela). Hasilnya 0,07 (17 jendela).
- Aturan ambang tidak diubah. Revisi dilakukan setelah melihat hasil awal per run, dan dicatat di sini.
- Hasil awal per run tetap disimpan di `docs/uji/analisis_per_run.csv`.

**Metode retransmisi TCP**
- Dihitung dengan tshark: `tcp.analysis.retransmission`, dipisah per port 1883 (MQTT) dan port 80 (HTTP).
- Skrip Python sebelumnya hanya menghitung arah klien ke server, sehingga salah. Retransmisi dari Pi (misalnya FIN atau SYN-ACK) tidak terhitung. File hasilnya disimpan di `data/performa/arsip/`.
- Hasil untuk S2 run1 (10 retransmisi) cocok dengan Wireshark.
- Persentase dihitung dari retransmisi dibagi jumlah paket TCP per protokol. Angka ini termasuk handshake dan penutupan koneksi, bukan hanya data.
- Hasil ada di `data/performa/retransmisi_final.csv`.

**Metode latency**
- HTTP: waktu dari POST di Pi sampai 200 OK pada koneksi yang sama. Hasil ada di `data/performa/latency_http_per_run.csv`.
- CoAP: waktu dari PUT CON dari ESP#2 sampai ACK 2.04 dengan Message ID sama. Hasil ada di `data/performa/latency_coap_per_run.csv`. Untuk 27 run, jumlah PUT sama dengan jumlah pasangan.
- Kedua latency diukur di sisi server (Pi). Ini waktu pemrosesan server, bukan round trip penuh dari ESP.
- Gunakan median dan p95, bukan rata-rata.
- MQTT: tidak dihitung. Dicek dari PCAP, semua 3597 PUBLISH di S1 sampai S6 memakai QoS 0, sehingga tidak ada PUBACK untuk dipasangkan. Ini dicatat sebagai batasan.

**Deviasi dari proposal**
- S4 tidak menjalankan HTTP polling. HTTP tidak punya mekanisme subscribe, dan polling HTTP tidak dimasukkan ke generator. Dicatat sebagai batasan.
- Latency MQTT tidak dihitung karena QoS 0.
- Packet loss sebenarnya belum diukur. Retransmisi TCP hanya proksi.

**Arsip dan pembagian data**
- Arsip PCAP terenkripsi `pcap_dataset_enkripsi.7z` dibuat dengan 7-Zip (AES, header terenkripsi). Berisi 29 file: 18 PCAP resmi dan 11 PCAP uji.
- Hash isi arsip dibandingkan dengan file asli di `pcap/`: ARSIP SAMA.
- Password dikirim lewat kanal terpisah, tidak ditulis di dokumen atau repositori.
- Arsip log Zeek `zeek_logs.tar.gz` berisi 29 folder run, sesuai daftar PCAP.
- Kedua arsip tidak di-commit ke Git (`.gitignore`: `*.7z` dan `*.tar.gz`).

## 7. Uji coba

| Tanggal | Uji | Hasil |
|---|---|---|
| ____ | Publish Mosquitto dari WSL dan PowerShell, topik `test/capture` | Berhasil |
| ____ | tcpdump `-c 5` port 1883 | 5 paket tertangkap |
| ____ | tcpdump filter gabungan (1883, 5683, 80) | Berhasil setelah perbaikan ketik |
| ____ | SHA-256 Pi dan WSL untuk `uji_coba.pcap` | Cocok |
| ____ | `frame contains "halo"` di Wireshark | Ditemukan pada paket publish |
| 29 Okt 2026 | Respons HTTP (`curl -i -X POST`) | 200 OK |
| 29 Okt 2026 | Respons CoAP lokal (`aiocoap-client` ke 127.0.0.1) | 2.04 Changed, payload `OK` |
| 29 Okt 2026 | Pilot ESP#1, 120 detik, filter `tcp port 1883` | 1 koneksi persisten 115 detik, 24 publish |
| 29 Okt 2026 | Verifikasi mirror dengan trafik ESP#1 | Publish dan keep-alive terlihat di laptop |
| 29 Okt 2026 | Hitung UDP 5683 ESP#2 selama 60 detik (dua arah, `wc -l`) | Hasil 1, tidak valid karena ikut balasan server |
| 29 Okt 2026 | Hitung UDP 5683 ESP#2 selama 120 detik (`src host`) | Tidak ada paket. ESP#2 tidak mengirim |
| 29 Okt 2026 | Lease ESP#2 di MikroTik | Sempat waiting, lalu bound static |
| 29 Okt 2026 | Tiga gerbang tiga protokol | Lulus. ESP#3 165 paket dan ESP#2 25 paket per 120 detik |
| 1 Nov 2026 | Ulang hitung UDP 5683 ESP#2 selama 60 detik | 13 paket. ESP#2 mengirim |
| 1 Nov 2026 | Pilot tiga protokol 120 detik | 430 captured, 0 dropped. MQTT 80, CoAP 48, HTTP 302 paket. Lulus |
| 6 Nov 2026 | Pilot S2 MQTT (`burst 60 --rate 20 --tunda 30`, run `pilot_S2`) | 1192 aksi, 0 galat |
| 6 Nov 2026 | Run resmi S2 sampai S6 (15 run) | Tercatat di `anomali_log.csv` |
| 6 Nov 2026 | Pembersihan log: pilot dipisah, publish S6 run 2 dan 3 dikelompokkan ulang berdasarkan waktu | 51 baris, 15 run. Setiap run S6 berisi 6 baris |
| 6 Nov 2026 | Ekstraksi, pelabelan, dan validasi otomatis | LULUS. 6462 baris |
| 6 Nov 2026 | Cek semua baris terhadap jadwal (`cek_label.py all`) | 6462 cocok, 0 tidak cocok |
| 6 Nov 2026 | Sampel acak 50 baris (seed 7) dan sampel anomali 20 baris (seed 9) | Semua cocok |
| 6 Nov 2026 | Parameter utama per skenario (MQTT, normal dan anomali) | S2 connection_rate 0,19 dan 18,1. S3 frekuensi_request 0,22 dan 2,00. S4 subscribe_observe 0,11 dan 9,00. S5 topic_resource_unik 1,10 dan 10,14 |
| 9 sampai 10 Nov 2026 | Verifikasi PCAP untuk klaim durasi, keep-alive, dan median publish | Sebagian sudah dicek. Angka belum diverifikasi ulang, lihat bagian 10 |
| 21 Nov 2026 | Pilot rate 3, pertama | Gagal. Hanya traffic ESP yang tertangkap (40 paket MQTT). Penyebab: paho belum terpasang di venv Windows |
| 21 Nov 2026 | Pilot rate 20 ulang (30 detik) | 587 SYN ke port 1883, 588 aksi. Generator bekerja |
| 21 Nov 2026 | Pilot rate 3 ulang (60 detik) | Lulus. SYN sekitar 15 per 5 detik selama burst, total 180 |
| 21 Nov 2026 | Uji burst MQTT 3, 5, 10 aksi per detik, 3 run per rate | Selesai. Lihat bagian 12 |
| 21 Nov 2026 | E1: ESP#1 mati 60 detik | Jeda 64,5 detik. CoAP dan HTTP tetap berjalan. Lihat bagian 12 |
| 21 Nov 2026 | E2: restart broker Mosquitto | Putus 181 detik, reconnect 186 detik, jeda 8,1 detik. Lihat bagian 12 |
| 21 Nov 2026 | Verifikasi arsip 7z (29 file) | ARSIP SAMA |
| 21 Nov 2026 | Arsip log Zeek (29 folder) | Sesuai daftar PCAP |
| 30 Nov sampai 1 Des 2026 | Retransmisi TCP dengan tshark per run (27 run dan 9 uji) | Selesai. Hasil di `retransmisi_final.csv` |
| 30 Nov sampai 1 Des 2026 | Latency HTTP dan CoAP per run | Selesai. Semua PUT CoAP punya pasangan ACK |
| 1 Des 2026 | Gabungan performa per run (`performa_per_run.csv`) | 27 run, tanpa kolom kosong |
| 1 Des 2026 | Tab Performa di dashboard | Parameter baru tampil. Urutan skenario diperbaiki |

## 8. Pola MQTT ESP#1 (baseline)

| Item | Nilai | Sumber |
|---|---|---|
| Sumber | 192.168.12.234 (`esp32-5D0368`) | Lease MikroTik |
| Broker | 192.168.10.199:1883 | Firmware |
| Topik | `sensor/node1/fc28` | Wireshark |
| Interval publish | Sekitar 5 detik | Wireshark |
| Ukuran frame publish | 141 byte (Ethernet), 87 byte (payload TCP) | Wireshark, tcpdump |
| Keep-alive | PINGREQ dan PINGRESP masing-masing 60 byte | Wireshark |
| Pola koneksi | Satu koneksi persisten (pilot 115 detik, 24 publish) | conn.log |
| Balasan broker | Satu ACK per publish | Wireshark |
| SUBSCRIBE awal | Satu per koneksi saat tersambung (run 1 dan 2b) | `cek_subscribe.py` |
| QoS publish | 0 (semua 3597 PUBLISH di S1 sampai S6) | Cek dari PCAP, 1 Des 2026 |

Yang belum diketahui:
- Interval keep-alive yang tetap
- Penyebab interval publish kadang lebih dari 5 detik (7 atau 8 detik)
- Satu frame 176 byte di capture. Isinya belum diperiksa

## 9. Catatan dan temuan

- Zeek dipasang dari repositori OBS. Format yang dipakai: `deb http://download.opensuse.org/repositories/security:/zeek/xUbuntu_22.04/ ./`. Belum dicocokkan dengan docs.zeek.org.
- Postfix terpasang sebagai dependensi Zeek, konfigurasi Local only.
- Wireshark remote ke `ragoon-broker` tidak dipakai. Dialog RPCAP error 10054 karena Pi tidak menjalankan rpcapd.
- Pola koneksi berbeda menurut sumber:
  - Laptop (pilot awal): setiap publish membuka koneksi baru.
  - ESP32 (192.168.12.234): satu koneksi persisten.
- Run 2 S1 gagal karena ESP#2 tidak mengirim. Run 2b diulang setelah lease static dan ESP#2 terbukti mengirim.
- Run 1 S1 sempat tercampur log Zeek dari run 2b. Sudah diperbaiki dengan menjalankan Zeek ulang dari PCAP. Timestamp pertama `conn.log` run 1 sekarang 1793471318, sesuai `runs.csv`.
- Timestamp `conn.log` run 2b: 1793481760 (sesuai `runs.csv`). Run 3: 1793483176.
- Log anomali S6 run 2 dan 3 sempat tercatat sebagai run 1. Sudah diperbaiki dengan pengelompokan berdasarkan waktu burst.
- Nama S3 dan S4 sempat berbeda antara PCAP dan log. Sudah disamakan menjadi `S3_pubreq` dan `S4_subpoll`.
- `runs.csv` untuk S2 sampai S6 dilengkapi dari PCAP dengan `lengkapi_runs.py`. Waktu diambil dari paket pertama dan terakhir, jadi bisa berselisih beberapa detik dari waktu tcpdump. `packets_received_by_filter` dan `packets_dropped_by_kernel` ditulis `tidak_tercatat` karena hanya terlihat di layar Pi.
- Baris HTTP S4 berlabel normal berasal dari ESP#3, bukan dari generator.
- Baris S3 `topic_resource_unik` naik kecil (1,01 ke 1,94) karena topik `sensor/anomali/suhu` ikut dipublish.
- Normal S4 sedikit di atas nol (0,11 per jendela) karena SUBSCRIBE awal dari ESP#1.
- Dataset sintetis. Trafik anomali dibangkitkan dari laptop, bukan serangan nyata.
- Pelabelan sempat gagal karena huruf protokol berbeda (`mqtt` dan `MQTT`). Sudah diperbaiki dengan perbandingan tanpa memperhatikan huruf besar.
- Nama protokol di dataset sempat `COAP`, sedangkan di tabel performa `CoAP`. Sudah diseragamkan menjadi `MQTT`, `CoAP`, `HTTP`.
- Saat uji rate, retransmisi HTTP naik (sekitar 0,4 sampai 3,6 persen, dibanding di bawah 0,5 persen di run resmi). Burst yang dijalankan hanya MQTT, sehingga penyebabnya belum diketahui. Kemungkinan dari kondisi jaringan ESP#3 atau Pi saat sesi itu, belum diverifikasi.
- Latency HTTP di tiga run uji dengan retransmisi tertinggi (median sekitar 18 sampai 24 ms) juga lebih tinggi dari run resmi (sekitar 5,8 sampai 6,0 ms pada S1). Penyebabnya sama dengan retransmisi, belum diketahui. `[PERLU KONFIRMASI: nilai per run dari latency_http_per_run.csv]`
- Latency CoAP tetap stabil (median sekitar 4,3 ms) di semua run, termasuk uji rate.
- Password MikroTik sudah diganti. Password Pi yang pernah ditampilkan di chat AI perlu dipastikan sudah diganti: tanggal ____.
- Proposal dan diagram masih memuat 192.168.1.1 dan Raspberry Pi 4. Perlu diselaraskan dengan kondisi sekarang (192.168.10.199 dan Raspberry Pi 3 Model B).

## 10. Yang belum selesai

Sudah selesai:
- [x] Pengecekan duplikasi mirror (29 Okt)
- [x] Ruang disk Pi dicek
- [x] Mosquitto aktif, server CoAP dan HTTP di tmux (1 Nov)
- [x] Lease ESP#1, ESP#2, ESP#3 static
- [x] Pilot tiga protokol 2 menit lulus (1 Nov)
- [x] S1 run 1, 2b, dan 3 valid, baseline dibuat
- [x] Timestamp conn.log run 2b dicek
- [x] Run S2 sampai S6 (15 run) dijalankan dan masuk runs.csv
- [x] Hash Pi dan WSL untuk S1 sampai S6 sama
- [x] Log anomali dibersihkan, anomali_interval.csv dibuat
- [x] Ekstraksi, pelabelan, dan validasi dijalankan (6462 baris, cocok dengan jadwal)
- [x] Dokumen validasi label dan README data
- [x] Titik kritis dan ambang (permintaan dosen pembimbing)
- [x] Uji burst MQTT 3, 5, 10 aksi per detik
- [x] Uji E1 dan E2
- [x] Arsip 7z PCAP dan arsip log Zeek, dengan verifikasi
- [x] Retransmisi TCP per run dengan tshark
- [x] Latency HTTP dan CoAP per run
- [x] Cek QoS MQTT (semua QoS 0)
- [x] Tab Performa di dashboard

Belum selesai:
- [ ] Arah mirror dibaca dari GUI (ingress, egress, atau keduanya)
- [ ] Perbandingan mirror 60 detik dengan jendela waktu yang sama (Pi dan ether3)
- [ ] Penjelasan 28.666 paket tanpa filter di Wireshark
- [ ] Penjelasan FIN+ACK dari broker di detik 144 pada `uji_err_E2_run1`
- [ ] Klaim PCAP 9 sampai 10 Nov (durasi, interval keep-alive, median publish) dicek ulang atau dihapus
- [ ] Bukti persetujuan (tangkapan layar atau catatan) disimpan di folder bukti, tanggal ____
- [ ] Penjelasan frame 176 byte
- [ ] Allow Remote Requests di MikroTik agar `apt` jalan di Pi
- [ ] Lease waiting 192.168.11.254 dan 192.168.12.254 dicek, lalu dihapus jika tidak dipakai
- [ ] Identitas 192.168.12.242, .251, .238 dikonfirmasi atau dicatat tidak dipakai
- [ ] Pemeriksa kedua di `docs/VALIDASI_LABEL.md`
- [ ] Dokumen wajib: `PANDUAN_CAPTURE.md`, `PANDUAN_LABEL.md`, `KEBIJAKAN_FILTER.md`
- [ ] Commit dan tag `dataset-tiga-protokol`
- [ ] Dataset dan dashboard diserahkan ke anggota yang bertugas

## 11. Ringkasan run resmi

| Run | Skenario | Ulang | Status | Captured | Received by filter | Dropped | MQTT / CoAP / HTTP (paket) | Catatan |
|---|---|---|---|---|---|---|---|---|
| S1_normal_run1 | S1_normal | 1 | Valid | 2193 | 2206 | 0 | 416 / 240 / 1537 | 653 detik nyata. Zeek 1883 (2), 5683 (1), 80 (119) |
| S1_normal_run2 | S1_normal | 2 | GAGAL | 1951 | 1953 | 0 | 404 / 0 / 1547 | ESP#2 tidak mengirim. Tidak dipakai |
| S1_normal_run2b | S1_normal | 2 | Valid | 2189 | 2192 | 0 | 409 / 240 / 1540 | 615 detik nyata. Hash `46f2098d...` |
| S1_normal_run3 | S1_normal | 3 | Valid | 2171 | 2171 | 0 | 400 / 240 / 1531 | 625 detik nyata. Hash `4e55b1df...` |
| S2_connburst_run1 | S2_connburst | 1 | Valid | 28421 | tidak_tercatat | tidak_tercatat | 12315 / - / 13478 | Burst 20 aksi per detik |
| S2_connburst_run2 | S2_connburst | 2 | Valid | 28396 | tidak_tercatat | tidak_tercatat | 12316 / - / 13456 | Sama seperti run 1 |
| S2_connburst_run3 | S2_connburst | 3 | Valid | 28414 | tidak_tercatat | tidak_tercatat | 12316 / - / 13472 | Sama seperti run 1 |
| S3_pubreq_run1 | S3_pubreq | 1 | Valid | 4103 | tidak_tercatat | tidak_tercatat | 669 / - / 2956 | Publish 2 aksi per detik |
| S3_pubreq_run2 | S3_pubreq | 2 | Valid | 4123 | tidak_tercatat | tidak_tercatat | 665 / - / 2978 | Sama seperti run 1 |
| S3_pubreq_run3 | S3_pubreq | 3 | Valid | 4122 | tidak_tercatat | tidak_tercatat | 668 / - / 2974 | Sama seperti run 1 |
| S4_subpoll_run1 | S4_subpoll | 1 | Valid | 2769 | tidak_tercatat | tidak_tercatat | 782 / - / 1509 | Subscribe 2 aksi per detik. HTTP tidak dijalankan |
| S4_subpoll_run2 | S4_subpoll | 2 | Valid | 2794 | tidak_tercatat | tidak_tercatat | 782 / - / 1546 | Sama seperti run 1 |
| S4_subpoll_run3 | S4_subpoll | 3 | Valid | 2802 | tidak_tercatat | tidak_tercatat | 786 / - / 1536 | Sama seperti run 1 |
| S5_topic_run1 | S5_topic | 1 | Valid | 3853 | tidak_tercatat | tidak_tercatat | 663 / - / 2712 | Topic 2 aksi per detik |
| S5_topic_run2 | S5_topic | 2 | Valid | 3868 | tidak_tercatat | tidak_tercatat | 665 / - / 2723 | Sama seperti run 1 |
| S5_topic_run3 | S5_topic | 3 | Valid | 3902 | tidak_tercatat | tidak_tercatat | 663 / - / 2759 | Sama seperti run 1 |
| S6_campuran_run1 | S6_campuran | 1 | Valid | 58546 | tidak_tercatat | tidak_tercatat | 24781 / - / 28273 | Burst lalu publish per protokol |
| S6_campuran_run2 | S6_campuran | 2 | Valid | 58496 | tidak_tercatat | tidak_tercatat | 24785 / - / 28223 | Sama seperti run 1 |
| S6_campuran_run3 | S6_campuran | 3 | Valid | 58510 | tidak_tercatat | tidak_tercatat | 24755 / - / 28263 | Sama seperti run 1 |

Angka paket per protokol sudah dijumlahkan dan cocok dengan total captured untuk semua run di tabel ini.

Kolom dropped untuk S2 sampai S6 tercatat `tidak_tercatat` di `runs.csv`. `[PERLU KONFIRMASI: angka dropped dari layar Pi saat run, dan dicatat di mana]`

## 12. Uji batas pembacaan (pengujian tambahan)

Ruang lingkup yang disetujui dosen pembimbing adalah titik kritis dan ambang (bagian 6). Uji burst dan uji error di bagian ini dilakukan sebagai pengujian tambahan.

Burst bertahap, MQTT:

| Sesi | Rate (aksi per detik) | Run | SYN ke 1883 | Aksi di log | Catatan |
|---|---|---|---|---|---|
| A | 3 | uji_S2_rate3_run1b, run2, run3 | 180, 180, 180 | 180, 180, 180 | `run1` dibatalkan, jam Pi belum sinkron. Dipindah ke `pcap/batal/` |
| B | 5 | uji_S2_rate5_run1, run2, run3 | 298, 299, 298 | 298, 299, 298 | Waktu mulai dan selesai di layar Pi pada run2 terbawa dari run1. Waktu dari PCAP |
| C | 10 | uji_S2_rate10_run1, run2, run3 | 593, 594, 592 | 593, 594, 592 | - |

Hasil (MQTT, aturan "ada koneksi baru"), dilaporkan sebagai TPR:

| Rate (aksi per detik) | Jendela anomali | TPR (tiga run) |
|---|---|---|
| 3 | 35 | 1,0 |
| 5 | 36 | 1,0 |
| 10 | 35 | 1,0 |

- FPR keseluruhan MQTT: 0,07 (17 dari 242 jendela normal). Tidak dihitung per rate.
- Rate uji terkecil adalah 3 aksi per detik. Pada rate ini TPR sudah 1,0, sehingga pembacaan pada rate yang lebih rendah tidak diuji.
- Satu jendela di tepi awal burst per run berlabel normal karena selisih jam dan pembulatan 5 detik.

Potensi error:

| Uji | Run | Hasil | Status |
|---|---|---|---|
| E1: ESP#1 mati 60 detik | `uji_err_E1_run1b` (run1 dibatalkan, ESP#1 belum mengirim sebelum 300 detik) | Paket ESP#1 192. Jeda 64,5 detik (194,3 sampai 258,8 detik sejak awal capture). CoAP 13 paket dan HTTP 88 paket di jendela jeda tetap berjalan | Berhasil |
| E2: restart Mosquitto | `uji_err_E2_run1` | Restart dicatat 17:53:26 WIB (191 detik sejak awal capture). Penutupan koneksi di PCAP 181 detik (FIN+ACK dan RST). CONNACK baru 186 detik. Jeda publish 8,1 detik | Berhasil |

Catatan E2: selisih 10 detik antara penutupan di PCAP dan waktu restart yang dicatat, penyebabnya belum dipastikan. FIN+ACK dari broker di detik 144 juga belum dijelaskan.

Run yang dibatalkan:
- `uji_S2_rate3_run1`: jam Pi belum sinkron dengan laptop. Dipindah ke `pcap/batal/`.
- `uji_err_E1_run1`: ESP#1 belum mengirim sebelum sekitar 300 detik. Dipindah ke `pcap/batal/`.

Verifikasi jam: jam Pi disinkronkan dengan NTP pada 21 November 2026. Sebelum setiap run, jam Pi dan laptop dicek.

## 13. Hasil analisis performa (ringkas)

| Parameter | Sumber | Cara hitung | Status |
|---|---|---|---|
| Throughput | `run_summary.csv` | Byte frame per detik per protokol, dibagi durasi run | Terhitung |
| Jitter | `run_summary.csv` | Simpangan baku interval request. Bukan RFC 3393 | Terhitung |
| Retransmisi TCP | `retransmisi_final.csv` | tshark `tcp.analysis.retransmission` dibagi paket TCP | Terhitung (proksi packet loss) |
| Latency HTTP | `latency_http_per_run.csv` | POST sampai 200 OK, sisi server | Terhitung |
| Latency CoAP | `latency_coap_per_run.csv` | PUT CON sampai ACK 2.04, sisi server | Terhitung |
| Latency MQTT | - | QoS 0 untuk semua PUBLISH | Tidak dapat dihitung |
| Packet loss sebenarnya | - | Butuh pencatatan di dua titik | Belum dihitung |

Gabungan per run ada di `data/performa/performa_per_run.csv` (27 run, tanpa kolom kosong).