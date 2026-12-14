# Finding 02 — Rain hits the waterfront hardest, and rider mix explains most of it

**Status:** Result holds as a group pattern. A single station's rank is noisy.
**Dataset:** Citi Bike trip data, April to September 2025 (28,206,527 trips); Open-Meteo daily weather for New York
**Figures verified:** 14 December 2026, from `data/results/05_station_rain_response.csv`
**Scope of this note:** 347 stations with rides on all 183 days and at least 20,000 rides. They hold 44.1% of all trips.

---

## 1. Summary

Every kept station lost rides on wet days, but the size of the loss varies a lot:

- The smallest loss is **−2.7%** and the largest is **−35.6%**. The median station is **−13.3%**. The city as a whole, measured the same way, is **−14.7%**.
- **The stations that lose the most rides are on the Hudson River side and next to Central Park.** Seven of the ten biggest losses sit along the West Side greenway. They are places people ride to for the ride itself.
- **The stations that keep going are commuter stations.** Four of the ten smallest losses are on or near Park Avenue in Midtown. The rest are residential streets in Brooklyn, Queens and the East Village.
- **Rider mix explains most of the pattern.** Group the stations by the share of casual riders, and the average loss rises steadily from −11.1% in the lowest group to −17.4% in the highest. The correlation between casual share and the size of the drop is −0.65.
- **A single station's rank is not stable.** Split the wet days two ways and the station order changes. Use the groups, not the ranking.

---

## 2. The question

> Which stations lose the most rides on a wet day, and which keep going?

Finding 01 shows that casual riders lose more rides in the rain than members. This note asks where that happens in the city, and whether the pattern follows the neighbourhood or the rider mix.

---

## 3. Method

1. **Count rides per station per day**, by start station.
2. **Compare against the same station's own dry days in the same month.** Rides grow through the season, so a plain wet-day average would mix rain with the seasonal rise. For each month, the query takes the station's rides per dry day and multiplies it by the number of wet days in that month. The sum is what the station "should" have had on those wet days.
3. **Report the gap two ways.** As a percentage of the expected rides, and as rides lost per wet day. The second number lets the list be ranked by size.
4. **Keep only stations that ran all season.** A station needs rides on all 183 days and at least 20,000 rides in total. Without this rule, a station that opened in July would look like a station that gained rides in the rain.

The same station method gives −14.7% for the whole city. That is close to the −15.4% in Finding 01; the small difference comes from weighting the months by their wet days.

---

## 4. Evidence

### 4.1 The spread between stations

| Measure | Value |
|---|---:|
| Stations | 347 |
| Smallest loss | −2.7% |
| Lower quartile | −15.9% |
| Median | −13.3% |
| Upper quartile | −11.2% |
| Largest loss | −35.6% |
| City (same method) | −14.7% |

Fourteen stations lost less than 8% of their rides. Twenty-four lost more than 20%.

### 4.2 The ten largest losses

| Station | Casual share | Change | Rides lost per wet day |
|---|---:|---:|---:|
| West St & Chambers St | 27.0% | −24.5% | 139.7 |
| 12 Ave & W 40 St | 36.4% | −24.7% | 102.8 |
| Pier 61 at Chelsea Piers | 23.3% | −16.3% | 88.7 |
| 5 Ave & E 87 St | 51.0% | −28.2% | 81.2 |
| West St & Liberty St | 28.1% | −21.8% | 78.0 |
| Washington St & Gansevoort St | 26.8% | −19.9% | 74.3 |
| Pier 40 - Hudson River Park | 32.1% | −24.8% | 73.8 |
| Cleveland Pl & Spring St | 22.3% | −16.4% | 71.4 |
| Carmine St & 6 Ave | 22.0% | −16.9% | 66.4 |
| W 30 St & 10 Ave | 19.8% | −15.3% | 65.3 |

Seven of these ten are within two blocks of the Hudson River: two on West Street, two at piers, and three more on 12th Avenue, Washington Street and 10th Avenue. One more, 5 Ave & E 87 St, faces Central Park and has the highest casual share in the list.

The size of the station matters as much as its share. West St & Chambers St is the busiest station in the set at 573 rides a day, so a 24.5% drop costs it 140 rides on every wet day.

Station size alone does not explain the ranking, though. The correlation between rides per dry day and the percentage change is 0.04, which is none. Big stations lose their rides at about the same rate as small ones.

### 4.3 The ten smallest losses

| Station | Casual share | Change | Rides lost per wet day |
|---|---:|---:|---:|
| E 53 St & Madison Ave | 16.8% | −2.7% | 3.2 |
| E 76 St & Park Ave | 21.5% | −3.3% | 4.6 |
| E 5 St & Ave C | 12.1% | −6.8% | 8.8 |
| Kingsland Ave & Nassau Ave | 13.7% | −8.0% | 9.0 |
| E 24 St & Park Ave S | 12.7% | −4.4% | 9.3 |
| 31 St & Ditmars Blvd | 15.3% | −8.8% | 10.0 |
| E 32 St & Park Ave | 14.3% | −4.2% | 11.1 |
| Ave D & E 3 St | 9.4% | −9.0% | 11.1 |
| W 25 St & 8 Ave | 12.3% | −10.0% | 11.5 |
| E 53 St & Lexington Ave | 15.5% | −7.9% | 11.6 |

These are offices and homes, not views. Three sit on Park Avenue and one on Madison Avenue. Four more are residential: Astoria in Queens, Greenpoint in Brooklyn, and the East Village. The casual share is low in almost every row.

### 4.4 The drop follows the rider mix

Stations grouped in four equal parts by casual share:

| Group | Casual share | Stations | Mean change |
|---|---:|---:|---:|
| Lowest | 9.4 to 15.3% | 88 | −11.1% |
| Second | 15.4 to 17.5% | 87 | −12.9% |
| Third | 17.6 to 20.3% | 92 | −14.2% |
| Highest | 20.4 to 51.0% | 80 | −17.4% |

The correlation is −0.65, so the rider mix alone explains a good part of the difference between stations. It does not explain all of it: the four groups overlap, and the waterfront stations sit at −20% or worse with casual shares that are not the highest in the file. Location adds something on top of mix, most likely because a greenway ride is a leisure trip even for some members.

### 4.5 Does the ranking hold?

The whole set of wet days was split two ways and the station result was computed again on each half. `python/06_check_station_stability.py` prints these numbers.

| Split | Correlation, percentage change | Correlation, rides lost | Top 20 by percentage in both | Top 20 by rides lost in both |
|---|---:|---:|---:|---:|
| Odd / even wet days | 0.53 | 0.86 | 6 of 20 | 13 of 20 |
| April–June / July–September | 0.10 | 0.24 | 0 of 20 | 8 of 20 |

The odd/even split repeats the same months, so it tests day-to-day noise only. The correlation of 0.53 for percentage change means a station's rank carries over partly, not fully. The correlation of 0.86 for rides lost means the size ranking is much steadier.

The seasonal split is the harsh test. The rain effect is smaller in warm months (Finding 01, §4.4), and that alone reshuffles the order: not one station in the top 20 by percentage change stays there. So a station's exact rank is not a fact about the station. The waterfront and commuter groups survive the split, and so does the casual-share pattern; the individual order does not.

---

## 5. What this most likely means

A ride along the Hudson or around Central Park is often the point of the trip. In the rain there is no point, so the trip does not happen. A ride from an office to a train, or from home to work, still has a purpose, so more of it survives.

This fits Finding 01 without adding a new cause: the station pattern is mostly the rider pattern, seen on a map. The waterfront stations have more casual riders, and casual riders stop riding in the rain.

The extra effect at the waterfront is not proven. A greenway station could also lose bikes to the weather in another way: fewer people ride out, so fewer bikes arrive. The trip file cannot separate the two.

---

## 6. Limits

- **One weather station for the whole city.** Rain is local. A storm can soak the Hudson shore and miss Astoria. Every station in this note uses the same rain flag, so a local difference is recorded as a station difference.
- **Start stations only.** A trip counts where it starts. A station can lose rides because fewer people start there, or because fewer bikes are left there to take.
- **The percentage ranking is noisy.** See §4.5. Quote the groups and the order of magnitude, not the rank of one station.
- **Temperature is not held fixed.** Finding 01 shows the rain effect is smaller on warm days. This note does not control temperature at station level, so a station whose wet days fell mostly in cool months looks worse. The seasonal split shows how large that effect is.
- **Small stations are excluded.** The 347 kept stations hold 44.1% of trips. The other 1,933 stations are too small to give a stable percentage, and many opened or closed during the season.
- **A 1 mm wet day can be a short storm.** The same rule as Finding 01. A hot day with one downpour counts as wet.
- **Station names repeat.** The file identifies stations by ID. Names are shown for reading only; two stations can share a name.

---

## 7. Reproduce

Run from the project folder with `../venv/bin/python`.

```
python/04_run_sql.py 05                  # station table
python/06_check_station_stability.py     # the split check in §4.5
```

`sql/05_station_rain_response.sql` writes
`data/results/05_station_rain_response.csv`, one row per station, sorted by
rides lost per wet day. Change the 1 mm rule or the 20,000-ride cut and the
numbers move.
