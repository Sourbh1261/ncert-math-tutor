# Decimal-tolerance rule: proposal (nothing has been changed)

## Proposed rule (one rule for every numeric key)

A number in an answer **matches** the key value `k` if `|a - k| <= max(0.1% of |k|, half a unit in the last printed decimal place of k)`.
An answer is numerically correct when every number in the key is matched by some number in the final answer. This covers:
* rounding differences (1847.85 vs 1847.83 is 0.001 %: matches);
* the value of pi used (22/7 vs 3.14 is 0.05 %: matches; 3.1416 vs 3.14 is 0.05 %);
* rounding to the key's own precision (a key of 75.9 accepts 75.9 +- 0.05, or +- 0.1 % if larger).
It does not cover: 161.90 vs 162.68 (0.48 %: the question fixes sqrt(3) = 1.7, so the answer used another value: **no match**),
21980 vs 22000 (0.09 %: matches, but the answer shows an arithmetic slip rather than a different pi: the rule would accept it, you may prefer a
stricter 0.05 %), 57.0875 vs 57.19 (0.18 %: no match), 189.37 vs 189.97 (0.32 %: no match).
Partial credit (p) is unchanged: the rule only decides whether a given number counts as equal to the key's number.

Scope of this scan: `known_all.json` entries whose key and answer contain only plain numbers (integers, decimals, simple fractions), at most 3 numbers in the key.
Assessable entries: 2299. Not assessable (pi, square roots, algebra, words, 4 or more numbers): 7144 (not touched by any numeric rule).

## A. Currently incorrect or partial, would become numerically matching under the rule (10 entries)

| question | current | key | answer |
|---|---|---|---|
| CH1_Q010 | i | LCM = 11339; HCF = 1 | hcf = 1, lcm = 11349 |
| CH1_Q010 | i | LCM = 11339; HCF = 1 | ** hcf = 1, lcm = 11349 |
| CH13_Q002 | i | Rs. 545.20. | final answer: the mean daily wages of the workers of the factory is 54 |
| CH13_Q004 | i | 75.9 | 75.83 |
| CH12_Q015 | i | 892.26 kg. | 892.032 kg |
| CH13_Q002 | i | Rs. 545.20. | 544.8 |
| CH13_Q004 | i | 75.9 | final answer: 75.83 |
| CH1_Q012 | i | 22338 | 22354 |
| CH1_Q012 | i | 22338 | 22340 |
| CH13_Q002 | i | Rs. 545.20. | final answer: 544.8 |

## B. Currently correct, key and answer each contain exactly one number, and the answer would NOT match (5 entries)

A hit here means the current label is more generous than the rule. These need a decision; none is changed.

| question | current | key | answer |
|---|---|---|---|
| CH13_Q007 | c | 0.099 ppm | 0.10 |
| CH11_Q013 | c | Rs. 162.68. | rs. 162.46 |
| CH11_Q013 | c | Rs. 162.68. | 161.896 |
| CH13_Q007 | c | 0.099 ppm | 0.1 |
| CH13_Q007 | c | 0.099 ppm | final answer: the mean concentration of so₂ in the air is 0.10 ppm. |

## Notes

* CH3_Q009 'consistent and coincident' stays **incorrect** (no change proposed): the lines 4/3 x + 2/3 y = 8 (that is 2x + y = 12) and 2x + 3y = 12 intersect at (6, 0).
  The question as stored is (4/3)x + (2/3)y = 8, which multiplies to 2x + y = 12.
* The new-run answers labelled by hand in the context phase that the rule would touch: CH13_Q012 '1847.85' (already labelled c, consistent with the rule) and CH12_Q007 '21980' (labelled p; the rule at 0.1 % would make that number match).
* No label was changed by this scan.