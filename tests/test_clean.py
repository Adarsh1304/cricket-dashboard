import pandas as pd
import pytest

from cricket.clean import clean


def ball(over, striker="A", bowler="X", runs=0, **kw):
    row = dict(match_no=1, date="Mar 28, 2026", stage="League stage", venue="V",
               batting_team="T1", bowling_team="T2", innings=1, over=over, striker=striker,
               bowler=bowler, runs_of_bat=runs, extras=0, wide=0, legbyes=0, byes=0,
               noballs=0, wicket_type=None, player_dismissed=None, fielder=None)
    return row | kw


def run(*rows):
    return clean(pd.DataFrame(rows).astype({"wicket_type": "object", "player_dismissed": "object"}))


def test_double_entered_dismissal_is_dropped():
    df, report = run(ball(2.3, wicket_type="hitwicket", player_dismissed="A"),
                     ball(2.3, wicket_type="hit wicket", player_dismissed="A"))
    assert len(df) == 1 and df["bowler_wicket"].sum() == 1
    assert len(report) == 1


def test_ghost_wicket_drops_only_a_duplicate_ball():
    df, _ = run(ball(0.1, runs=1, wicket_type="bowled"), ball(0.1, runs=1),
                ball(0.2, wicket_type="caught"))
    assert list(df["over"]) == [0.1, 0.2]
    assert df["is_dismissal"].sum() == 0 and df["bowler_wicket"].sum() == 0


def test_wide_then_proper_ball_is_not_flagged():
    df, report = run(ball(0.1, wide=1, extras=1), ball(0.1, runs=4))
    assert len(df) == 2 and report.empty


def test_phase_boundaries():
    df, _ = run(ball(5.6), ball(6.1), ball(14.6), ball(15.1), ball(19.6))
    assert list(df["phase"]) == ["Powerplay", "Middle", "Middle", "Death", "Death"]


def test_runs_charged_to_bowler():
    df, _ = run(ball(0.1, wide=1, extras=5), ball(0.1, runs=4, noballs=1, extras=1),
                ball(0.1, byes=1, extras=4), ball(0.2, legbyes=1, extras=1))
    assert list(df["bowler_runs"]) == [5, 5, 0, 0]
    assert list(df["bowl_dot"]) == [False, False, True, True]


def test_missing_column_is_a_clear_error():
    with pytest.raises(ValueError, match="bowler"):
        clean(pd.DataFrame([ball(0.1)]).drop(columns="bowler"))
