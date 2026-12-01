#!/usr/bin/env python3
"""Gabungkan retransmisi tshark dengan jumlah paket TCP per run."""
import pandas as pd

tshark = pd.read_csv("data/performa/retransmisi_tshark.csv")
lama = pd.read_csv("data/performa/_salah_retransmisi_per_run.csv.bak")
paket = lama.pivot_table(index="run", columns="protokol", values="paket_tcp").reset_index()
paket.columns.name = None
paket = paket.rename(columns={"HTTP": "paket_http", "MQTT": "paket_mqtt"})
out = tshark.merge(paket, on="run", how="left")
out["persen_mqtt"] = (100 * out["retrans_mqtt"] / out["paket_mqtt"]).round(3)
out["persen_http"] = (100 * out["retrans_http"] / out["paket_http"]).round(3)
out.to_csv("data/performa/retransmisi_final.csv", index=False)
print(out.to_string(index=False))   