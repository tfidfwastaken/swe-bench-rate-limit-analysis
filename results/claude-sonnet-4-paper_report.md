# SWE-bench Pro Rate Limit Analysis: claude-sonnet-4-paper

Analysis timestamp: 2026-03-10T10:08:41Z
Analysis time: 79.0s

## Summary

| Metric | Count | % |
|---|---|---|
| Total trajectories | 637 | 100% |
| Fatal rate limit error | 0 | 0.0% |
| Transient rate limit (recovered) | 0 | 0.0% |
| Clean (no rate limit) | 637 | 100.0% |
| S3 download errors | 0 | 0.0% |

## Eval Results Cross-Reference

| Metric | Count |
|---|---|
| Instances with eval results | 577 |
| Instances without eval results | 60 |
| Resolved (all tests pass) | 143 |
| Failed | 434 |

## Impact on Scores

| Metric | Value |
|---|---|
| **Reported resolve rate** | **143/577 = 24.8%** |

## Exit Status Distribution

### All instances

| Exit Status | Count | % |
|---|---|---|
| `submitted (exit_cost)` | 348 | 54.6% |
| `exit_cost` | 273 | 42.9% |
| `None` | 10 | 1.6% |
| `exit_error` | 4 | 0.6% |
| `submitted (exit_error)` | 2 | 0.3% |

### Rate-limited instances only

| Exit Status | Count |
|---|---|
