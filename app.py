"""Dashboard entry point.   streamlit run app.py

Only layout and widgets live here. Numbers come from cricket/, figures from dashboard/.
"""
import pandas as pd
import streamlit as st

from cricket import config, data, metrics
from dashboard import charts, theme

st.set_page_config(page_title="IPL 2026", page_icon="🏏", layout="wide")
theme.apply()


@st.cache_data
def load(version: float) -> pd.DataFrame:      # version = CSV timestamp, so a new file is picked up
    return data.load()


# label, column, decimals, is a higher value better?
BAT_TILES = [("Average", "average", 1, True), ("Strike rate", "strike_rate", 1, True),
             ("Boundary %", "boundary_pct", 1, True), ("Dot-ball %", "dot_pct", 1, False)]
BOWL_TILES = [("Economy", "economy", 2, False), ("Average", "average", 1, False),
              ("Strike rate", "strike_rate", 1, False), ("Dot-ball %", "dot_pct", 1, True)]

COLUMNS = {
    "batter": "Batter", "bowler": "Bowler", "match_no": "Match", "opponent": "Opponent",
    "date": st.column_config.DateColumn("Date", format="D MMM"), "city": "City",
    "runs": "Runs", "balls": "Balls", "outs": "Outs", "fours": "4s", "sixes": "6s",
    "wickets": "Wickets", "overs": st.column_config.NumberColumn("Overs", format="%.1f"),
    "average": st.column_config.NumberColumn("Average", format="%.2f"),
    "strike_rate": st.column_config.NumberColumn("Strike rate", format="%.2f"),
    "economy": st.column_config.NumberColumn("Economy", format="%.2f"),
    "boundary_pct": st.column_config.NumberColumn("Boundary %", format="%.1f"),
    "dot_pct": st.column_config.NumberColumn("Dot-ball %", format="%.1f"),
}


def table(df, columns, **kw):
    st.dataframe(df[columns], hide_index=True, column_config=COLUMNS, placeholder="–", **kw)


def tiles(total: pd.Series, field: pd.Series, first: tuple[str, int, str], spec, few: bool):
    cols = st.columns(len(spec) + 1)
    cols[0].metric(first[0], f"{first[1]:,}", delta=first[2], delta_color="off", delta_arrow="off")
    for col, (label, key, digits, higher_is_better) in zip(cols[1:], spec):
        value = total[key]
        if pd.isna(value):
            col.metric(label, "–", delta="none yet", delta_color="off", delta_arrow="off")
            continue
        unreliable = few and key in ("average", "strike_rate" if spec is BOWL_TILES else "average")
        col.metric(label, f"{value:.{digits}f}" + (" *" if unreliable else ""),
                   delta=f"{value - field[key]:+.{digits}f} vs all",
                   delta_color="normal" if higher_is_better else "inverse")


def player_view(scope: pd.DataFrame, batting: bool, last: int | None, name: str):
    role, calc = ("batter", metrics.batting) if batting else ("bowler", metrics.bowling)
    log = (metrics.batter_log if batting else metrics.bowler_log)(scope, name)
    if log.empty:
        st.info(f"{name} has no {'innings' if batting else 'overs'} with these filters.")
        return
    log["opponent"] = log["bowling_team" if batting else "batting_team"]
    log["city"] = log["venue"].str.split(", ").str[-1]
    if last:
        log = log.tail(last)
    mine = scope[scope["match_no"].isin(log["match_no"])]
    total = calc(mine).set_index(role).loc[name]
    field = calc(scope, player=False).iloc[0]

    wickets_key = "outs" if batting else "wickets"
    few = total[wickets_key] < config.MIN_DISMISSALS
    team = log["batting_team" if batting else "bowling_team"].iloc[-1]
    st.markdown(f"### {name} · {team} · {len(log)} {'innings' if batting else 'matches'}")
    first = (("Runs", int(total["runs"]), f"{int(total['balls'])} balls") if batting
             else ("Wickets", int(total["wickets"]), f"{total['overs']:.1f} overs"))
    tiles(total, field, first, BAT_TILES if batting else BOWL_TILES, few)
    if few:
        st.caption(f"\\* Based on only {int(total[wickets_key])} "
                   f"{'dismissals' if batting else 'wickets'}, so treat it as a rough guide.")

    with st.container(key="card_form"):
        st.markdown("### Form")
        st.plotly_chart(charts.form(log, "runs" if batting else "wickets",
                                    "Runs" if batting else "Wickets"), theme=None, config=charts.CONFIG)

    by_phase = calc(mine, ["phase"])
    by_phase = by_phase[by_phase[role] == name]
    field_phase = calc(scope, ["phase"], player=False)
    pair = ([("Strike rate by phase", "strike_rate", 0), ("Average by phase", "average", 1)] if batting
            else [("Economy by phase", "economy", 1), ("Dot-ball % by phase", "dot_pct", 0)])
    for col, (title, key, digits) in zip(st.columns(2), pair):
        with col, st.container(key=f"card_{key}"):
            st.markdown(f"### {title}")
            st.plotly_chart(charts.phase_bars(by_phase, field_phase, key, name,
                                              f"All {role}s", digits), theme=None, config=charts.CONFIG)
    st.caption(f"\\* Faded bars have fewer than {config.MIN_BALLS_PHASE} balls. "
               "A dash means no dismissals, so there is no average." if batting else
               f"\\* Faded bars have fewer than {config.MIN_BALLS_PHASE} balls.")

    with st.container(key="card_log"):
        st.markdown("### Match by match")
        cols = (["match_no", "date", "opponent", "city", "runs", "balls", "fours", "sixes", "strike_rate", "dot_pct"]
                if batting else
                ["match_no", "date", "opponent", "city", "overs", "runs", "wickets", "economy", "dot_pct"])
        table(log.iloc[::-1], cols)


def compare_view(scope: pd.DataFrame):
    a, b, c = st.columns([1.3, 1.6, 1.4], vertical_alignment="bottom")
    batting = a.segmented_control("Compare", ["Batters", "Bowlers"], default="Batters",
                                  required=True) == "Batters"
    phase = b.segmented_control("Phase", ["All", *config.PHASES], default="All", required=True)
    minimum = c.slider("Minimum balls", 10, 300, 120 if phase == "All" else config.MIN_BALLS_PHASE, 10,
                       key=f"min_{batting}_{phase}")
    role, calc = ("batter", metrics.batting) if batting else ("bowler", metrics.bowling)
    t = calc(scope if phase == "All" else scope[scope["phase"] == phase])
    t = t[t["balls"] >= minimum]
    if t.empty:
        st.info("No player has enough balls with these filters. Lower the minimum.")
        return
    t = t.sort_values("strike_rate" if batting else "economy", ascending=not batting)

    with st.container(key="card_scatter"):
        st.markdown("### Average against strike rate" if batting else "### Economy against wicket-taking")
        picked = st.multiselect("Highlight players", sorted(t[role]), default=list(t[role].head(3)),
                                key=f"pick_{batting}_{phase}")
        if batting:
            fig = charts.scatter(t, role, "average", "strike_rate", "Average", "Strike rate",
                                 picked, "Top right is best")
        else:
            fig = charts.scatter(t, role, "economy", "strike_rate", "Economy", "Balls per wicket",
                                 picked, "Bottom left is best")
        st.plotly_chart(fig, theme=None, config=charts.CONFIG)
        missing = int(t["average"].isna().sum())
        if missing:
            st.caption(f"{missing} player(s) without a {'dismissal' if batting else 'wicket'} "
                       "appear only in the table.")
    with st.container(key="card_board"):
        st.markdown(f"### Leaderboard · {len(t)} players")
        table(t, [role, "runs", "balls", "outs", "average", "strike_rate", "boundary_pct", "dot_pct", "fours", "sixes"]
              if batting else [role, "overs", "runs", "wickets", "economy", "average", "strike_rate", "dot_pct"],
              height=420)


season = load(config.RAW_CSV.stat().st_mtime)

left, right = st.columns([2, 1.4], vertical_alignment="bottom")
left.title("IPL 2026")
view = right.segmented_control("View", ["Batter", "Bowler", "Compare"], default="Batter",
                               required=True, label_visibility="collapsed", width="stretch")

is_player = view != "Compare"
cols = st.columns([1.6, 1, 1.6, 1] if is_player else [1, 1.6])
if is_player:
    role, calc, rank = (("batter", metrics.batting, "runs") if view == "Batter"
                        else ("bowler", metrics.bowling, "wickets"))
    names = calc(season).sort_values(rank, ascending=False)[role].tolist()
    player = cols[0].selectbox(view, names, help="Sorted by season total. Type to search.")
opp_label = {"Batter": "Against", "Bowler": "Against", "Compare": "Match involving"}[view]
opponent = cols[-3 if is_player else 0].selectbox(opp_label, ["All teams", *sorted(season["batting_team"].unique())])
venue = cols[-2 if is_player else 1].selectbox("Venue", ["All venues", *sorted(season["venue"].unique())])
last = (cols[-1].selectbox("Matches", [None, 5, 10], format_func=lambda n: f"Last {n}" if n else "All")
        if is_player else None)

scope = season
if opponent != "All teams":
    other = {"Batter": ["bowling_team"], "Bowler": ["batting_team"],
             "Compare": ["batting_team", "bowling_team"]}[view]
    scope = scope[(scope[other] == opponent).any(axis=1)]
if venue != "All venues":
    scope = scope[scope["venue"] == venue]

if scope.empty:
    st.info("No matches fit these filters.")
elif is_player:
    player_view(scope, view == "Batter", last, player)
else:
    compare_view(scope)
