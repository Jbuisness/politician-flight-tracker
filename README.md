# politician-flight-tracker

Watch the aircraft of public officials with free, keyless ADS-B data. Government and charter flights are public information: aircraft broadcast their position, and the [adsb.lol](https://adsb.lol) community feed makes it queryable. Flight movements are a quick signal for who is going where, which matters for markets, policy and news.

You give it a watchlist of ICAO hex codes, tail numbers, or callsigns. It tells you which are airborne right now, with position, altitude and speed, and can log sightings to CSV over time.

## Setup

Zero dependencies. Python 3.8+. No API key.

```bash
git clone https://github.com/Jbuisness/politician-flight-tracker
cd politician-flight-tracker
python3 flight_tracker.py
```

## Usage

```bash
python3 flight_tracker.py                          # one check using watchlist.json
python3 flight_tracker.py --csv sightings.csv      # also log airborne sightings
python3 flight_tracker.py --loop 300 --csv s.csv   # re-check every 5 minutes
python3 flight_tracker.py --watchlist mine.json    # use a different list
```

### Watchlist format

Each entry has a label plus one of `hex`, `reg` or `callsign`:

```json
[
  {"label": "USAF Special Air Mission (EXEC1F callsign)", "callsign": "EXEC1F"},
  {"label": "Some official's plane", "reg": "N12345"},
  {"label": "Another aircraft", "hex": "a1b2c3"}
]
```

The included list tracks U.S. Air Force executive-transport callsigns, which are published. To follow a specific official, find the aircraft's tail number or hex code from public registries (FAA registry, flight-tracking communities) and add it yourself. This repo does not ship guessed identifications.

Example output (live run against a commercial flight, to show the format):

```
[2026-12-07 19:05:29] 1 of 1 watch entries returned aircraft
  Demo aircraft over NYC       AAL3322  N715UW A319  40.482, -76.150 | 24175 ft, 360.9 kt
```

## Limits

- Only aircraft currently transmitting ADS-B show up. Some government flights are filtered from public feeds or fly with transponders off.
- Coverage depends on volunteer receivers, so remote areas have gaps.
- The free API is rate-limited, so the script waits about a second between lookups. Do not loop faster than once a minute.

## Ideas to extend

- Alert (email or Telegram) when a watched aircraft lifts off
- Join sightings with the destination's news and markets calendar
- Plot logged tracks on a map
