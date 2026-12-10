# Progress Proyek PBL : Verifikasi Layanan Multi-Protokol & Pengujian Node Sensor

* **Nama:** Farel Tre Juandi
* **Kelas:** TMJ 5A
* **Mata Kuliah:** Dokumentasi Jaringan
* **PIC PBL:** IoT Device Development, Protocol & Broker Configurator, Traffic Simulation & Testing
* **Judul PBL:** PENGEMBANGAN IOT TRAFFIC GENERATOR MULTI-PROTOKOL MQTT, HTTP, COAP UNTUK PENGUJIAN SISTEM DETEKSI ANOMALI

---

## Progress Proyek PBL — Raspberry Pi

### 1. Verifikasi Konfigurasi Jaringan (`ip addr`)
Melakukan pemeriksaan konfigurasi antarmuka jaringan pada Raspberry Pi menggunakan perintah `ip addr` untuk memastikan antarmuka Ethernet (`eth0` — `192.168.10.199/24`) dan Wi-Fi (`wlan0` — `192.168.12.254/24`) berstatus `UP` serta memperoleh alamat IP dari jaringan MikroTik:
```bash
ip addr
```
![Verifikasi IP Address Raspberry Pi](assets/farel/36.png)

---

### 2. Verifikasi Status Port Layanan Multi-Protokol (`ss -tulpn`)
Memeriksa port yang aktif mendengarkan koneksi pada Raspberry Pi menggunakan perintah `ss -tulpn` untuk memastikan layanan **HTTP** (`80`), **MQTT** (`1883`), dan **CoAP** (`5683`) sudah berjalan:
```bash
sudo ss -tulpn | grep -E ':(80|1883|5683)\b'
```
![Verifikasi Port Layanan](assets/farel/37.png)

---

### 3. Pengujian Lokal Server CoAP (`aiocoap-client`)
Mengaktifkan virtual environment (`venv`) dan melakukan pengujian komunikasi lokal ke endpoint `/soil` menggunakan `aiocoap-client`:
```bash
source venv/bin/activate
aiocoap-client coap://localhost/soil
# Output: Soil sensor server OK
```
![Pengujian CoAP Client](assets/farel/38.png)

---

### 4. Pengujian Pengiriman Data Sensor MQ2 dari ESP32 via HTTP
Melakukan pengujian transmisi data sensor gas MQ2 dari node mikrokontroler ESP32 (`node_02_http`) ke Raspberry Pi melalui metode `HTTP POST` pada endpoint `/api/sensor/http`, serta memverifikasi respons server `HTTP 200` dengan payload berstatus normal (`is_anomaly: False`):
![Pengujian HTTP POST dari ESP32](assets/farel/39.png)

---

### 5. Troubleshooting Deklarasi Resource pada Server CoAP
Melakukan perbaikan error `NameError: name 'SoilResource' is not defined` pada script `server.py` agar layanan CoAP server dapat dijalankan tanpa kesalahan sintaks maupun referensi class:
```bash
nano server.py
python server.py
```
![Troubleshooting NameError server.py](assets/farel/40.png)

---

### 6. Pengembangan Class Resource pada Server CoAP (`aiocoap`)
Mengonfigurasi struktur kode `server.py` menggunakan library `aiocoap` dan `asyncio` dengan mendefinisikan class `MotionResource` untuk menangani permintaan dari node sensor IoT:
```python
import asyncio
import aiocoap.resource as resource
import aiocoap
from aiocoap import resource, Context, Message

class MotionResource(resource.Resource):
    async def render_get(self, request):
        payload = request.payload.decode('utf-8')
        print(f"[CoAP Received] Data : {payload}")
        return aiocoap.Message(code=aiocoap.CHANGED, payload=b"OK")
```
![Konfigurasi MotionResource server.py](assets/farel/41.png)

---

### 7. Troubleshooting Inisialisasi Context Server CoAP
Mengidentifikasi dan memperbaiki error `AttributeError: type object 'Context' has no attribute 'create_server_bound'` pada fungsi `main()` di `server.py` menjadi `aiocoap.Context.create_server_context(...)`:
![Troubleshooting AttributeError aiocoap](assets/farel/42.png)

---

### 8. Pengujian Listening Port CoAP Server & Transmisi Node Sensor
Menjalankan kembali `server.py` hingga berhasil aktif pada port `5683` (`CoAP server running on port 5683...`) dan memantau pengiriman paket CoAP dari node sensor secara real-time:
```bash
python server.py
# Output: CoAP server running on port 5683...
```
![CoAP Server Listening Port 5683](assets/farel/43.png)

---

### 9. Pengujian Komunikasi Real-Time CoAP `PUT /motion` & Verifikasi ACK (`2.04`)
Menyesuaikan penanganan method `PUT` pada resource `/motion` di `server.py` (setelah troubleshooting kode error `5.00` dan `4.05`), sehingga Raspberry Pi berhasil menerima payload `MOTION_DETECTED` maupun `NO_MOTION` secara real-time dan membalas dengan status sukses **CoAP `2.04 Changed`** ke node mikrokontroler:
![Pengujian Real-Time CoAP PUT /motion](assets/farel/44.png)
````[cite: 4]
