"""Raw ball-by-ball rows -> trusted rows with derived columns.

Nothing is changed silently: every correction is logged in the report that
clean() returns next to the data.
"""
import pandas as pd

from . import config

REQUIRED = {
    "match_no", "date", "stage", "venue", "batting_team", "bowling_team", "innings",
    "over", "striker", "bowler", "runs_of_bat", "extras", "wide", "legbyes", "byes",
    "noballs", "wicket_type", "player_dismissed", "fielder",
}
BALL_KEY = ["match_no", "innings", "over"]
REPORT_COLUMNS = ["match_no", "innings", "over", "striker", "issue", "action"]


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    missing = REQUIRED - set(raw.columns)
    if missing:
        raise ValueError(f"deliveries file is missing columns: {sorted(missing)}")

    df = raw.copy()
    log: list[pd.DataFrame] = []

    def note(mask, issue, action):
        if mask.any():
            rows = df.loc[mask, BALL_KEY + ["striker"]].copy()
            rows["issue"], rows["action"] = issue, action
            log.append(rows)

    # Text: one spelling per dismissal type and per player
    for col in ["striker", "bowler", "player_dismissed"]:
        df[col] = df[col].str.strip()
        misspelt = df[col].isin(config.PLAYER_ALIASES)
        note(misspelt, f"misspelt {col}", "renamed")
        df[col] = df[col].replace(config.PLAYER_ALIASES)
    df["wicket_type"] = df["wicket_type"].str.strip().replace(config.WICKET_ALIASES)

    # Same ball entered twice with the same dismissal. A player can be out once.
    out = df["player_dismissed"].notna()
    twice = out & df.duplicated(BALL_KEY + ["player_dismissed"], keep="first")
    note(twice, "dismissal entered twice", "duplicate row dropped")
    df = df[~twice].copy()

    # A wicket type with nobody dismissed. If the ball also exists as a proper
    # row it is a stray duplicate; if not, the ball is real but the wicket is not.
    ghost = df["wicket_type"].notna() & df["player_dismissed"].isna()
    stray = ghost & df.duplicated(BALL_KEY, keep=False)
    note(stray, "wicket with no player dismissed", "stray row dropped")
    note(ghost & ~stray, "wicket with no player dismissed", "ball kept, wicket cleared")
    df.loc[ghost, "wicket_type"] = None
    df = df[~stray].copy()

    # A wide always costs at least one run
    free_wide = (df["wide"] == 1) & (df["extras"] == 0)
    note(free_wide, "wide with 0 extras", "extras set to 1 (minimum)")
    df.loc[free_wide, "extras"] = 1

    # Reported only: we cannot tell what the right value is
    flags = df[["wide", "noballs", "legbyes", "byes"]].sum(axis=1)
    note((df["extras"] > 0) & (flags == 0), "extras with no type",
         "kept, treated as byes (not charged to bowler)")
    legal = (df["wide"] == 0) & (df["noballs"] == 0)
    repeat = legal & df[legal].duplicated(BALL_KEY, keep=False).reindex(df.index, fill_value=False)
    note(repeat, "two legal balls share one number", "kept, needs a manual check")

    report = (pd.concat(log, ignore_index=True) if log
              else pd.DataFrame(columns=REPORT_COLUMNS))
    return _derive(df), report


def _derive(df: pd.DataFrame) -> pd.DataFrame:
    df["date"] = pd.to_datetime(df["date"], format="%b %d, %Y")
    df["over_no"] = df["over"].astype(int)
    df["phase"] = pd.cut(df["over_no"], bins=config.PHASE_BINS, labels=config.PHASES)
    df["super_over"] = df["innings"] > 2

    # Batting: a no-ball counts as a ball faced, a wide does not
    df["ball_faced"] = df["wide"] == 0
    df["is_four"] = df["runs_of_bat"] == 4
    df["is_six"] = df["runs_of_bat"] == 6
    df["bat_dot"] = df["ball_faced"] & (df["runs_of_bat"] == 0)
    df["is_dismissal"] = (df["player_dismissed"].notna()
                          & ~df["wicket_type"].isin(config.NOT_OUT_TYPES))

    # Bowling: byes and leg byes are not the bowler's fault
    df["legal_ball"] = (df["wide"] == 0) & (df["noballs"] == 0)
    df["bowler_runs"] = (df["runs_of_bat"]
                         + df["extras"].where(df["wide"] == 1, 0)
                         + df["noballs"])
    df["bowl_dot"] = df["legal_ball"] & (df["bowler_runs"] == 0)
    df["bowler_wicket"] = (df["player_dismissed"].notna()
                           & df["wicket_type"].isin(config.BOWLER_WICKETS))
    return df.reset_index(drop=True)
