"""
Generate a report from the analysis results.
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Generate report from analysis results")
    parser.add_argument(
        "--results",
        type=Path,
        default=Path("results.json"),
        help="Path to results.json from analyze step",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output path for report (default: stdout)",
    )
    args = parser.parse_args()

    with open(args.results) as f:
        data = json.load(f)

    meta = data["metadata"]
    results = data["results"]
    total = len(results)

    # Categorize
    fatal_rl = [r for r in results if r["fatal_rate_limit"]]
    transient_rl = [r for r in results if r["has_rate_limit_error"] and not r["fatal_rate_limit"]]
    clean = [r for r in results if not r["has_rate_limit_error"]]
    s3_errors = [r for r in results if r["s3_error"]]

    has_eval = any(r["resolved"] is not None for r in results)

    lines = []
    def p(s=""):
        lines.append(s)

    p(f"# SWE-bench Pro Rate Limit Analysis: {meta['model']}")
    p(f"")
    p(f"Analysis timestamp: {meta['timestamp']}")
    p(f"Analysis time: {meta['analysis_time_s']}s")
    p()

    p(f"## Summary")
    p()
    p(f"| Metric | Count | % |")
    p(f"|---|---|---|")
    p(f"| Total trajectories | {total} | 100% |")
    p(f"| Fatal rate limit error | {len(fatal_rl)} | {len(fatal_rl)/total*100:.1f}% |")
    p(f"| Transient rate limit (recovered) | {len(transient_rl)} | {len(transient_rl)/total*100:.1f}% |")
    p(f"| Clean (no rate limit) | {len(clean)} | {len(clean)/total*100:.1f}% |")
    p(f"| S3 download errors | {len(s3_errors)} | {len(s3_errors)/total*100:.1f}% |")
    p()

    if has_eval:
        resolved = sum(1 for r in results if r["resolved"] is True)
        failed = sum(1 for r in results if r["resolved"] is False)
        no_eval = sum(1 for r in results if r["resolved"] is None)

        fatal_rl_resolved = sum(1 for r in fatal_rl if r["resolved"] is True)
        fatal_rl_failed = sum(1 for r in fatal_rl if r["resolved"] is False)
        fatal_rl_no_eval = sum(1 for r in fatal_rl if r["resolved"] is None)

        clean_with_eval = [r for r in clean if r["resolved"] is not None]
        clean_resolved = sum(1 for r in clean if r["resolved"] is True)

        transient_with_eval = [r for r in transient_rl if r["resolved"] is not None]
        transient_resolved = sum(1 for r in transient_rl if r["resolved"] is True)

        p(f"## Eval Results Cross-Reference")
        p()
        p(f"| Metric | Count |")
        p(f"|---|---|")
        p(f"| Instances with eval results | {resolved + failed} |")
        p(f"| Instances without eval results | {no_eval} |")
        p(f"| Resolved (all tests pass) | {resolved} |")
        p(f"| Failed | {failed} |")
        p()

        p(f"## Impact on Scores")
        p()
        instances_with_eval = resolved + failed
        p(f"| Metric | Value |")
        p(f"|---|---|")
        p(f"| **Reported resolve rate** | **{resolved}/{instances_with_eval} = {resolved/instances_with_eval*100:.1f}%** |")

        if fatal_rl:
            p(f"| Rate-limited instances (fatal) | {len(fatal_rl)} ({len(fatal_rl)/total*100:.1f}% of all) |")
            p(f"| Rate-limited → resolved (lucky auto-submit) | {fatal_rl_resolved} |")
            p(f"| Rate-limited → failed (unfair penalty) | {fatal_rl_failed} |")
            p(f"| Rate-limited → no eval data | {fatal_rl_no_eval} |")

            if clean_with_eval:
                clean_eval_total = len(clean_with_eval)
                p(f"| **Clean resolve rate** (excl fatal RL from both num & denom) | **{clean_resolved}/{clean_eval_total} = {clean_resolved/clean_eval_total*100:.1f}%** |")
                score_delta = clean_resolved/clean_eval_total*100 - resolved/instances_with_eval*100
                p(f"| Score delta (clean - reported) | {score_delta:+.1f} pp |")

            if transient_with_eval:
                p(f"| Transient RL → resolved | {transient_resolved}/{len(transient_with_eval)} |")
        p()

        # Breakdown of what happened to rate-limited instances
        if fatal_rl:
            p(f"## Rate-Limited Instance Details")
            p()
            p(f"| Submission? | Resolved? | Count |")
            p(f"|---|---|---|")
            combos = Counter()
            for r in fatal_rl:
                sub = "Has patch" if r["has_submission"] else "No patch"
                res = {True: "Resolved", False: "Failed", None: "No eval"}[r["resolved"]]
                combos[(sub, res)] += 1
            for (sub, res), count in sorted(combos.items()):
                p(f"| {sub} | {res} | {count} |")
            p()

    # Exit status distribution
    p(f"## Exit Status Distribution")
    p()
    p(f"### All instances")
    p()
    exit_counts = Counter(r["exit_status"] for r in results)
    p(f"| Exit Status | Count | % |")
    p(f"|---|---|---|")
    for status, count in exit_counts.most_common():
        p(f"| `{status}` | {count} | {count/total*100:.1f}% |")
    p()

    p(f"### Rate-limited instances only")
    p()
    rl_exit_counts = Counter(r["exit_status"] for r in fatal_rl)
    p(f"| Exit Status | Count |")
    p(f"|---|---|")
    for status, count in rl_exit_counts.most_common():
        p(f"| `{status}` | {count} |")
    p()

    # Steps distribution for rate-limited instances
    if fatal_rl:
        steps = [r["num_steps"] for r in fatal_rl]
        p(f"## Steps Before Rate Limit Kill")
        p()
        p(f"| Metric | Value |")
        p(f"|---|---|")
        p(f"| Min steps | {min(steps)} |")
        p(f"| Median steps | {sorted(steps)[len(steps)//2]} |")
        p(f"| Max steps | {max(steps)} |")
        p(f"| Mean steps | {sum(steps)/len(steps):.1f} |")
        p()

    # List all rate-limited instances
    if fatal_rl:
        p(f"## All Fatal Rate-Limited Instances")
        p()
        p(f"| Instance | Exit Status | Has Patch | Steps | Resolved |")
        p(f"|---|---|---|---|---|")
        for r in sorted(fatal_rl, key=lambda x: x["instance_id"]):
            short_id = r["instance_id"].replace("instance_", "")
            # Truncate for readability
            if len(short_id) > 70:
                short_id = short_id[:67] + "..."
            res = {True: "✅", False: "❌", None: "—"}[r["resolved"]]
            patch = "✅" if r["has_submission"] else "❌"
            p(f"| `{short_id}` | `{r['exit_status']}` | {patch} | {r['num_steps']} | {res} |")
        p()

    report = "\n".join(lines)

    if args.output:
        with open(args.output, "w") as f:
            f.write(report)
        print(f"Report written to {args.output}", file=sys.stderr)
    else:
        print(report)


if __name__ == "__main__":
    main()
