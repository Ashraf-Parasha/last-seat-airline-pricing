"""Data for the report figures (pgfplots). Uses the same assumptions as last_seat.py without modifying it."""
from math import exp, lgamma, log
import numpy as np

C, P_LOW, P_FULL, LAM = 180, 80, 250, 45
pmf = lambda k: exp(-LAM + k * log(LAM) - lgamma(k + 1))
prob_at_least = lambda x: 1 - sum(pmf(k) for k in range(x))          # P(D >= x)

# Poisson distribution of full-fare demand
with open("poisson.dat", "w") as f:
    f.write("k p\n" + "".join(f"{k} {pmf(k):.6f}\n" for k in range(15, 81)))

# Bid price: value of the x-th remaining seat = 250 * P(D >= x), plotted against seats already sold
with open("bid_price.dat", "w") as f:
    f.write("sold remaining price\n")
    for x in range(1, C + 1):
        f.write(f"{C - x} {x} {P_FULL * prob_at_least(x):.3f}\n")

# Mean revenue as a function of the number of protected seats (same 1,000 flights as last_seat.py)
rng = np.random.default_rng(0)
d_low, d_full = rng.poisson(200, 1000), rng.poisson(LAM, 1000)
def revenue(y):
    sold_low = np.minimum(d_low, C - y)
    return P_LOW * sold_low + P_FULL * np.minimum(d_full, C - sold_low)
curve = np.array([revenue(y).mean() for y in range(C + 1)])
with open("revenue.dat", "w") as f:
    f.write("y r\n" + "".join(f"{y} {r:.1f}\n" for y, r in enumerate(curve)))

# Figures quoted in the text
for x in (1, 10, 20, 30, 40, 45, 47, 48, 49, 50, 55, 60, 70):
    print(f"x={x:3d}  P(D>={x})={prob_at_least(x):.4f}  bid price={P_FULL * prob_at_least(x):7.2f}")
r0, r48 = revenue(0), revenue(48)
print("best", curve.argmax(), "fcfs", r0.mean(), r0.std(), "prot", r48.mean(), r48.std(),
      "P(prot<fcfs)", (r48 < r0).mean(), "min prot", r48.min(), "E[min(D,48)]", np.minimum(d_full, 48).mean())
print("E[D]", LAM, "P(D<=35)", 1 - prob_at_least(36), "P(D>=55)", prob_at_least(55), "P(D>48)", prob_at_least(49))
