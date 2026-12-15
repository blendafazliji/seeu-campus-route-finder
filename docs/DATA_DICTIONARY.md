# Data Dictionary – Campus Route Finder (data v1.2)

The campus is an undirected weighted graph stored in two CSV files: **locations** are nodes
(`data/nodes.csv`) and **walkways** are edges (`data/edges.csv`). No personal data is stored.
Where the values come from: see [PROVENANCE.md](PROVENANCE.md).

## Schema
```
Location (nodes.csv)          Walkway (edges.csv)
+-----------+                 +-------------+
| id   PK   |<----------------| from   FK   |
| name      |<----------------| to     FK   |
| type      |                 | distance_m  |
| notes     |                 | blocked     |
| lat, lon  |                 +-------------+
+-----------+
```
A walkway links two locations by their IDs and can be walked in both directions.

## data/nodes.csv – 39 locations
| Field | Type | Meaning | Example | Rule |
|---|---|---|---|---|
| `id` | text | Location ID (N = building, J = junction, P = parking) | `N05` | unique, required |
| `name` | text | Name shown to the user | `305 Faculty of Contemporary Sciences and Technologies (FCST)` | required |
| `type` | text | Kind of location | `building` | `building`, `junction` or `parking` |
| `notes` | text | Optional comment | | optional |
| `lat`, `lon` | number | Position from Google Maps (WGS84) | `41.988099`, `20.960891` | required |

Coordinates are converted to metres east/north of the Main entrance (J01):
`x = (lon − lon0) · cos(lat0) · 111320`, `y = (lat − lat0) · 110540`.

## data/edges.csv – 55 walkways
| Field | Type | Meaning | Example | Rule |
|---|---|---|---|---|
| `from`, `to` | text | IDs of the two locations | `J01`, `N03` | must exist in nodes.csv |
| `distance_m` | number | Walking distance in metres | `130` | > 0, not shorter than the straight line |
| `blocked` | boolean | `TRUE` if the walkway is closed | `FALSE` | `TRUE` or `FALSE` |

## Data checks when loading (`src/campus_route_finder/data.py`)
A walkway is skipped, with a reason, if: a location ID is unknown · the distance is missing ·
the distance is 0 or negative · it is blocked · it connects a place to itself · it is a
duplicate (either direction – the first row is kept). Each rule has an automated test in
`tests/test_loader.py`; the real dataset is checked in `tests/test_data_integrity.py`.

## Other files
- `data/edges_test.csv` – Week 2 test data with a blocked, a zero, a missing and a duplicate
  walkway; used by the tests and with `--edges edges_test.csv`.

## Size (data v1.2)
39 locations (34 buildings, 2 junctions, 3 parking areas) · 55 walkways · 1 connected group ·
walkways 14–250 m (mean 62.4 m) · 741 location pairs.
