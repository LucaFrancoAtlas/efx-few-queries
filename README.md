# Exact query bounds for EFX with at most two exceptions per agent

Luca Franco · research draft, 30 December 2026

**[Read the paper (PDF, 8 pages)](paper/EFX.pdf)**

How many questions are needed to divide indivisible goods fairly (EFX, envy-free up to any good) when every agent values all but at most two goods at a personal maximum? The positions of the exceptions are unknown and may overlap across agents.

| Theorem | Goods | Range | Rounds | Questions | Exact minimum |
|---|---|---|---|---|---:|
| 1 | 2n + 1 | n ≥ 4 | one | yes/no or sums | 2n − 2 |
| 2 | 3n + 1 | n ≥ 4 | one | yes/no or sums | 2n − 2 |
| 3 | 2n + 2 | n ≥ 3 | one | sums | 2n − 2 |
| 4 | 2n + s | n ≥ 3, 2 ≤ s ≤ n | adaptive | yes/no | 2n − s |
| 4 | 6 | n = 2 | adaptive | yes/no | 3 |

"One round" means that all questions are fixed before the first answer arrives.

## Status

- **Not peer reviewed.** No expert has checked the results yet.
- We are not aware of earlier work with these three one-round bounds together. Whether they are new is unresolved. Pointers to prior work are very welcome.
- Theorems 1 and 4 have written proofs. Theorems 2 and 3 use finite computer checks for n = 5, 6 and 3 ≤ n ≤ 7. The remaining cases have written proofs.
- Open: can yes/no questions replace sums in Theorem 3?

## How this was made

The author directed the project and contributed its starting ideas, group queries and simultaneous replies. The proofs and programs were largely produced by AI systems (ChatGPT and Claude), which also checked each other's work with separately written implementations.

## Recompute the checks

Python 3.10 or newer and a C++17 compiler are enough. No packages are needed.

```sh
python3 -B verify.py
```

A complete run ends with `PASS. All requested runs completed and matched.` Any other ending means that the checks are incomplete, not that a case is proven either way.

| Folder | Content |
|---|---|
| `paper/` | PDF and LaTeX source |
| `bases/` | small plans for Theorem 3 with a full list of allocations |
| `checks/` | reservation rule, column facts, adaptive table and error probes |
| `groups/` | independent C++ audit of all groups up to h = 11 |
| `results/` | reference output |

## Feedback

Found a gap, a mistake or an earlier source? Please open an issue. Thank you!
