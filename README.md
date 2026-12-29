# NBA Underpaid

Which NBA players are over- or underpaid relative to their on-court production?

### 🏀 [Try the live app](https://nba-underpaid-spn26pj7cneys9s5wzcjjd.streamlit.app)

We built an interactive Streamlit app on top of our model. Look up any of the 320 players to see their actual vs. predicted salary, or rank them by most over- or underpaid. No install needed.

**By:** Drew Min and Ben Hill (worked on all parts together, commit history does not reflect contributions)

**Tools:** Python (pandas, scikit-learn, matplotlib, plotly), SQL (SQLite), Jupyter, Streamlit

## Key findings

- **Production and minutes explain 61% of the variation in salary.** Production alone explains 44%; adding minutes per game raises R² from 0.441 to 0.607 (262 market contracts).
- **Most overpaid:** Paul George (+$27.5M), Stephen Curry (+$24.7M) and Anthony Davis (+$23.8M).
- **Most underpaid:** LeBron James (−$32.1M), DeMar DeRozan (−$26.9M) and Kevin Porter Jr. (−$24.8M). LeBron and DeRozan are on deals under $4M.
- **Rookie deals are big bargains.** 48 of the 58 first-round picks on rookie-scale contracts earn less than the production-only model predicts. Victor Wembanyama has the largest gap in that model (−$35.3M).
- **Draft position is a weak guide to production.** Among rookie-scale players, draft pick explains only 20% of the variation in per-36 Game Score (R² = 0.195).

## The two salary models

Both are linear regressions fit on the same 262 market-contract players. GmSc36 is Game Score per 36 minutes, and MP is minutes per game.

| Model | Equation: Salary ($M) = | R² |
|---|---|---|
| 1. Production only | −20.51 + 2.64 × GmSc36 | 0.441 |
| 2. Production and minutes | −38.97 + 1.64 × GmSc36 + 1.29 × MP | 0.607 |

Among players with similar per-36 Game Scores, each extra minute per game goes with about $1.3M more salary. This is a pattern, not cause and effect: teams may pay more for players who play more, but they may also play their highest-paid players more.

## Most over- and underpaid (model 2, market contracts)

Residual = actual salary − predicted salary. Salaries and residuals are in $ millions. Teams are from 2025–26, the season the stats cover, so some players have since moved.

![Model 2: predicted vs. actual salary](charts/model2_predicted_vs_actual.png)

Players above the line earn more than the model predicts, and players below it earn less.

| Most overpaid | 2025–26 team | MP | GmSc36 | 2026–27 salary | Residual |
|---|---|---|---|---|---|
| Paul George | PHI | 30.7 | 15.8 | 54.1 | +27.5 |
| Stephen Curry | GSW | 30.9 | 22.5 | 62.6 | +24.7 |
| Anthony Davis | DAL | 31.3 | 20.2 | 58.5 | +23.8 |
| Zach LaVine | SAC | 31.4 | 14.5 | 49.0 | +23.6 |
| Karl-Anthony Towns | NYK | 31.0 | 20.0 | 57.1 | +23.2 |

| Most underpaid | 2025–26 team | MP | GmSc36 | 2026–27 salary | Residual |
|---|---|---|---|---|---|
| LeBron James | LAL | 33.2 | 19.5 | 3.9 | −32.1 |
| DeMar DeRozan | SAC | 31.2 | 17.0 | 2.4 | −26.9 |
| Kevin Porter Jr. | MIL | 33.2 | 17.5 | 7.8 | −24.8 |
| Deni Avdija | POR | 33.3 | 20.4 | 13.1 | −24.4 |
| Ryan Rollins | MIL | 32.1 | 15.3 | 4.0 | −23.6 |

### What changed from model 1

Model 1 ignores playing time, so low-minute players can look more underpaid than they do once minutes are included. Its five most underpaid were LeBron James (−27.1), Marvin Bagley III (−24.5), DeMar DeRozan (−22.0), Nikola Vučević (−21.4) and Cam Spencer (−21.2).

Six players leave the underpaid top ten once minutes are added: Bagley, Spencer, Gary Payton II, Brandon Williams, T.J. McConnell and Luka Garza. All six played under 24 minutes per game.

The chart below shows model 1, with its three largest residuals in each direction labeled.

![Market contracts: salary vs. per-36 Game Score (model 1)](charts/market_contracts.png)

## Rookie contracts

First-round picks are paid on a fixed scale set by draft slot, so they are kept out of both salary models and compared against model 1 afterward.

| Biggest rookie-scale bargains (model 1) | 2025–26 team | GmSc36 | 2026–27 salary | Residual |
|---|---|---|---|---|
| Victor Wembanyama | SAS | 27.6 | 16.9 | −35.3 |
| Kel'el Ware | MIA | 18.5 | 4.7 | −23.7 |
| Keyonte George | UTA | 19.3 | 6.6 | −23.7 |
| Donovan Clingan | POR | 18.2 | 7.5 | −20.0 |
| Isaiah Collier | UTA | 15.2 | 2.8 | −16.8 |

![Rookie contracts vs. the market line](charts/rookie_contracts.png)

A separate regression predicts per-36 Game Score from draft pick. Furthest above their draft slot: Wembanyama (+12.3), Keyonte George (+6.5), Kel'el Ware (+5.7). Furthest below: Drake Powell (−4.5), Cody Williams (−3.9), Zaccharie Risacher (−3.8). The 2023 class averages above the line and the 2025 class below it, likely because older classes have had more time to develop.

![Draft pick vs. per-36 Game Score](charts/draft_value.png)

## Data

- 2025–26 per-game stats and 2026–27 salaries from [Basketball-Reference](https://www.basketball-reference.com)
- 2023–2025 first-round picks from Wikipedia's NBA draft pages, matched to Basketball-Reference player IDs

## Method

1. **Clean stats:** one row per player (season totals for traded players), at least 20 games and 15 minutes per game: 350 players.
2. **Merge in SQL:** clean the salary file, load both tables into SQLite and INNER JOIN on player ID: 320 players matched. A LEFT JOIN lists the 30 without a 2026–27 salary (e.g. Russell Westbrook, Jaden Ivey).
3. **Production metric:** John Hollinger's Game Score, estimated from per-game averages and games played, then scaled to 36 minutes.
4. **Split contracts:** 58 rookie-scale players vs. 262 market contracts.
5. **Salary models:** linear regressions of salary on per-36 Game Score (model 1) and on per-36 Game Score plus minutes per game (model 2), fit on market contracts only. Residuals are then calculated for every player.
6. **Draft model:** a separate regression of per-36 Game Score on draft pick, for rookie-scale players only.

Full results for all 320 players are in [`data/results.csv`](data/results.csv), where `Predicted` and `Residual` are model 1 and `Predicted2` and `Residual2` are model 2. In the `Team` column, `2TM` means the player was on two teams that season. The code is in [`notebooks/analysis.ipynb`](notebooks/analysis.ipynb).

## How to run

**App:** open the [live version](https://nba-underpaid-spn26pj7cneys9s5wzcjjd.streamlit.app), or run it locally from the project folder with `pip install -r requirements.txt` and then `streamlit run app.py`. The code is in [`app.py`](app.py).

**Analysis notebook:**

1. Clone the repo.
2. Install the packages: `pip install jupyter pandas scikit-learn matplotlib plotly nbformat`
3. Open `notebooks/analysis.ipynb` and run all cells.

## Limitations

- Minimum and maximum contracts also cap pay and are still in the market group; several of the most underpaid players are on minimum deals.
- Model 1 treats a bench player like a starter. Model 2 accounts for minutes, but minutes may partly reflect salary.
- Dollar residuals favor big contracts, and both models predict negative salaries for some low-production players.
- Production is from 2025–26 and salary is for 2026–27, so injuries and aging are not captured.
- Game Score only sees the box score, so it underrates defenders.
- The draft analysis only includes first-round picks who met the games and minutes cutoff.

## Next steps

- Analyze minimum contracts separately from the rest of the market group.
- Try advanced stats (BPM, Win Shares) to capture defense.
- Extend the model into a predictor for the 2027 free-agent class.
