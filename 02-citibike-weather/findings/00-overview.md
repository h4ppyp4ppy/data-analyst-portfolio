# Overview — what this project does, in plain words

New here? Read this page first. It takes about four minutes. The detailed work is in
[Finding 01](01-rain-and-ridership.md), [Finding 02](02-station-level-rain.md) and
[Finding 03](03-rain-by-bike-type.md).

---

## 1. The question

Citi Bike is New York's shared bicycle service. You take a bike from a dock and leave it at
another dock. The company publishes a file of every trip: when it started, where, which kind of
bike, and whether the rider had a pass.

The project asks one question:

> **Does the weather change how many people ride?**

The short answer is yes, and the size of the effect is not the same for every rider, every place
or every bike.

## 2. The data

- Source: the Citi Bike trip files, open to the public. Weather from the Open-Meteo archive.
- Period: April to September 2025. 183 days.
- Size: **28,206,527 trips**.
- Weather: one daily rain total and one daily mean temperature for New York.

Two words used everywhere in this project:

- **Wet day** — a day with 1 mm of rain or more. Of the 183 days, 68 are wet and 115 are dry.
- **Month matched** — the trip file grows through the season. April has about 124,000 rides a
  day and September about 176,000, so a plain wet-day average would mix the rain with the
  season. The station result and the bike-kind result compare each station or bike kind with
  its own dry days **in the same month**. That way the season cancels out. The temperature
  control in Finding 01 compares days in the same temperature band instead.

## 3. What we found

**Finding 01 — rain costs about 15% of the rides, and leisure riders leave first.**

On a wet day the city has 138,323 rides on average, against 163,482 on a dry day. That is a
drop of 15.4%. Cool weather is not the reason: a wet day is only 0.8 °C cooler than a dry one,
and holding temperature fixed still leaves a drop of 13.7%.

The drop is not even. Casual riders, who buy a single ride or a day pass, lose 23.9% of their
rides. Members, who hold a yearly pass, lose 13.2%. Weekends lose 18.3% and weekdays 14.6%.

The common guess is that commuters suffer most, because they have a fixed trip to make. The data
says the opposite. People who must travel still travel. People riding for fun stay home.

**Finding 02 — the loss is largest at the waterfront and smallest at the office.**

Every station lost rides, but not by the same amount. The median station lost 13.3%. The range
runs from 2.7% to 35.6%. Seven of the ten biggest losses are along the Hudson River, where people
ride for the ride itself. The ten smallest are offices and homes: Park Avenue, Madison Avenue,
Astoria, Greenpoint.

Rider mix explains much of this. Stations with few casual riders lose about 11%. Stations with
many casual riders lose about 17%. One station's exact rank is noisy, so the result is reported
in groups, not as a league table.

**Finding 03 — e-bikes keep more of their rides in the rain than classic bikes.**

The city has classic bikes and pedal-assist e-bikes, and e-bikes carry 70.2% of all trips. Rain
costs classic-bike rides 18.1% and e-bike rides 13.4%. The gap is 4.7 points, and it appears in
every split the project tried: inside member trips, inside casual trips, and in both halves of
the season.

The gap is widest on weekdays (5.6 points) and almost gone at the weekend (1.8 points). The cause
is not in the file. An e-bike costs more per minute, which is one likely reason, but the trip
data has no prices and no record of the bikes left at each dock.

## 4. What this project does not claim

- **Six months of one year.** No trend across years, and no winter.
- **No cause.** The file shows what happened, not why. Price, effort, habit and bike supply are
  not measured.
- **One weather station for the whole city.** Rain is local. A storm can soak one shore and miss
  another.
- **Rides, not people.** One person riding twice counts twice.
- **A wet day can be a short storm.** A hot day with one downpour counts as wet.
- **No claim about comfort or safety.** The file says a trip happened; it says nothing more.

## 5. How to read the rest

| If you want to | Open |
|---|---|
| Understand the project setup and the SQL | [../README.md](../README.md) |
| See the rain result and the temperature control | [Finding 01](01-rain-and-ridership.md) |
| See the map of losses, station by station | [Finding 02](02-station-level-rain.md) |
| See classic bikes against e-bikes | [Finding 03](03-rain-by-bike-type.md) |
| Look at the four charts | [figures/](figures/) |
| See the raw sources and the fetch steps | [../README.md](../README.md) §2 and §4 |
| Re-run the analysis | `python/` — scripts run in number order; see [../README.md](../README.md) §4 |

Each finding ends with a "Reproduce" section that names the SQL file behind every table, so any
number on this page can be checked against `data/results/`.
