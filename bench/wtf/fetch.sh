#!/usr/bin/env bash
# Re-download the WTF index source data into bench/wtf/data/ (the frozen copy used for the run was taken 2026-12-05 UTC).
# The two RAM tracker CSVs are not redistributed in this repo (their terms are not stated); this script fetches them.
# Sources change over time: a fresh download will not match the frozen run exactly.
set -eu
D="$(cd "$(dirname "$0")" && pwd)/data"; mkdir -p "$D"; UA="Mozilla/5.0 (X11; Linux x86_64) data-fetch"
curl -sf -A "$UA" "https://ramlist.com/ram-price-index.csv" -o "$D/ddr5_ramlist.csv"
curl -sf -A "$UA" "https://ramradar.app/ram-price-index/data.csv" -o "$D/ddr5_ramradar.csv"
curl -sf -A "$UA" "https://api.coingecko.com/api/v3/coins/bitcoin/market_chart?vs_currency=usd&days=365&interval=daily" -o "$D/btc.json"
curl -sf "https://api.bls.gov/publicAPI/v1/timeseries/data/CES0500000013" -o "$D/bls.json"
python3 - "$D" <<'PY'
import json, csv, sys, datetime as dt
D = sys.argv[1]; d = json.load(open(f"{D}/btc.json"))
with open(f"{D}/btc_usd_coingecko.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["timestamp_utc", "price_usd", "market_cap_usd", "volume_usd"])
    for (t, p), (_, m), (_, v) in zip(d["prices"], d["market_caps"], d["total_volumes"]):
        w.writerow([dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), f"{p:.2f}", f"{m:.0f}", f"{v:.0f}"])
b = json.load(open(f"{D}/bls.json"))["Results"]["series"][0]["data"]
with open(f"{D}/real_wages_bls_CES0500000013.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["year", "period", "period_name", "value_1982_84_dollars", "footnote"])
    for r in sorted(b, key=lambda r: (r["year"], r["period"])):
        w.writerow([r["year"], r["period"], r["periodName"], r["value"], "; ".join(x.get("text", "") for x in r["footnotes"] if x)])
PY
rm -f "$D/btc.json" "$D/bls.json"; echo "fetched into $D"
