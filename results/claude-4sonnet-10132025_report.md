# SWE-bench Pro Rate Limit Analysis: claude-4sonnet-10132025

Analysis timestamp: 2026-03-10T10:02:24Z
Analysis time: 557.4s

## Summary

| Metric | Count | % |
|---|---|---|
| Total trajectories | 563 | 100% |
| Fatal rate limit error | 0 | 0.0% |
| Transient rate limit (recovered) | 0 | 0.0% |
| Clean (no rate limit) | 563 | 100.0% |
| S3 download errors | 0 | 0.0% |

## Eval Results Cross-Reference

| Metric | Count |
|---|---|
| Instances with eval results | 562 |
| Instances without eval results | 1 |
| Resolved (all tests pass) | 240 |
| Failed | 322 |

## Impact on Scores

| Metric | Value |
|---|---|
| **Reported resolve rate** | **240/562 = 42.7%** |

## Exit Status Distribution

### All instances

| Exit Status | Count | % |
|---|---|---|
| `submitted` | 510 | 90.6% |
| `submitted (exit_command_timeout)` | 32 | 5.7% |
| `None` | 10 | 1.8% |
| `submitted (exit_error)` | 4 | 0.7% |
| `submitted (exit_cost)` | 4 | 0.7% |
| `submitted (exit_total_execution_time)` | 1 | 0.2% |
| `exit_error` | 1 | 0.2% |
| `exit_command_timeout` | 1 | 0.2% |

### Rate-limited instances only

| Exit Status | Count |
|---|---|
