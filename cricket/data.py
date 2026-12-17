"""Reading and writing. The only module that touches the disk."""
import pandas as pd

from . import config
from .clean import clean


def build() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Raw CSV -> cleaned parquet plus a report of what was changed."""
    df, report = clean(pd.read_csv(config.RAW_CSV))
    config.PROCESSED.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(config.PROCESSED, index=False)
    report.to_csv(config.REPORT, index=False)
    return df, report


def _sources_mtime() -> float:
    here = config.ROOT / "cricket"
    return max(p.stat().st_mtime for p in
               [config.RAW_CSV, here / "clean.py", here / "config.py"])


def load(include_super_overs: bool = False) -> pd.DataFrame:
    """Cleaned deliveries. Rebuilds itself when the CSV or the rules change."""
    stale = (not config.PROCESSED.exists()
             or config.PROCESSED.stat().st_mtime < _sources_mtime())
    df = build()[0] if stale else pd.read_parquet(config.PROCESSED)
    return df if include_super_overs else df[~df["super_over"]].reset_index(drop=True)
