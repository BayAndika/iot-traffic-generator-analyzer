Progress Proyek PBL: Pengembangan IoT Traffic Generator Multi-Protokol

Nama: Farel Tre Juandi

Kelas: TMJ 5A

Mata Kuliah: Dokumentasi Jaringan

PIC PBL: IoT Device Development, Protocol & Broker Configurator, Traffic Simulation & Testing

Judul PBL: PENGEMBANGAN IOT TRAFFIC GENERATOR MULTI-PROTOKOL MQTT, HTTP, COAP UNTUK PENGUJIAN SISTEM DETEKSI ANOMALI

Repository: fareltre/IoT-Traffic-Anomaly-

Progress Proyek PBL — Raspberry Pi

1. Instalasi dan Konfigurasi Mosquitto sebagai MQTT Broker

Melakukan pembaruan paket sistem dan instalasi mosquitto beserta mosquitto-clients pada Raspberry Pi:

sudo apt update
sudo apt install mosquitto mosquitto-clients -y
![Mosquitto](assets/farel/20.png)

2. Pengujian Subscriber (mosquitto_sub)

Mempelajari penggunaan perintah mosquitto_sub untuk menerima pesan dari topic tertentu (test/mqtt) dengan tujuan mengetahui cara menjalankan subscriber untuk memantau pesan MQTT:

mosquitto_sub -h localhost -t test/mqtt


3. Pengujian Publisher (mosquitto_pub)

Mencoba penggunaan mosquitto_pub untuk mengirim pesan ke topic test/mqtt dan memastikan pesan berhasil masuk ke subscriber:

mosquitto_pub -h localhost -t test/mqtt -m "Hello MQTT"


4. Konfigurasi Listener dan Akses MQTT dari Perangkat Lain

Mengaktifkan service Mosquitto agar berjalan otomatis menggunakan systemd serta mempelajari konfigurasi listener untuk akses dari perangkat lain:

sudo systemctl enable --now mosquitto


5. Pembuatan Folder Proyek CoAP Server

Membuat direktori khusus proyek CoAP server pada Raspberry Pi:

mkdir ~/coap-server
cd ~/coap-server


6. Setup Python Virtual Environment & Instalasi aiocoap

Membuat Python virtual environment dan memasang library aiocoap versi 0.4.17:

python -m pip install --index-url https://pypi.org/simple aiocoap==0.4.17


7. Pembuatan dan Menjalankan CoAP Server

Membuat script server.py menggunakan Python dan menjalankan CoAP Server pada port 5683:

python server.py
# Output: CoAP server running on port 5683


8. Pengujian CoAP Client ke Resource /soil

Mengaktifkan virtual environment (venv) dan melakukan pengujian menggunakan CoAP client terhadap resource /soil:

source venv/bin/activate
python -m aiocoap.cli.client coap://127.0.0.1/soil
# Output: Soil sensor server OK
