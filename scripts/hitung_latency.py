#!/usr/bin/env python3
"""Latency request-response HTTP per run: waktu POST sampai 200 OK pada koneksi yang sama.

Keluaran: data/performa/latency_http_per_run.csv
"""
import glob
import csv
import statistics
from pathlib import Path
from scapy.all import rdpcap, IP, TCP, Raw

OUT = Path("data/performa/latency_http_per_run.csv")
OUT.parent.mkdir(parents=True, exist_ok=True)

rows = []
for pcap in sorted(glob.glob("pcap/S*.pcap") + glob.glob("pcap/uji_S2*.pcap")):
    run = Path(pcap).stem
    p = rdpcap(pcap)
    req = {}   # (src, sport) -> waktu POST
    lat = []
    for x in p:
        if not (x.haslayer(IP) and x.haslayer(TCP) and x.haslayer(Raw)):
            continue
        t, ip = x[TCP], x[IP]
        data = bytes(x[Raw].load)
        ts = float(x.time)
        if t.dport == 80 and data.startswith(b"POST"):
            req[(ip.src, t.sport)] = ts
        elif t.sport == 80 and data.startswith(b"HTTP/1.1 200"):
            key = (ip.dst, t.dport)
            if key in req:
                lat.append(ts - req.pop(key))
    if lat:
        s = sorted(lat)
        rows.append({"run": run, "n": len(lat),
                     "median_s": round(statistics.median(s), 6),
                     "p95_s": round(s[int(0.95*(len(s)-1))], 6),
                     "rata_s": round(statistics.mean(s), 6)})

with OUT.open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
print("Ditulis:", OUT, len(rows), "run")