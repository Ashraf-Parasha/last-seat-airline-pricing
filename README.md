# At what optimal price should the last seats on a plane be sold?

**Airline yield management: Littlewood's rule, derived analytically and verified by simulation.**
Operations research · probability (Poisson distribution) · Monte Carlo simulation · Python, NumPy, Manim

![Mean revenue as a function of the number of protected seats](figures/revenue_threshold.png)

📄 [PDF report (7 pages)](last_seat_report.pdf) · 🎬 [Explainer video](last_seat_video.mp4) · 🇫🇷 [French version of this project](https://github.com/Ashraf-Parasha/dernier-siege-avion)

## Research question

A 180-seat A320 is sold at two fares: €80 for customers who book early, €250 for those who book late. If the airline sells
everything at the low fare, it fills the aircraft but then has to turn away customers willing to pay €250. **Above what
price should a seat be sold, and how many seats should be kept for the full fare?**

## One-line answer

A seat is worth its opportunity cost, the **bid price** `π(x) = 250 × P(D_full ≥ x)` when `x` seats remain. The low fare is
only profitable while more than **48 seats** remain: protecting these 48 seats raises the mean revenue of the flight by
**47.9%**.

## Data and assumptions

A modelling project with no external dataset. The parameters are realistic for a short-haul flight:

- full-fare demand ~ Poisson(45), low-fare demand ~ Poisson(200);
- all low-fare customers book before the full-fare customers;
- no cancellations, no overbooking, no competition.

## Method

1. **Littlewood's rule (1972).** One more seat is protected as long as `250 × P(D_full ≥ y) > 80`.
   Under Poisson(45), the expected value of a seat is €86.7 with 48 seats left and €73.7 with 49 seats left, rounded to the nearest tenth of a euro. The €80 fare lies between the two, so **48 seats are protected**.
2. **Bid-price schedule.** Value of the x-th remaining seat, from €0 (empty aircraft) to about €250 (last seat).
3. **Verification by simulation.** 1,000 simulated flights (then 100,000), sweep over all 181 possible protection levels,
   comparison with the first-come, first-served policy.

## Results

| Indicator | Value |
|---|---|
| Littlewood protection level (theory) | **48 seats out of 180** |
| Best simulated level (1,000 flights / 100,000 flights) | 48 / 48 |
| Mean revenue, first come, first served | €14,472 |
| Mean revenue, 48 protected seats | €21,411 |
| Gain | **+47.9%** (+11.1% if low-fare demand drops to 150) |

The simulated maximum falls exactly on the theoretical level: the analytical rule is sufficient, with no numerical
optimisation required.

## Limitations

- Two fare classes and independent demands; in practice, customers switch from one fare to the other.
- Strict arrival order (low fare first); dynamic models (dynamic programming) relax this assumption.
- No cancellations or overbooking, which weigh heavily on the actual revenue of a flight.

## Reproduce

```bash
pip install -r requirements.txt
python last_seat.py              # Littlewood computation, simulation, figure, results.json
```

Video (optional, Manim):

```bash
python music.py 330              # synthesised ambient soundtrack -> music_pad.wav (not versioned, 55 MB)
manim -qh --frame_rate 30 -o last_seat_video scene_seat.py Explainer
```

Report: `cd report && python data.py && pdflatex report.tex` (pgfplots figures, shared style `report-ash.sty`).

## Repository structure

| File | Role |
|---|---|
| `last_seat.py` | Littlewood's rule, simulation, sweep over protection levels, figure (about 50 lines, NumPy) |
| `scene_seat.py` | Manim explainer video (English by default, `VIDEO_LANG=fr` for French) |
| `music.py` | Video soundtrack, synthesised with NumPy (royalty-free) |
| `last_seat_video.mp4` | 5 min 32 s video, subtitled, no voice-over |
| `last_seat_report.pdf`, `report/` | 7-page report and its LaTeX source |

## Reference

K. Littlewood (1972), *Forecasting and control of passenger bookings*, AGIFORS Symposium.

---

Bilal Ashraf · Master's Degree in Mathematical Engineering, Université Côte d'Azur
