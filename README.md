# NBA Underpaid

Which NBA players are over- or underpaid relative to their on-court production?

**By:** Drew Min and Ben Hill
**Tools:** Python (pandas), SQL (SQLite), Jupyter

## Data
- 2025–26 per-game stats and 2026–27 salaries from [Basketball-Reference](https://www.basketball-reference.com)

## Progress
- [x] Clean stats: one row per player, 20+ games and 15+ min/game (350 players)
- [x] Clean salaries and join to stats in SQL on player ID (320 players matched)
- [ ] Production metric: Game Score on a per-36-minute basis
- [ ] Model: predicted vs. actual salary
- [ ] Charts and findings

## Limitations
- Stats are from 2025–26 and salaries from 2026–27, so this measures who is underpaid now based on last season.
- Players with no 2026–27 contract listed (e.g., Jaden Ivey, Russell Westbrook) are excluded.
