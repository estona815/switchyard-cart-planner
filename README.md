# Switchyard

**What does one minute of guaranteed response time cost?** In this synthetic workshop at an even demand mix, tightening the longest wait from five minutes to four adds just six seconds to the average call. For a west-heavy shift the same guarantee costs 39 seconds per call relative to the fastest average. Both differences are model predictions.

## Try it in 45 seconds

Download this repository using Code → Download ZIP, unzip and open **index.html** in a modern browser. It is a self-contained offline simulation. No sign-in, dependencies, random inputs or external requests are needed to run it.

1. Start with the four-minute rule and switch to **No restrictions** and **50 / 50**, the carts wait at B and F. Mean travel is 2.30 minutes and station D waits five minutes.
2. Select **All stations ≤ 4 min**. Only C and F qualify. The mean rises to 2.40 minutes. Inspect the seven station waits below the map.
3. Keep that rule and click **West**. The mean rises to 2.70 minutes versus 2.05 for unrestricted A and E. Click **East** and the guarantee costs nothing extra.
4. Try **Station D ≤ 2 min** or **Keep A or E in place**. Compare the best sites for a known mix to the fixed pair recommended for an unknown shift.

## Decision and assumptions

Two identical carts start at distinct sites among seven stations on a straight production line. A call is served immediately by the nearer cart, which returns before the next call. Count only outbound travel. Changing direction has no cost. Positions are travel minutes from A, so the absolute difference of positions gives travel time.

| Synthetic input | A | B | C | D | E | F | G |
|---|---:|---:|---:|---:|---:|---:|---:|
| Position | 0 | 2 | 4 | 7 | 11 | 15 | 18 |
| West-heavy calls per 100 | 30 | 15 | 10 | 15 | 15 | 10 | 5 |
| East-heavy calls per 100 | 5 | 5 | 10 | 10 | 15 | 25 | 30 |

For sites i and j, let d[k] be the smaller of |x[k] − x[i]| and |x[k] − x[j]|. Given a share p from the east-heavy pattern, minimize the mean C(p) = Σ ((1−p)W[k] + pE[k])d[k] / 100 over the feasible pairs. Each assignment minimizes a separate nonnegative term, so nearest dispatch is optimal. Checking all 7 choose 2 pairs is exhaustive.

For a shift with unknown p, minimize the largest loss versus an operator who knows p but follows the same rule. For any pair a its regret is max over feasible b of C_a(p) − C_b(p). Each difference is affine and attains a maximum at 0 or 1. We can therefore check only two endpoints to compute worst regret exactly. This proof covers the whole interval, even though the controls advance in steps of 0.1 percentage point.

| Rule | Feasible pairs | Fixed choice | Max regret (min/call) | Longest wait (min) |
|---|---:|---|---:|---:|
| Unrestricted | 21 | B + F | 0.25 | 5 |
| Four-minute coverage | 1 | C + F | 0.00 | 4 |
| Two minutes to D | 6 | D + F | 1.35 | 7 |
| Retain at least one of A and E | 11 | A + F | 0.45 | 7 |

Zero regret under the four-minute rule reflects having just one feasible option. The additional cost shown under the map compares against the unrestricted minimum instead. The distinction matters when deciding whether to impose a rule. If D must be served within two minutes, a cart must sit at D itself. The other cart cannot cover both endpoints in four minutes. These two guarantees cannot both be kept with two carts.

## Could three minutes work?

For a four-minute limit, A requires a site in {A,B,C} and G requires a site in {F,G}. D forces the western site to C. E forces the eastern site to F. These two sites give waits 4, 2, 0, 3, 4, 0, 3. This also proves no two-cart layout can meet a stricter limit. For three minutes the separated stations A, D and G require distinct carts. E needs its own cart because its nearest neighbors are four minutes away. Four carts at B, D, E and F suffice. The simulation independently enumerates all 127 nonempty site subsets for limits of two through five minutes.

## Checks and limitations

For B and F the waits are 2, 0, 2, 5, 4, 0, 3 minutes. Both weighted totals are 230 per 100 calls. Unrestricted endpoint minima are 205 and 210, giving maximum regret of 0.25 minutes. Switch points are 5/39 and 2/3. The interface uses exact comparisons before rounding.

Optional audit: run `python3 verify.py` with Python 3.9+, Playwright for Python and Chromium already installed. This independent calculation examines 128 dispatch assignments per pair for both endpoint patterns. It checks the JavaScript recommendation, regret and opportunity cost for each rule at 1,001 mixes, then checks displayed results and table values at three screen widths. The playable model does not depend on the audit environment.

No measurements from an actual factory were used. Overlapping calls, cart replenishment, blocked paths, asymmetric travel or demand outside this family can change the best placement. A field study would need dispatch logs and route timing before making operational decisions.

## Credits

Original synthetic scenario for the Global Mathematical Modeling & Innovation Challenge, Optimization & Decision Science track. The participant set the four-minute limit for every station to address the risk of a production stoppage. This is a design requirement, not a measured shutdown threshold. The method combines weighted two-median placement and minimax regret using the definitions above. No third-party code or data is embedded in the simulation. OpenAI ChatGPT / Codex generated the initial scenario, mathematics, HTML/CSS/JavaScript, SVG visualization, Python audit and English text. Verification used a hand calculation, exhaustive assignment checks and offline browser execution.
