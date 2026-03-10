# SWE-bench Pro Rate Limit Analysis: gpt-5-250-turns-10132025

Analysis timestamp: 2026-03-10T10:59:44Z
Analysis time: 824.8s

## Summary

| Metric | Count | % |
|---|---|---|
| Total trajectories | 730 | 100% |
| Fatal rate limit error | 0 | 0.0% |
| Transient rate limit (recovered) | 0 | 0.0% |
| Clean (no rate limit) | 730 | 100.0% |
| S3 download errors | 0 | 0.0% |

## Eval Results Cross-Reference

| Metric | Count |
|---|---|
| Instances with eval results | 729 |
| Instances without eval results | 1 |
| Resolved (all tests pass) | 265 |
| Failed | 464 |

## Impact on Scores

| Metric | Value |
|---|---|
| **Reported resolve rate** | **265/729 = 36.4%** |

## Exit Status Distribution

### All instances

| Exit Status | Count | % |
|---|---|---|
| `submitted` | 438 | 60.0% |
| `submitted (exit_command_timeout)` | 78 | 10.7% |
| `submitted (exit_context)` | 63 | 8.6% |
| `exit_error` | 53 | 7.3% |
| `exit_command_timeout` | 24 | 3.3% |
| `submitted (exit_error)` | 20 | 2.7% |
| `submitted (exit_total_execution_time)` | 18 | 2.5% |
| `exit_total_execution_time` | 13 | 1.8% |
| `exit_context` | 9 | 1.2% |
| `exit_format` | 7 | 1.0% |
| `submitted (exit_format)` | 5 | 0.7% |
| `submitted (exit_cost)` | 1 | 0.1% |
| `None` | 1 | 0.1% |

### Rate-limited instances only

| Exit Status | Count |
|---|---|
