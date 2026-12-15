# Data Provenance – Campus Route Finder

**Files:** `data/nodes.csv` (39 locations), `data/edges.csv` (55 walkways) · **Version:** v1.2
**Collected by:** Blenda Fazliji, December 2026 · **Area:** SEEU Tetovo campus, outdoor paths only

| Data | Source | Method |
|---|---|---|
| Locations | SEEU campus map + own knowledge of the campus | each building, junction and parking area got an ID |
| Coordinates (`lat`, `lon`) | Google Maps | right-click on the point → copy coordinates |
| Walkways | own knowledge of the campus | only direct paths that do not pass another location |
| Distances (`distance_m`) | Google Maps "Measure distance" | clicked along the walking path, rounded to whole metres |
| `blocked` | set by hand | no walkway is closed in v1.1 |

## Version history
| Version | Week | Change |
|---|---|---|
| v0 | 2–3 | 20 locations, 23 walkways, distances estimated from a map photo |
| v1 | 4 | 39 locations with coordinates, 54 walkways measured in Google Maps |
| v1.1 | 5 | 9 walkways corrected (below) |
| v1.2 | 6 | new walkway Main entrance ↔ LH3 (`J01,N14`), 250 m (below) |

## Correction v1 → v1.1 (Week 5)
A real walk cannot be shorter than the straight line between its two points. In v1, 9 walkways
were, most likely because the distance was measured between building edges while the coordinates
mark another point of the building. This made the A* estimate too high, and A* missed the
shortest route on 9 of 741 routes (+5 m each). The 9 walkways were set to the straight-line
distance between their coordinates, rounded up. **These values were not remeasured on site.**

| Walkway | Row in edges.csv | v1 (measured) | Straight line | v1.1 |
|---|---|---|---|---|
| 814 ↔ Roundabout | `N04,J02` | 10 m | 29.8 m | 30 m |
| 303 ↔ Restaurant | `N11,N01` | 40 m | 50.2 m | 51 m |
| Restaurant ↔ 302 | `N01,N12` | 40 m | 50.2 m | 51 m |
| LH3 ↔ LH4 | `N14,N15` | 10 m | 15.6 m | 16 m |
| Rectorate ↔ LH3 | `N13,N14` | 30 m | 62.7 m | 63 m |
| Rectorate ↔ LH4 | `N13,N15` | 40 m | 67.8 m | 68 m |
| Roundabout ↔ 813 | `J02,N20` | 40 m | 51.2 m | 52 m |
| 818 ↔ 1001 | `N30,N10` | 40 m | 48.1 m | 49 m |
| 1002 ↔ 1001 | `N32,N10` | 30 m | 49.5 m | 50 m |

After the correction 0 of 54 walkways are shorter than the straight line; this is checked
automatically by `tests/test_data_integrity.py::test_no_walkway_shorter_than_straight_line`.
The v1 file is kept in the Git history (it was removed from the repository as obsolete).

## Addition v1.1 → v1.2 (Week 6)
A direct walkway Main entrance ↔ LH3 was added. It was first entered as 210 m, but the two
coordinate points are 229.2 m apart in a straight line, so the regression tests failed
(the walkway was shorter than the straight line and A* missed shortest routes). It was set to
**250 m**, which is not shorter than the straight line. **This value was not remeasured on site.**
With v1.2, 0 of 55 walkways are shorter than the straight line and all tests pass.

## Limitations
- Outdoor routes only – no stairs, slopes, indoor paths or live closures.
- Measured by one person in Google Maps; the 9 corrected values are estimates.
- `blocked` is set by hand, not updated automatically.
- No personal data is collected.
