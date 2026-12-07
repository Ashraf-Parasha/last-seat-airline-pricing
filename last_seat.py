"""How many seats should be protected for the full fare? Littlewood's rule versus simulation."""
import json
from math import exp, factorial
import numpy as np
import matplotlib.pyplot as plt

C, P_LOW, P_FULL = 180, 80, 250   # A320 capacity, low fare and full fare in euros
LAM_FULL, LAM_LOW = 45, 200       # mean demands (Poisson)
N_FLIGHTS, SEED = 1000, 0             # number of simulated flights, random seed

def prob_at_least(y, lam):
    """P(D >= y) for D ~ Poisson(lam)."""
    return 1 - sum(exp(-lam) * lam**k / factorial(k) for k in range(y))

# 1. Littlewood: protect the y-th seat as long as P_FULL * P(D >= y) > P_LOW
y_theo = 0
while P_FULL * prob_at_least(y_theo + 1, LAM_FULL) > P_LOW:
    y_theo += 1

# 2. Simulation: low-fare customers book first, full-fare customers afterwards
def revenue(y, n_flights, lam_low=LAM_LOW, seed=SEED):
    """Revenue of each simulated flight when y seats are protected for the full fare."""
    rng = np.random.default_rng(seed)               # same flights for every protection level
    d_low, d_full = rng.poisson(lam_low, n_flights), rng.poisson(LAM_FULL, n_flights)
    sold_low = np.minimum(d_low, C - y)            # low-fare requests are refused beyond C - y
    sold_full = np.minimum(d_full, C - sold_low)
    return P_LOW * sold_low + P_FULL * sold_full

levels = np.arange(C + 1)
curve = np.array([revenue(y, N_FLIGHTS).mean() for y in levels])
curve_big = np.array([revenue(y, 100_000, seed=1).mean() for y in levels])
y_sim, y_big = int(levels[curve.argmax()]), int(levels[curve_big.argmax()])

# 3. Comparison with first come, first served (y = 0)
fcfs, prot = revenue(0, N_FLIGHTS), revenue(y_theo, N_FLIGHTS)
gain = 100 * (prot.mean() / fcfs.mean() - 1)
gain_150 = 100 * (revenue(y_theo, N_FLIGHTS, 150).mean() / revenue(0, N_FLIGHTS, 150).mean() - 1)

res = dict(y_littlewood=y_theo, y_simulated_1000=y_sim, y_simulated_100000=y_big,
           revenue_fcfs=round(fcfs.mean()), revenue_protected=round(prot.mean()),
           gain_pct=round(gain, 1), gain_pct_if_low_demand_150=round(gain_150, 1),
           revenue_gap_simulated_vs_theory=round(curve[y_sim] - curve[y_theo]))
print(json.dumps(res, indent=2))
json.dump(res, open("results.json", "w"), indent=2)

plt.figure(figsize=(7, 3.6))
plt.plot(levels, curve / 1e3, color="#0aa", label="1,000 simulated flights")
plt.plot(levels, curve_big / 1e3, color="#555", lw=0.8, ls="--", label="100,000 flights")
plt.axvline(y_theo, color="#c0c", label=f"Littlewood: {y_theo} seats")
plt.xlabel("Seats protected for the full fare"); plt.ylabel("Mean revenue per flight (k€)")
plt.legend(); plt.grid(alpha=.3); plt.tight_layout()
plt.savefig("figures/revenue_threshold.pdf"); plt.savefig("figures/revenue_threshold.png", dpi=200)
