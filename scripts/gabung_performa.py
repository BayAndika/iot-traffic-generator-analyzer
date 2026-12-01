#!/usr/bin/env python3
"""Gabungkan retransmisi, latency HTTP, dan latency CoAP per run untuk dashboard."""
import pandas as pd

ret = pd.read_csv("data/performa/retransmisi_final.csv")
http = pd.read_csv("data/performa/latency_http_per_run.csv")
coap = pd.read_csv("data/performa/latency_coap_per_run.csv")

http = http.rename(columns={"n": "n_http", "median_s": "lat_http_median_s",
                            "p95_s": "lat_http_p95_s", "rata_s": "lat_http_rata_s"})
coap = coap.rename(columns={"put": "put_coap", "n": "n_coap", "median_s": "lat_coap_median_s",
                            "p95_s": "lat_coap_p95_s", "rata_s": "lat_coap_rata_s"})

out = ret.merge(http, on="run", how="left").merge(coap, on="run", how="left")
out["lat_mqtt"] = "tidak dihitung (QoS 0)"
out[["paket_http", "paket_mqtt"]] = out[["paket_http", "paket_mqtt"]].astype(int)
out.to_csv("data/performa/performa_per_run.csv", index=False)
print(out.shape, "baris x kolom")
print(out.head(3).to_string(index=False))