# NBA Underpaid

Which NBA players are over- or underpaid relative to their on-court production?

**By:** Drew Min and Ben Hill
**Tools:** Python (pandas, scikit-learn, matplotlib, plotly), SQL (SQLite), Jupyter

## Key findings

- **Production explains 44% of salary.** For the 262 players on market contracts, a straight line predicts salary from per-36 Game Score: `Salary ($M) = -20.51 + 2.64 × GmSc36`, R² = 0.441. One extra point of per-36 Game Score is worth about $2.6M.
- **Most overpaid:** Paul George (+$32.9M above the line), Zach LaVine (+$31.3M) and Jaren Jackson Jr. (+$27.9M).
- **Most underpaid:** LeBron James (−$27.1M), Marvin Bagley III (−$24.5M) and DeMar DeRozan (−$22.0M). Most of this list is on minimum contracts.
- **Rookie deals are the biggest bargains.** 48 of the 58 first-round picks on rookie-scale contracts earn less than the market line predicts. Victor Wembanyama is the largest gap of anyone in the data (−$35.3M).
- **Draft position is a weak guide to production.** Among rookie-scale players, draft pick explains only 20% of the variation in per-36 Game Score (R² = 0.195).

![Market contracts: salary vs. per-36 Game Score](charts/market_contracts.png)

## Most over- and underpaid (market contracts)

Residual = actual salary − predicted salary, in $ millions.

| Most overpaid | Team | GmSc36 | Salary | Residual |
|---|---|---|---|---|
| Paul George | PHI | 15.8 | 54.1 | +32.9 |
| Zach LaVine | SAC | 14.5 | 49.0 | +31.3 |
| Jaren Jackson Jr. | 2TM | 15.8 | 49.0 | +27.9 |
| Anthony Davis | DAL | 20.2 | 58.5 | +25.7 |
| Devin Booker | PHO | 20.0 | 57.1 | +25.0 |

| Most underpaid | Team | GmSc36 | Salary | Residual |
|---|---|---|---|---|
| LeBron James | LAL | 19.5 | 3.9 | −27.1 |
| Marvin Bagley III | 2TM | 18.0 | 2.4 | −24.5 |
| DeMar DeRozan | SAC | 17.0 | 2.4 | −22.0 |
| Nikola Vučević | 2TM | 16.8 | 2.4 | −21.4 |
| Cam Spencer | MEM | 16.7 | 2.4 | −21.2 |

## Adding minutes per game

The first model ignores playing time, so a second one adds minutes per game (MP) for the same 262 market-contract players.

| Model | Equation: Salary ($M) = | R² |
|---|---|---|
| 1. Production only | −20.51 + 2.64 × GmSc36 | 0.441 |
| 2. Production and minutes | −38.97 + 1.64 × GmSc36 + 1.29 × MP | 0.607 |

| Most underpaid (model 2) | Team | MP | GmSc36 | Salary | Residual |
|---|---|---|---|---|---|
| LeBron James | LAL | 33.2 | 19.5 | 3.9 | −32.1 |
| DeMar DeRozan | SAC | 31.2 | 17.0 | 2.4 | −26.9 |
| Kevin Porter Jr. | MIL | 33.2 | 17.5 | 7.8 | −24.8 |
| Deni Avdija | POR | 33.3 | 20.4 | 13.1 | −24.4 |
| Ryan Rollins | MIL | 32.1 | 15.3 | 4.0 | −23.6 |

Marvin Bagley III, Nikola Vučević and Cam Spencer drop out of the original top five, though Vučević is still sixth. Six players leave the original top ten: Bagley, Spencer, Gary Payton II, Brandon Williams, T.J. McConnell and Luka Garza. All six played under 24 minutes per game.

Among players with similar per-36 Game Scores, each extra minute per game goes with about $1.3M more salary. This is a pattern, not cause and effect: teams may pay more for players who play more, but they may also play their highest-paid players more.

## Rookie contracts

First-round picks are paid on a fixed scale set by draft slot, so they are kept out of the market line and compared against it afterward.

| Biggest rookie-scale bargains | Team | GmSc36 | Salary | Residual |
|---|---|---|---|---|
| Victor Wembanyama | SAS | 27.6 | 16.9 | −35.3 |
| Kel'el Ware | MIA | 18.5 | 4.7 | −23.7 |
| Keyonte George | UTA | 19.3 | 6.6 | −23.7 |
| Donovan Clingan | POR | 18.2 | 7.5 | −20.0 |
| Isaiah Collier | UTA | 15.2 | 2.8 | −16.8 |

![Rookie contracts vs. the market line](charts/rookie_contracts.png)

A second regression predicts per-36 Game Score from draft pick. Furthest above their draft slot: Wembanyama (+12.3), Keyonte George (+6.5), Kel'el Ware (+5.7). Furthest below: Drake Powell (−4.5), Cody Williams (−3.9), Zaccharie Risacher (−3.8). The 2023 class averages above the line and the 2025 class below it, since older players have had more time to develop.

![Draft pick vs. per-36 Game Score](charts/draft_value.png)

## Data

- 2025–26 per-game stats and 2026–27 salaries from [Basketball-Reference](https://www.basketball-reference.com)
- 2023–2025 first-round picks from Wikipedia's NBA draft pages, matched to Basketball-Reference player IDs

## Method

1. **Clean stats:** one row per player (season totals for traded players), at least 20 games and 15 minutes per game: 350 players.
2. **Merge in SQL:** clean the salary file, load both tables into SQLite and INNER JOIN on player ID: 320 players matched. A LEFT JOIN lists the 30 without a 2026–27 salary (e.g. Russell Westbrook, Jaden Ivey).
3. **Production metric:** John Hollinger's Game Score, built from season totals and scaled to 36 minutes.
4. **Split contracts:** 58 rookie-scale players vs. 262 market contracts.
5. **Model:** linear regression of salary on per-36 Game Score (market contracts only), then residuals for every player. A separate regression of Game Score on draft pick for rookies.

Full results for all 320 players are in [`data/results.csv`](data/results.csv); the code is in [`notebooks/analysis.ipynb`](notebooks/analysis.ipynb).

## Limitations

- Minimum and maximum contracts also cap pay and are still in the market group; several of the most underpaid players are on minimum deals.
- Per-36 scoring treats a bench player like a starter, but teams also pay for minutes.
- Dollar residuals favor big contracts, and the line predicts negative salaries for the lowest scores.
- Production is from 2025–26 and salary is for 2026–27, so injuries and aging are not captured.
- Game Score only sees the box score, so it underrates defenders.
- The draft analysis only includes first-round picks who met the games and minutes cutoff.

## Next steps

- Add minutes and age to the model, and try advanced stats (BPM, Win Shares) for defense.
- Extend the model into a predictor for the 2027 free-agent class.
