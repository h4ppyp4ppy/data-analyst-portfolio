# Overview — what this project does, in plain words

New here? Read this page first. It takes about four minutes. The detailed work is in
[Finding 01](01-precinct-47-noise-anomaly.md) and [Finding 02](02-borough-closure-time-analysis.md).

---

## 1. The question

New York City runs a phone and web line called 311. People use it to report problems: a noisy
neighbour, a car parked illegally, no heat in an apartment. Each report gets a ticket, and the
ticket is closed at some later time.

The project asks one question:

> **Are some boroughs slower than others at closing these tickets?**

That question sounds simple and is not. The answer below shows why.

## 2. The data

- Source: NYC Open Data, the public 311 dataset.
- Period: January 2025 only.
- Three problem types: `Noise - Residential`, `Illegal Parking`, `HEAT/HOT WATER`.
- All five boroughs: Bronx, Brooklyn, Manhattan, Queens, Staten Island.
- Size: 181,204 tickets.

Two words used everywhere in this project:

- **Closure time** — the hours between a ticket being created and the moment the city recorded it
  as closed. It is a timestamp, not proof that the problem was fixed.
- **Median** — the middle value. If five tickets take 1, 2, 3, 10 and 90 hours, the median is 3
  hours and the mean is 21 hours. One slow ticket moves the mean a lot and the median very little,
  so the median is the headline number here.

## 3. What we found

**Finding 01 — one precinct breaks the Bronx noise data.**

About 43,000 `Noise - Residential` tickets were filed against Precinct 47 in the Bronx between 1 and
13 January 2025. That is 93.6% of all noise tickets in the borough for those days, about one every
26 seconds, spread evenly across all 24 hours of the day. Real complaints follow the clock: quiet at
4 a.m., busy in the evening. These do not. Another 16-hour burst appears on 24–25 January with the
same shape. It looks like one automated source, not thousands of residents. The records are kept in
the data, but every Bronx noise result is reported with and without them.

**Finding 02 — the borough ranking is mostly about what people complain about, not how fast the
city works.**

On raw numbers, Manhattan's median closure time is 25.13 hours and Staten Island's is 1.65 hours —
Manhattan looks 15 times slower. But 59.5% of Manhattan's tickets are heat complaints, and heat
takes far longer to close than parking or noise. Compare like with like, and the gap mostly goes
away: Manhattan drops to 3.16 hours, and the spread across the five boroughs narrows from 23.5
hours to 8.0 hours.

So the honest answer is: **most of the borough difference is complaint mix.** It is not a league
table of who works fastest.

Two smaller gaps survive that comparison, and the project reports them without claiming to explain
them: Manhattan's heat tickets close slower than the Bronx's (65.58 h against 35.78 h), and Bronx
noise stays somewhat slower even after the precinct is removed.

## 4. What this project does not claim

- **One month of data.** No trend, no season, no year-over-year statement.
- **No significance testing.** Differences are described, not proven.
- **No cause.** The data cannot say why a type or a borough is slower. Staffing, dispatch rules and
  housing stock are not in the file.
- **No per-person rates.** The extract has no population counts, so a bigger borough is not
  automatically a busier one.
- **No "resolved" claim.** A closed ticket is a closed ticket.

## 5. How to read the rest

| If you want to | Open |
|---|---|
| Understand the project setup and scope | [../README.md](../README.md) |
| See the evidence of the data problem | [Finding 01](01-precinct-47-noise-anomaly.md) |
| See the borough comparison | [Finding 02](02-borough-closure-time-analysis.md) |
| Look at the six charts | [figures/](figures/) |
| Check where the data comes from | [../data/README.md](../data/README.md) |
| Re-run the analysis | `python/` — scripts run in number order; see `../data/README.md` §7 |

The two findings end with a "Reproduce" section: each table is mapped to the script section that
prints it, so any number can be checked.
