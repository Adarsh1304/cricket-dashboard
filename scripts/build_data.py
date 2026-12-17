"""Clean the raw CSV and print what was changed.   python -m scripts.build_data"""
from cricket import config, data

if __name__ == "__main__":
    df, report = data.build()
    print(f"{len(df):,} deliveries from {df['match_no'].nunique()} matches "
          f"-> {config.PROCESSED.relative_to(config.ROOT)}")
    print(f"\n{len(report)} rows corrected or flagged:")
    print(report.groupby(["issue", "action"]).size().to_string())
