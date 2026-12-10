# Progress Proyek PBL (Part 3): Konfigurasi HTTP Server & Troubleshooting Jaringan

* **Nama:** Farel Tre Juandi
* **Kelas:** TMJ 5A
* **Mata Kuliah:** Dokumentasi Jaringan
* **PIC PBL:** IoT Device Development, Protocol & Broker Configurator, Traffic Simulation & Testing
* **Judul PBL:** PENGEMBANGAN IOT TRAFFIC GENERATOR MULTI-PROTOKOL MQTT, HTTP, COAP UNTUK PENGUJIAN SISTEM DETEKSI ANOMALI
* **Repository:** [fareltre/IoT-Traffic-Anomaly-](https://github.com/fareltre/IoT-Traffic-Anomaly-)

---

## Progress Proyek PBL — Raspberry Pi

### 1. Instalasi Flask pada Python Virtual Environment
Mengaktifkan Python Virtual Environment (`venv`) pada Raspberry Pi dan menginstal library `Flask` beserta dependensinya sebagai persiapan layanan server HTTP:
```bash
cd ~/coap-server
source venv/bin/activate
python -m pip install --isolated --index-url [https://pypi.org/simple](https://pypi.org/simple) flask
```
![Instalasi Flask](assets/farel/28.png)

---

### 2. Pembuatan Script `http_server.py`
Membuat dan mengonfigurasi file `http_server.py` menggunakan Flask untuk menyediakan layanan HTTP pada port `80` dengan endpoint utama (`/`) dan endpoint sensor (`/soil`):
```python
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "IoT HTTP Server OK"

@app.route("/soil")
def soil():
    return "Soil sensor server OK"

app.run(host="0.0.0.0", port=80)
```
![Konfigurasi http_server.py](assets/farel/29.png)

---

### 3. Menjalankan HTTP Server dengan Hak Akses Administrator
Menjalankan `http_server.py` menggunakan interpreter Python di dalam `venv` dengan `sudo` agar layanan dapat berjalan pada privileged port `80`:
```bash
sudo /home/ragoon/coap-server/venv/bin/python http_server.py
```
![Menjalankan HTTP Server](assets/farel/30.png)

---

### 4. Pengujian Endpoint HTTP Server dengan `curl`
Melakukan pengujian akses ke endpoint `/` dan `/soil` menggunakan perintah `curl` untuk memastikan server memberikan respons sukses (`HTTP 200`):
```bash
curl [http://192.168.11.254:80](http://192.168.11.254:80)
# Output: IoT HTTP Server OK

curl [http://192.168.11.254/soil](http://192.168.11.254/soil)
# Output: Soil sensor server OK
```
![Pengujian HTTP Server dengan curl](assets/farel/31.png)

---

### 5. Konfigurasi Koneksi Wi-Fi ke Jaringan `IoT-Traffic`
Melakukan pemindaian jaringan Wi-Fi dan konfigurasi koneksi Raspberry Pi ke SSID MikroTik `IoT-Traffic` menggunakan NetworkManager (`nmcli`), sekaligus mengecek error konfigurasi keamanan dan alokasi IP:
```bash
nmcli device wifi list
sudo nmcli device wifi connect "IoT-Traffic" password "IoT-Ragoons"
```
![Konfigurasi Wi-Fi nmcli](assets/farel/32.png)

---

### 6. Pembuatan Ulang Profil Koneksi Wi-Fi
Menghapus profil koneksi `IoT-Traffic` yang bermasalah dan mencoba membuat ulang profil koneksi Wi-Fi menggunakan `nmcli` sebagai bagian dari proses troubleshooting:
```bash
sudo nmcli connection delete "IoT-Traffic"
sudo nmcli connection add type wifi ifname wlan0 con-name "IoT-Traffic" ssid "IoT-Traffic"
```
![Reset Profil Wi-Fi](assets/farel/33.png)

---

### 7. Konfigurasi Metode IPv4 Otomatis (DHCP)
Mengatur metode konfigurasi IPv4 menjadi otomatis (`auto`/DHCP) pada profil `IoT-Traffic` dan menguji aktivasi koneksi untuk melihat respons alokasi alamat IP:
```bash
sudo nmcli connection modify "IoT-Traffic" ipv4.method auto
sudo nmcli connection up "IoT-Traffic"
```
![Konfigurasi DHCP IPv4](assets/farel/34.png)

---

### 8. Troubleshooting Konektivitas Wi-Fi & Log DHCP
Melakukan restart antarmuka radio Wi-Fi, memeriksa detail parameter IPv4 pada profil koneksi, serta menelusuri log sistem (`journalctl`) untuk mengidentifikasi penyebab kegagalan alokasi IP dari server DHCP:
```bash
sudo nmcli radio wifi off && sleep 2 && sudo nmcli radio wifi on
sudo nmcli connection up "IoT-Traffic"
nmcli connection show "IoT-Traffic" | grep -E "ipv4.addresses|ipv4.gateway"
sudo journalctl -xe NM_CONNECTION=18fd87e3-6396-4fd8-a93d-19828b4895ae
```
![Troubleshooting Wi-Fi dan journalctl](assets/farel/35.png)
````[cite: 2]
