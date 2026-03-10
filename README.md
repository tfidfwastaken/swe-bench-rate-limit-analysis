# SWE-bench Pro Rate Limit Analysis

Analysis of API rate limit errors in [SWE-bench Pro](https://labs.scale.com/leaderboard/swe_bench_pro_public) benchmark trajectories. We found that **36 out of 730 Claude Sonnet 4.5 runs (4.9%) were killed by Anthropic API rate limits** and silently scored as benchmark failures.

See [GITHUB_ISSUE.md](GITHUB_ISSUE.md) for the full write-up.

## Key Finding

| Model | Trajectories | Rate-Limited | RL % |
|---|---|---|---|
| **claude-45sonnet-10132025** | **730** | **36** | **4.9%** |
| glm-4p5-10222025 | 730 | 2 | 0.3% |
| kimi-paper | 729 | 1 | 0.1% |
| All other models (10) | 562–730 each | 0 | 0.0% |

The SWE-agent evaluation pipeline has no mechanism to exclude infrastructure failures from scoring. Rate-limited runs are counted as failures in the denominator, underreporting Claude Sonnet 4.5's resolve rate by **+1.3 percentage points** (43.7% → 45.0%).

## How it works

The tool streams `.traj` files directly from the public S3 bucket (`s3://scaleapi-results/swe-bench-pro/`) into memory, scans for `RateLimitError`, and discards each file after analysis. **No disk space needed** for trajectories, no AWS credentials required.

## Quick start

```bash
git clone https://github.com/tfidfwastaken/swe-bench-rate-limit-analysis.git
cd swe-bench-rate-limit-analysis
```

Requires [uv](https://docs.astral.sh/uv/getting-started/installation/) and Python 3.13+.

### Analyze a single model

```bash
# Download eval_results.json from the SWE-bench_Pro-os repo
wget -P eval_results/ https://raw.githubusercontent.com/scaleapi/SWE-bench_Pro-os/main/traj/claude-45sonnet-10132025/eval_results.json \
  -O eval_results/claude-45sonnet-10132025.json

# Run analysis (~15 min on home internet)
uv run python -m swe_bench_rate_limit_analysis.analyze \
  --model claude-45sonnet-10132025 \
  --workers 20 \
  --eval-results eval_results/claude-45sonnet-10132025.json \
  --output results/claude-45sonnet-10132025.json

# Generate report
uv run python -m swe_bench_rate_limit_analysis.report \
  --results results/claude-45sonnet-10132025.json \
  --output results/claude-45sonnet-10132025_report.md
```

### Analyze all available models

```bash
uv run python -m swe_bench_rate_limit_analysis.run_all --workers 20 --skip-existing
```

This analyzes all 13 models on S3 (~1.5 hours, ~60GB streamed, <1MB written to disk).

## Results

Pre-computed results for all 13 models are in [`results/`](results/). Each model has:
- `{model}.json` — per-instance analysis data
- `{model}_report.md` — markdown report with score impact

## Project structure

```
├── swe_bench_rate_limit_analysis/
│   ├── analyze.py      # Stream trajectories from S3, detect rate limits
│   ├── report.py       # Generate markdown reports from analysis results
│   └── run_all.py      # Batch runner for all models
├── results/            # Pre-computed results for all 13 models
├── eval_results/       # eval_results.json files from SWE-bench_Pro-os repo
├── GITHUB_ISSUE.md     # Full write-up formatted as a GitHub issue
└── pyproject.toml
```
