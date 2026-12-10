# Progress Proyek PBL: Pengembangan IoT Traffic Generator Multi-Protokol

* **Nama:** Farel Tre Juandi
* **Kelas:** TMJ 5A
* **Mata Kuliah:** Dokumentasi Jaringan
* **PIC PBL:** IoT Device Development, Protocol & Broker Configurator, Traffic Simulation & Testing
* **Judul PBL:** PENGEMBANGAN IOT TRAFFIC GENERATOR MULTI-PROTOKOL MQTT, HTTP, COAP UNTUK PENGUJIAN SISTEM DETEKSI ANOMALI
* **Repository:** [fareltre/IoT-Traffic-Anomaly-](https://github.com/fareltre/IoT-Traffic-Anomaly-)

---

## Progress Proyek PBL — Raspberry Pi

### 1. Instalasi dan Konfigurasi Mosquitto sebagai MQTT Broker
Melakukan pembaruan paket sistem dan instalasi `mosquitto` beserta `mosquitto-clients` pada Raspberry Pi:
```bash
sudo apt update
sudo apt install mosquitto mosquitto-clients -y
```
![Instalasi Mosquitto](assets/farel/20.png)

---

### 2. Pengujian Subscriber (`mosquitto_sub`)
Mempelajari penggunaan perintah `mosquitto_sub` untuk menerima dan memantau pesan pada topic `test/mqtt` (termasuk troubleshooting penggunaan flag `-h` untuk menentukan host):
```bash
mosquitto_sub -h localhost -t test/mqtt
```
![Pengujian mosquitto_sub](assets/farel/21.png)

---

### 3. Pengujian Publisher (`mosquitto_pub`)
Mencoba pengiriman pesan menggunakan `mosquitto_pub` ke topic `test/mqtt` dan memastikan pesan diterima oleh subscriber:
```bash
mosquitto_pub -h localhost -t test/mqtt -m "Hello MQTT"
```
![Pengujian mosquitto_pub](assets/farel/22.png)

---

### 4. Konfigurasi Service & Listener MQTT
Mengaktifkan service Mosquitto agar berjalan otomatis saat booting (`systemd`) serta mempelajari konfigurasi listener untuk akses dari perangkat lain:
```bash
sudo systemctl enable --now mosquitto
```
![Konfigurasi Service Mosquitto](assets/farel/23.png)


---

### 5. Pembuatan Direktori Proyek CoAP Server
Membuat folder khusus `~/coap-server` pada Raspberry Pi untuk lingkungan pengembangan server CoAP:
```bash
mkdir ~/coap-server
cd ~/coap-server
```
![Pembuatan Folder CoAP Server](assets/farel/24.png)


---

### 6. Setup Python Virtual Environment & Instalasi `aiocoap`
Membuat virtual environment Python dan memasang library `aiocoap` versi `0.4.17`:
```bash
python -m pip install --index-url [https://pypi.org/simple](https://pypi.org/simple) aiocoap==0.4.17
```
![Instalasi aiocoap](assets/farel/25.png)


---

### 7. Pembuatan dan Menjalankan CoAP Server
Membuat script `server.py` menggunakan Python dan menjalankan CoAP server pada port default `5683`:
```bash
python server.py
# Output: CoAP server running on port 5683
```
![Menjalankan CoAP Server](assets/farel/26.png)


---

### 8. Pengujian CoAP Client ke Resource `/soil`
Mengaktifkan virtual environment (`venv`) dan melakukan pengujian request ke endpoint `coap://127.0.0.1/soil`:
```bash
source venv/bin/activate
python -m aiocoap.cli.client coap://127.0.0.1/soil
# Output: Soil sensor server OK
```
![Pengujian CoAP Client](assets/farel/27.png)

````[cite: 1]
