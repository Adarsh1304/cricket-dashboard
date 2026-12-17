"""Every path, threshold and cricket rule that someone might want to change."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "data" / "raw" / "deliveries.csv"
PROCESSED = ROOT / "data" / "processed" / "deliveries.parquet"
REPORT = ROOT / "data" / "processed" / "cleaning_report.csv"

PHASES = ["Powerplay", "Middle", "Death"]
# Over index is zero-based: 0.1-5.6, 6.1-14.6, 15.1-19.6
PHASE_BINS = [-1, 5, 14, 19]

# Dismissals that never count against the batter's average
NOT_OUT_TYPES = {"retired hurt"}
# Dismissals credited to the bowler (run out and obstructing the field are not)
BOWLER_WICKETS = {"caught", "bowled", "lbw", "stumped", "hit wicket"}

WICKET_ALIASES = {"runout": "run out", "hitwicket": "hit wicket"}
PLAYER_ALIASES = {"Ravindra Jadeka": "Ravindra Jadeja"}

MIN_BALLS_PHASE = 30      # minimum sample for a phase figure to be trusted
MIN_DISMISSALS = 3        # below this, an average is mostly luck
