#!/usr/bin/env python3
import re
import sys
from pathlib import Path

PATTERNS = {
    "total_sec": re.compile(r"Total execution:\s+([0-9.]+)\s+sec"),
    "gc_sec": re.compile(r"GC overhead\(full\):\s+([0-9.]+)\s+sec"),
    "minor_gcs": re.compile(r"Minor GC count:\s+([0-9]+)"),
    "scavenge_sec": re.compile(r"scavenge:\s+([0-9.]+)\s+sec"),
    "young_after_kb": re.compile(r"Young after aux:\s+([0-9.]+)\s+KB"),
}

def parse_file(path):
    results = {}
    if not path.exists():
        return results
    text = path.read_text(errors="replace")
    for key, pattern in PATTERNS.items():
        match = pattern.search(text)
        if match:
            results[key] = float(match.group(1))
    return results

def main():
    if len(sys.argv) < 2:
        print("Usage: summarize_benchmarks.py <dir>")
        return

    base_dir = Path(sys.argv[1])
    configs = sorted([d.name for d in base_dir.iterdir() if d.is_dir()])
    
    # Get benchmarks from the first config
    if not configs:
        print("No configs found")
        return
    
    benchmarks = sorted([f.stem for f in (base_dir / configs[0]).glob("*.out")])
    
    print(f"{'Benchmark':<15} | {'Metric':<12} | " + " | ".join(f"{c:<20}" for c in configs))
    print("-" * (15 + 12 + 3 + 23 * len(configs)))

    metrics = ["total_sec", "gc_sec", "scavenge_sec", "minor_gcs", "young_after_kb"]
    
    for bench in benchmarks:
        for metric in metrics:
            row = [f"{bench:<15}", f"{metric:<12}"]
            for config in configs:
                res = parse_file(base_dir / config / f"{bench}.out")
                val = res.get(metric, "N/A")
                if isinstance(val, float):
                    row.append(f"{val:>20.3f}")
                else:
                    row.append(f"{val:>20}")
            print(" | ".join(row))
        print("-" * (15 + 12 + 3 + 23 * len(configs)))

if __name__ == "__main__":
    main()
