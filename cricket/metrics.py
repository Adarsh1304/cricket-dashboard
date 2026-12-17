"""Cricket metrics. Pure functions: DataFrame in, DataFrame out, no I/O, no UI.

batting(df)                        one row per batter
batting(df, ["phase"])             one row per batter and phase
batting(df, ["phase"], player=False)   the whole field, per phase
bowling(...)                       same, for bowlers

Rates are computed from summed counts, never by averaging averages.
A rate whose denominator is zero is NaN, shown as a dash in the dashboard.
"""
import pandas as pd

BAT_COUNTS = ["runs", "balls", "outs", "fours", "sixes", "dots"]
BOWL_COUNTS = ["runs", "balls", "wickets", "dots"]


def _ratio(top, bottom, scale=1):
    return top / bottom.where(bottom > 0) * scale


def batting(df: pd.DataFrame, by: list[str] = (), player: bool = True) -> pd.DataFrame:
    by = list(by)
    keys = (["batter"] if player else []) + by
    faced = df.rename(columns={"striker": "batter"})
    # Grouped by who got out, not who was on strike, so that a run out at the
    # non-striker's end counts against the right batter.
    lost = df[df["is_dismissal"]].rename(columns={"player_dismissed": "batter"})

    if not keys:
        faced, lost, keys = faced.assign(_all=0), lost.assign(_all=0), ["_all"]
    scored = faced.groupby(keys, observed=True).agg(
        runs=("runs_of_bat", "sum"), balls=("ball_faced", "sum"),
        fours=("is_four", "sum"), sixes=("is_six", "sum"), dots=("bat_dot", "sum"))
    outs = lost.groupby(keys, observed=True).size().rename("outs")
    t = scored.join(outs, how="outer").fillna(0)[BAT_COUNTS].astype(int)

    t["average"] = _ratio(t["runs"], t["outs"])
    t["strike_rate"] = _ratio(t["runs"], t["balls"], 100)
    t["boundary_pct"] = _ratio(t["fours"] + t["sixes"], t["balls"], 100)
    t["dot_pct"] = _ratio(t["dots"], t["balls"], 100)
    return t.reset_index().drop(columns="_all", errors="ignore")


def bowling(df: pd.DataFrame, by: list[str] = (), player: bool = True) -> pd.DataFrame:
    keys = (["bowler"] if player else []) + list(by)
    if not keys:
        df, keys = df.assign(_all=0), ["_all"]
    t = df.groupby(keys, observed=True).agg(
        runs=("bowler_runs", "sum"), balls=("legal_ball", "sum"),
        wickets=("bowler_wicket", "sum"), dots=("bowl_dot", "sum")).astype(int)

    t["overs"] = t["balls"] // 6 + t["balls"] % 6 / 10      # cricket notation, display only
    t["economy"] = _ratio(t["runs"], t["balls"], 6)
    t["average"] = _ratio(t["runs"], t["wickets"])
    t["strike_rate"] = _ratio(t["balls"], t["wickets"])
    t["dot_pct"] = _ratio(t["dots"], t["balls"], 100)
    return t.reset_index().drop(columns="_all", errors="ignore")


MATCH = ["match_no", "date", "batting_team", "bowling_team", "venue"]


def batter_log(df: pd.DataFrame, name: str) -> pd.DataFrame:
    """Innings by innings, oldest first."""
    t = batting(df[(df["striker"] == name) | (df["player_dismissed"] == name)], MATCH)
    return t[t["batter"] == name].sort_values("match_no").reset_index(drop=True)


def bowler_log(df: pd.DataFrame, name: str) -> pd.DataFrame:
    return (bowling(df[df["bowler"] == name], MATCH)
            .sort_values("match_no").reset_index(drop=True))
