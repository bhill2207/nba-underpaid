"""NBA salary lookup: is a player over- or underpaid for their production?

Run from the project folder with:  streamlit run app.py
"""
from pathlib import Path
import unicodedata

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DATA_FILE = Path(__file__).parent / "data" / "results.csv"
FAIR_RANGE = 5  # a gap within +/- $5M counts as "fairly paid" (our own cutoff)
COLORS = {"Overpaid": "#ec4647", "Underpaid": "#257de0", "Fairly paid": "#8a8a8a"}


def remove_accents(name):
    """Turn 'Luka Dončić' into 'Luka Doncic' so it can be typed on any keyboard."""
    letters = unicodedata.normalize("NFKD", name)
    return "".join(c for c in letters if not unicodedata.combining(c))


def get_verdict(gap):
    if gap > FAIR_RANGE:
        return "Overpaid"
    if gap < -FAIR_RANGE:
        return "Underpaid"
    return "Fairly paid"


def money(millions):
    """Format 27.46 as '$27.5M' and -3.2 as '-$3.2M'."""
    sign = "-" if millions < 0 else ""
    return f"{sign}${abs(millions):.1f}M"


@st.cache_data
def load_data():
    """Load the notebook's results. Predicted2 and Residual2 are from model 2."""
    df = pd.read_csv(DATA_FILE)
    df = df.rename(columns={"Predicted2": "PredictedM", "Residual2": "Gap"})
    df["Verdict"] = df["Gap"].apply(get_verdict)
    df["Contract"] = df["RookieScale"].map({True: "Rookie scale", False: "Market"})
    df["Team"] = df["Team"].replace("2TM", "Two teams")
    df["SearchName"] = df["Player"].apply(remove_accents)
    return df.sort_values("SearchName")


def salary_chart(df, player):
    """Predicted vs. actual salary for everyone, with one player highlighted."""
    others = df[df["Player"] != player["Player"]]
    low, high = df["PredictedM"].min() - 2, df["PredictedM"].max() + 2
    hover = ("<b>%{customdata[0]}</b><br>Actual: $%{y:.1f}M<br>"
             "Predicted: $%{x:.1f}M<br>Gap: %{customdata[1]:+.1f}M<extra></extra>")

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=[low, high], y=[low, high], mode="lines", name="Paid exactly as predicted",
        line=dict(color="#8a8a8a", width=2, dash="dash"), hoverinfo="skip"))
    fig.add_trace(go.Scatter(
        x=others["PredictedM"], y=others["SalaryM"], mode="markers", name="Other players",
        marker=dict(color="#a8a8a8", size=8, opacity=0.6),
        customdata=others[["Player", "Gap"]], hovertemplate=hover))
    fig.add_trace(go.Scatter(
        x=[player["PredictedM"]], y=[player["SalaryM"]], mode="markers+text",
        name=player["Player"], text=[f"<b>{player['Player']}</b>"],
        textposition="top center",
        marker=dict(color=COLORS[player["Verdict"]], size=16,
                    line=dict(color="white", width=2)),
        customdata=[[player["Player"], player["Gap"]]], hovertemplate=hover))
    fig.update_layout(
        xaxis_title="Predicted salary ($M)", yaxis_title="Actual 2026–27 salary ($M)",
        yaxis_range=[-3, 68], height=480, margin=dict(t=20, b=10),
        legend=dict(orientation="h", y=1.08, x=0))
    return fig


def show_player(df):
    search_names = df["SearchName"].tolist()
    choice = st.selectbox("Type a player's name", search_names,
                          index=search_names.index("LeBron James"))
    player = df[df["SearchName"] == choice].iloc[0]
    gap, verdict = player["Gap"], player["Verdict"]

    st.header(player["Player"])
    st.caption(f"{player['Pos']} · age {player['Age']} · {player['Team']} in 2025–26 · "
               f"{player['Contract'].lower()} contract")

    icon = {"Overpaid": "🔴", "Underpaid": "🔵", "Fairly paid": "⚪"}[verdict]
    direction = "more" if gap > 0 else "less"
    st.subheader(f"{icon} {verdict}: paid {money(abs(gap))} {direction} than predicted")

    col1, col2, col3 = st.columns(3)
    col1.metric("2026–27 salary", money(player["SalaryM"]))
    col2.metric("Predicted salary", money(player["PredictedM"]))
    col3.metric("Gap (actual − predicted)", money(gap))

    if player["PredictedM"] < 0:
        st.info("The model is a straight line, so it can go below $0 for players with "
                "low production and minutes. Read this as \"near the minimum\".")
    if player["RookieScale"]:
        st.info("This player is on a rookie-scale contract, where pay is set by draft "
                "pick instead of the open market. The gap shows how they compare with "
                "what similar production costs on the market.")

    st.markdown("**2025–26 per-game stats**")
    stats = {"PTS": "Points", "TRB": "Rebounds", "AST": "Assists",
             "MP": "Minutes", "GmSc36": "Game Score per 36"}
    for col, (stat, label) in zip(st.columns(len(stats)), stats.items()):
        col.metric(label, f"{player[stat]:.1f}")

    st.markdown("**How they compare with everyone else**")
    st.caption("Above the dashed line is overpaid, below it is underpaid. "
               "Hover over a dot to see who it is.")
    st.plotly_chart(salary_chart(df, player))


def show_rankings(df):
    col1, col2, col3 = st.columns(3)
    order = col1.selectbox("Show first", ["Most underpaid", "Most overpaid"])
    contract = col2.selectbox("Contract type", ["Market", "Rookie scale", "All"])
    position = col3.selectbox("Position", ["All", "PG", "SG", "SF", "PF", "C"])

    if contract != "All":
        df = df[df["Contract"] == contract]
    if position != "All":
        df = df[df["Pos"] == position]
    df = df.sort_values("Gap", ascending=(order == "Most underpaid"))

    table = df[["Player", "Team", "Pos", "Verdict", "SalaryM", "PredictedM", "Gap",
                "MP", "GmSc36"]]
    st.caption(f"{len(table)} players. Salaries and gaps are in $ millions.")
    st.dataframe(table, hide_index=True, height=560, column_config={
        "Player": st.column_config.TextColumn(width="medium"),
        "Team": "2025–26 team",
        "SalaryM": st.column_config.NumberColumn("Salary", format="%.1f"),
        "PredictedM": st.column_config.NumberColumn("Predicted", format="%.1f"),
        "Gap": st.column_config.NumberColumn("Gap", format="%+.1f"),
        "MP": st.column_config.NumberColumn("Minutes", format="%.1f"),
        "GmSc36": st.column_config.NumberColumn("Game Score/36", format="%.1f"),
    })


def show_method():
    st.markdown(f"""
**The model.** A linear regression predicts 2026–27 salary from two 2025–26 numbers:
Game Score per 36 minutes (a box-score rating of production) and minutes per game.

> Salary ($M) = −38.97 + 1.64 × Game Score per 36 + 1.29 × minutes per game

It was fit on 262 players with market contracts and explains 61% of the variation in
their salaries (R² = 0.607). The 58 players on rookie-scale contracts were left out of
the fit and compared with it afterward.

**The verdict.** Gap = actual salary − predicted salary. Within ±${FAIR_RANGE}M counts as
fairly paid, which is a cutoff we chose.

**Keep in mind**
- Predictions typically miss by about $10M, so treat small gaps as noise.
- Game Score only sees the box score, so it underrates good defenders.
- Minimum, maximum and rookie contracts limit pay no matter how well someone plays.
- Stats are from 2025–26 and salaries are for 2026–27, so injuries, aging and trades
  since then aren't captured.
- Only players with at least 20 games and 15 minutes per game are included.

By Drew Min and Ben Hill. Data from
[Basketball-Reference](https://www.basketball-reference.com). Code on
[GitHub](https://github.com/bhill2207/nba-underpaid).
""".replace("$", "\\$"))


st.set_page_config(page_title="NBA Salary Lookup", page_icon="🏀")
st.title("🏀 Who's overpaid in the NBA?")
st.write("Look up a player to see how their salary compares with what their "
         "production and minutes predict.")
st.caption("Built by [Drew Min](https://linkedin.com/in/drewmin) and [Ben Hill](https://www.linkedin.com/in/benjamin-hill-0a7aab395/)")

data = load_data()
lookup_tab, rankings_tab, method_tab = st.tabs(["Player lookup", "Rankings", "How it works"])
with lookup_tab:
    show_player(data)
with rankings_tab:
    show_rankings(data)
with method_tab:
    show_method()
