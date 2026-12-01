#!/usr/bin/env python3
"""Latency CoAP per run: PUT CON dari ESP#2 sampai ACK 2.04 dengan Message ID sama.

Hanya PUT normal dari ESP#2 (192.168.12.236). Burst GET dari laptop tidak dihitung.
Keluaran: data/performa/latency_coap_per_run.csv
"""
import csv
import glob
import statistics
from pathlib import Path

from scapy.all import rdpcap, IP, UDP, Raw

ESP = "192.168.12.236"
SRV = "192.168.10.199"
OUT = Path("data/performa/latency_coap_per_run.csv")
OUT.parent.mkdir(parents=True, exist_ok=True)

rows = []
for pcap in sorted(glob.glob("pcap/S*.pcap") + glob.glob("pcap/uji_S2*.pcap")):
    run = Path(pcap).stem
    req, lat, puts = {}, [], 0
    for x in rdpcap(pcap):
        if not (x.haslayer(IP) and x.haslayer(UDP) and x.haslayer(Raw)):
            continue
        b = bytes(x[Raw].load)
        if len(b) < 4:
            continue
        tipe = (b[0] >> 4) & 0x03
        kode = b[1]
        mid = (b[2] << 8) | b[3]
        ts = float(x.time)
        if x[IP].src == ESP and tipe == 0 and kode == 3:  # CON PUT
            req[mid] = ts
            puts += 1
        elif x[IP].src == SRV and tipe == 2 and kode == 68 and mid in req:  # ACK 2.04
            lat.append(ts - req.pop(mid))
    if lat:
        s = sorted(lat)
        rows.append({"run": run, "put": puts, "n": len(lat),
                     "median_s": round(statistics.median(s), 6),
                     "p95_s": round(s[int(0.95 * (len(s) - 1))], 6),
                     "rata_s": round(statistics.mean(s), 6)})

with OUT.open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print("Ditulis:", OUT, len(rows), "run")