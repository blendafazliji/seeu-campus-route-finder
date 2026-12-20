# Final test log

Run: 2026-12-20 23:10 · Python 3.14.3 · Windows

**51 of 51 tests passed.**

| ID | Area | What it checks | Result |
|---|---|---|---|
| FT01 | User interface | The app starts, finds Main entrance → 305 and recommends the A* route of 245 m. | PASS |
| FT02 | User interface | Choosing the same start and destination shows a warning instead of an error. | PASS |
| FT03 | User interface | Closing 814 – Roundabout in the app changes the recommended route to 367 m. | PASS |
| FT04 | User interface | Pressing "Go" next to the nearest parking makes it the destination. | PASS |
| FT05 | Data integrity | nodes.csv has id, name, type, lat, lon and every ID is unique. | PASS |
| FT06 | Data integrity | Every location has a known type and coordinates on the SEEU campus. | PASS |
| FT07 | Data integrity | Every from/to ID in edges.csv exists in nodes.csv. | PASS |
| FT08 | Data integrity | Every walkway has a numeric distance greater than 0. | PASS |
| FT09 | Data integrity | The blocked column only contains TRUE or FALSE. | PASS |
| FT10 | Data integrity | No walkway appears twice (in either direction) and none connects a place to itself. | PASS |
| FT11 | Data integrity | Loading the real data skips no walkway (all data checks pass). | PASS |
| FT12 | Data integrity | Every location can be reached from every other location (1 connected group). | PASS |
| FT13 | Data integrity | No walkway is shorter than the straight line between its points (regression test for the Week 5 fix). | PASS |
| FT14 | Data integrity | The demonstration dataset has 39 locations and 55 walkways. | PASS |
| FT15 | Edge cases | Same start and destination gives "You are already there (0 m)." and no search. | PASS |
| FT16 | Edge cases | An unknown or empty location ID gives "Error: location not found.". | PASS |
| FT17 | Edge cases | An unknown or empty location ID gives "Error: location not found.". | PASS |
| FT18 | Edge cases | An unknown or empty location ID gives "Error: location not found.". | PASS |
| FT19 | Edge cases | A location without walkways gives "No route found." and every method returns no path. | PASS |
| FT20 | Edge cases | When a walkway is blocked, routes avoid it and A* still matches Dijkstra. | PASS |
| FT21 | Edge cases | A valid request returns a result for BFS, DFS, Dijkstra and A*. | PASS |
| FT22 | User features | Closing 814 – Roundabout changes Main entrance → 305 from 245 m to a 367 m detour. | PASS |
| FT23 | User features | A closed walkway is closed in both directions (814 – Roundabout = Roundabout – 814). | PASS |
| FT24 | User features | Closing the only walkway to a dead end (Roundabout – 813) gives "No route found.". | PASS |
| FT25 | User features | An avoided place (814) never appears on the route, and A* still equals Dijkstra. | PASS |
| FT26 | User features | Avoiding the start or destination is ignored, so a route is still found. | PASS |
| FT27 | User features | Walking time follows the chosen speed (245 m: slow 4.1, normal 3.1, fast 2.5 min). | PASS |
| FT28 | User features | Walking time follows the chosen speed (245 m: slow 4.1, normal 3.1, fast 2.5 min). | PASS |
| FT29 | User features | Walking time follows the chosen speed (245 m: slow 4.1, normal 3.1, fast 2.5 min). | PASS |
| FT30 | User features | Each result lists the places the method explored, starting at the start and ending at the goal. | PASS |
| FT31 | User features | The nearest parking from the Main entrance is Parking 1 (40 m), then Parking 2 and 3. | PASS |
| FT32 | User features | Every "nearest" distance equals the shortest route found by Dijkstra. | PASS |
| FT33 | User features | With Main entrance – Parking 1 closed, no nearest distance gets shorter. | PASS |
| FT34 | Data checks (loader) | A walkway with blocked = TRUE is not used (N03-N04). | PASS |
| FT35 | Data checks (loader) | A walkway with distance 0 is not used (N07-N08). | PASS |
| FT36 | Data checks (loader) | A walkway without a distance is not used (N09-N10). | PASS |
| FT37 | Data checks (loader) | A duplicate walkway is skipped and the first one is kept (J01-N03: 100 m, not 50 m). | PASS |
| FT38 | Data checks (loader) | A walkway to an ID that is not in nodes.csv is not used. | PASS |
| FT39 | Data checks (loader) | A negative distance and a walkway from a place to itself are not used. | PASS |
| FT40 | Data checks (loader) | In the consistent variant a walkway shorter than the straight line is raised to it. | PASS |
| FT41 | Path-finding | Named tests T01–T05: Dijkstra and A* return the expected shortest distance. | PASS |
| FT42 | Path-finding | Named tests T01–T05: Dijkstra and A* return the expected shortest distance. | PASS |
| FT43 | Path-finding | Named tests T01–T05: Dijkstra and A* return the expected shortest distance. | PASS |
| FT44 | Path-finding | Named tests T01–T05: Dijkstra and A* return the expected shortest distance. | PASS |
| FT45 | Path-finding | Named tests T01–T05: Dijkstra and A* return the expected shortest distance. | PASS |
| FT46 | Path-finding | All 4 methods return a route on all 741 pairs that starts, ends and moves only along walkways. | PASS |
| FT47 | Path-finding | A* finds the same shortest distance as Dijkstra on all 741 routes (KPI: 100%). | PASS |
| FT48 | Path-finding | A* expands at most as many locations as Dijkstra on every route. | PASS |
| FT49 | Path-finding | BFS never uses more walkways than the shortest-distance route (it minimises steps). | PASS |
| FT50 | Path-finding | No method returns a route shorter than Dijkstra's (Dijkstra is the reference). | PASS |
| FT51 | Path-finding | Walking time = distance ÷ 80 m per minute (T01: 245 m = 3.1 min). | PASS |
