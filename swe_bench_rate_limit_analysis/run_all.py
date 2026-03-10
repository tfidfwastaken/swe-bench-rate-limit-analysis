"""
Run rate limit analysis for all models available on S3.
"""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path


S3_MODELS = [
    "claude-45haiku-10222025",
    "claude-45sonnet-10132025",
    "claude-4sonnet-10132025",
    "claude-opus-4-1-paper",
    "claude-sonnet-4-paper",
    "gemini-2-5-pro-preview-paper",
    "glm-4p5-10222025",
    "gpt-4o-paper",
    "gpt-5-250-turns-10132025",
    "gpt-5-codex-debug-oct22",
    "gpt-5-high-paper",
    "gptoss-paper",
    "kimi-paper",
]


def main():
    parser = argparse.ArgumentParser(description="Run analysis for all S3 models")
    parser.add_argument(
        "--workers", type=int, default=20, help="Parallel download threads per model"
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("results"),
        help="Directory for per-model results",
    )
    parser.add_argument(
        "--eval-dir",
        type=Path,
        default=Path("eval_results"),
        help="Directory containing eval_results JSON files",
    )
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="Skip models that already have results",
    )
    parser.add_argument(
        "--models",
        nargs="*",
        default=None,
        help="Specific models to run (default: all)",
    )
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)

    models = args.models if args.models else S3_MODELS
    total_start = time.monotonic()

    for i, model in enumerate(models, 1):
        output_path = args.output_dir / f"{model}.json"
        report_path = args.output_dir / f"{model}_report.md"

        if args.skip_existing and output_path.exists():
            print(f"\n[{i}/{len(models)}] Skipping {model} (results exist)")
            continue

        print(f"\n{'='*60}")
        print(f"[{i}/{len(models)}] Analyzing {model}")
        print(f"{'='*60}")

        # Build analyze command
        cmd = [
            sys.executable, "-m", "swe_bench_rate_limit_analysis.analyze",
            "--model", model,
            "--workers", str(args.workers),
            "--output", str(output_path),
        ]

        eval_path = args.eval_dir / f"{model}.json"
        if eval_path.exists():
            cmd.extend(["--eval-results", str(eval_path)])
            print(f"  Using eval results from {eval_path}")
        else:
            print(f"  No eval results available (rate limit count only)")

        result = subprocess.run(cmd)
        if result.returncode != 0:
            print(f"  ERROR: Analysis failed for {model}")
            continue

        # Generate report
        report_cmd = [
            sys.executable, "-m", "swe_bench_rate_limit_analysis.report",
            "--results", str(output_path),
            "--output", str(report_path),
        ]
        subprocess.run(report_cmd)

    total_time = time.monotonic() - total_start
    print(f"\n{'='*60}")
    print(f"All done in {total_time:.0f}s ({total_time/60:.1f} min)")
    print(f"Results in {args.output_dir}/")

    # Generate summary table
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    print(f"{'Model':<45} {'Total':>6} {'RL':>4} {'RL%':>6} {'Resolved':>9} {'Clean%':>7}")
    print("-" * 80)

    for model in models:
        result_path = args.output_dir / f"{model}.json"
        if not result_path.exists():
            continue
        data = json.loads(result_path.read_text())
        results = data["results"]
        total = len(results)
        fatal_rl = sum(1 for r in results if r["fatal_rate_limit"])
        has_eval = any(r["resolved"] is not None for r in results)

        if has_eval:
            resolved = sum(1 for r in results if r["resolved"] is True)
            eval_total = sum(1 for r in results if r["resolved"] is not None)
            clean = [r for r in results if not r["fatal_rate_limit"] and r["resolved"] is not None]
            clean_resolved = sum(1 for r in clean if r["resolved"] is True)
            clean_total = len(clean)
            clean_pct = f"{clean_resolved/clean_total*100:.1f}%" if clean_total > 0 else "—"
            resolved_str = f"{resolved}/{eval_total}"
        else:
            resolved_str = "—"
            clean_pct = "—"

        print(
            f"{model:<45} {total:>6} {fatal_rl:>4} {fatal_rl/total*100:>5.1f}% {resolved_str:>9} {clean_pct:>7}"
        )


if __name__ == "__main__":
    main()
