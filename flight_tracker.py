#!/usr/bin/env python3
"""Watchlist flight tracker using free, keyless ADS-B data from adsb.lol.

You list aircraft to watch (ICAO hex, tail registration or callsign) in
watchlist.json. The script reports which of them are airborne right now,
where, and how fast, and can log sightings to CSV.
"""
import argparse, csv, json, os, sys, time
from urllib.request import Request, urlopen
from urllib.parse import quote

API = "https://api.adsb.lol/v2"
KINDS = {"hex": "hex", "reg": "reg", "callsign": "callsign"}

def fetch(kind, value):
    url = "%s/%s/%s" % (API, KINDS[kind], quote(value.strip()))
    req = Request(url, headers={"User-Agent": "flight-tracker/1.0"})
    with urlopen(req, timeout=20) as r:
        return json.load(r).get("ac") or []

def load_watchlist(path):
    with open(path) as f:
        return json.load(f)

def describe(ac):
    alt = ac.get("alt_baro")
    return {
        "callsign": (ac.get("flight") or "").strip() or "-",
        "hex": ac.get("hex", ""),
        "reg": ac.get("r", "") or "-",
        "type": ac.get("t", "") or "-",
        "lat": ac.get("lat"), "lon": ac.get("lon"),
        "alt_ft": 0 if alt == "ground" else alt,
        "on_ground": alt == "ground",
        "speed_kt": ac.get("gs"),
    }

def check(watchlist):
    found = []
    for item in watchlist:
        for kind in KINDS:
            if kind in item:
                try:
                    for ac in fetch(kind, item[kind]):
                        d = describe(ac); d["who"] = item["label"]; found.append(d)
                except Exception as e:
                    print("  ! lookup failed for %s %s: %s" % (kind, item[kind], e), file=sys.stderr)
                time.sleep(1.1)  # stay polite to the free API
    return found

def show(found, n_items):
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    print("[%s] %d of %d watch entries returned aircraft" % (stamp, len({f["who"] for f in found}), n_items))
    if not found:
        print("  Nothing airborne right now (ADS-B only lists aircraft currently transmitting).")
    for f in found:
        pos = "%.3f, %.3f" % (f["lat"], f["lon"]) if f["lat"] is not None else "no position"
        state = "on ground" if f["on_ground"] else "%s ft, %s kt" % (f["alt_ft"], f["speed_kt"])
        print("  %-28s %-8s %-6s %-5s %s | %s" % (f["who"], f["callsign"], f["reg"], f["type"], pos, state))

def log_csv(found, path):
    new = not os.path.exists(path)
    with open(path, "a", newline="") as fh:
        w = csv.writer(fh)
        if new: w.writerow(["time", "who", "callsign", "hex", "reg", "type", "lat", "lon", "alt_ft", "speed_kt"])
        for f in found:
            w.writerow([time.strftime("%Y-%m-%dT%H:%M:%S"), f["who"], f["callsign"], f["hex"], f["reg"], f["type"], f["lat"], f["lon"], f["alt_ft"], f["speed_kt"]])

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--watchlist", default="watchlist.json")
    ap.add_argument("--csv", help="append sightings to this CSV")
    ap.add_argument("--loop", type=int, metavar="SECONDS", help="repeat every N seconds (min 60)")
    a = ap.parse_args()
    wl = load_watchlist(a.watchlist)
    while True:
        found = check(wl)
        show(found, len(wl))
        if a.csv and found: log_csv(found, a.csv)
        if not a.loop: break
        time.sleep(max(60, a.loop))

if __name__ == "__main__":
    main()
