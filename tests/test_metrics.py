import math

import pandas as pd
import pytest

from cricket import data, metrics
from tests.test_clean import ball, run


def test_run_out_at_non_strikers_end_counts_for_the_batter_who_is_out():
    df, _ = run(ball(0.1, "A", runs=10), ball(0.2, "B", wicket_type="runout", player_dismissed="A"))
    t = metrics.batting(df).set_index("batter")
    assert t.loc["A", "outs"] == 1 and t.loc["B", "outs"] == 0
    assert metrics.bowling(df)["wickets"].sum() == 0


def test_retired_hurt_is_not_out_and_average_is_undefined():
    df, _ = run(ball(0.1, runs=6), ball(0.2, wicket_type="retired hurt", player_dismissed="A"))
    t = metrics.batting(df).iloc[0]
    assert t["outs"] == 0 and math.isnan(t["average"]) and t["strike_rate"] == 300


def test_wide_is_not_faced_but_no_ball_is():
    df, _ = run(ball(0.1, wide=1, extras=1), ball(0.1, noballs=1, extras=1, runs=4), ball(0.1))
    t = metrics.batting(df).iloc[0]
    assert t["balls"] == 2 and t["strike_rate"] == 200
    assert t["boundary_pct"] == 50 and t["dot_pct"] == 50
    b = metrics.bowling(df).iloc[0]
    assert b["balls"] == 1 and b["economy"] == 36


# Published IPL 2026 figures: the data and the formulas together must reproduce them
@pytest.fixture(scope="module")
def season():
    return data.load()


@pytest.mark.parametrize("name,runs,average,strike_rate", [
    ("Vaibhav Sooryavanshi", 776, 48.50, 237.30),
    ("Virat Kohli", 675, 56.25, None),
    ("Heinrich Klaasen", 624, 48.00, 160.00),
])
def test_season_batting_matches_published(season, name, runs, average, strike_rate):
    t = metrics.batting(season).set_index("batter").loc[name]
    assert t["runs"] == runs
    assert t["average"] == pytest.approx(average, abs=0.01)
    if strike_rate:
        assert t["strike_rate"] == pytest.approx(strike_rate, abs=0.01)


@pytest.mark.parametrize("name,wickets", [("Kagiso Rabada", 29), ("Bhuvneshwar Kumar", 28)])
def test_season_wickets_match_published(season, name, wickets):
    assert metrics.bowling(season).set_index("bowler").loc[name, "wickets"] == wickets


def test_match_one_matches_scorecard(season):
    m = season[(season["match_no"] == 1) & (season["innings"] == 1)]
    assert m["runs_of_bat"].sum() + m["extras"].sum() == 201
    kishan = metrics.batting(m).set_index("batter").loc["Ishan Kishan"]
    assert (kishan["runs"], kishan["balls"]) == (80, 38)


def test_phases_add_up_to_the_total(season):
    whole = metrics.batting(season).set_index("batter")[metrics.BAT_COUNTS]
    parts = metrics.batting(season, ["phase"]).groupby("batter")[metrics.BAT_COUNTS].sum()
    pd.testing.assert_frame_equal(whole, parts, check_dtype=False)
