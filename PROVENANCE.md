# Data Provenance – Campus Route Finder (data v1, Week 4)

**Files:** `data/nodes.csv` (39 locations), `data/edges.csv` (54 walkways)
**Collected by:** Blenda Fazliji, December 2026
**Area:** SEEU Tetovo campus (outdoor walking paths only)

## Where the data comes from

| Data | Source | How it was collected |
|---|---|---|
| Locations | SEEU campus map + on-site knowledge | Each building, junction and parking area got an ID (e.g. N01, J01, P01) |
| Coordinates (`lat`, `lon`) | Google Maps | Right-click on the point → copy coordinates. Point used: **[entrance of each building / centre of each junction or parking area – confirm]** |
| Walkways | Knowledge of the campus | Only direct paths a person can walk without passing another location |
| Distances (`distance_m`) | Google Maps **Measure distance** | Clicked along the walking path, rounded to whole metres |
| `blocked` | Set by hand | No walkway is closed in data v1 |

## Changes from Week 3 (v0 → v1)

- Locations: 20 → **39**; walkways: 23 → **54**
- Distances: estimated from a map photo → **measured in Google Maps**
- Added `lat`/`lon` for every location
- Removed walkways that do not exist as direct paths (e.g. 814 ↔ 305, 817 ↔ 1001)

## Quality check

Every walking distance was compared with the straight-line distance between its two points
(a real walk cannot be shorter).
**Result:** 45 of 54 walkways pass. **9 are shorter than the straight line** – most likely because
the distance was measured between building edges, while the coordinates mark a different point.
These are kept and documented as a known issue.

## Limitations

- Outdoor routes only; stairs, slopes and indoor paths are not included.
- `blocked` is updated by hand, not automatically.
- No personal data is collected.
