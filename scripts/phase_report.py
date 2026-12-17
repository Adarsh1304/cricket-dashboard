"""Top 10 batters per phase, in the terminal.   python -m scripts.phase_report"""
from cricket import config, data, metrics

if __name__ == "__main__":
    stats = metrics.batting(data.load(), ["phase"])
    cols = ["batter", "runs", "balls", "outs", "strike_rate", "average", "fours", "sixes"]
    for phase in config.PHASES:
        top = (stats[(stats["phase"] == phase) & (stats["balls"] >= config.MIN_BALLS_PHASE)]
               .nlargest(10, "strike_rate"))
        print(f"\n===== Top 10 in {phase} (min {config.MIN_BALLS_PHASE} balls) =====")
        print(top[cols].round(2).to_string(index=False))
    out = config.PROCESSED.parent / "phase_stats.csv"
    stats.round(2).to_csv(out, index=False)
    print(f"\nFull table saved to {out.relative_to(config.ROOT)}")
