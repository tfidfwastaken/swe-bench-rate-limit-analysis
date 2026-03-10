# SWE-bench Pro Rate Limit Analysis: gpt-4o-paper

Analysis timestamp: 2026-03-10T10:45:57Z
Analysis time: 195.5s

## Summary

| Metric | Count | % |
|---|---|---|
| Total trajectories | 643 | 100% |
| Fatal rate limit error | 0 | 0.0% |
| Transient rate limit (recovered) | 0 | 0.0% |
| Clean (no rate limit) | 643 | 100.0% |
| S3 download errors | 0 | 0.0% |

## Eval Results Cross-Reference

| Metric | Count |
|---|---|
| Instances with eval results | 619 |
| Instances without eval results | 24 |
| Resolved (all tests pass) | 36 |
| Failed | 583 |

## Impact on Scores

| Metric | Value |
|---|---|
| **Reported resolve rate** | **36/619 = 5.8%** |

## Exit Status Distribution

### All instances

| Exit Status | Count | % |
|---|---|---|
| `submitted` | 569 | 88.5% |
| `None` | 18 | 2.8% |
| `submitted (exit_command_timeout)` | 17 | 2.6% |
| `exit_format` | 10 | 1.6% |
| `submitted (exit_format)` | 7 | 1.1% |
| `exit_error` | 6 | 0.9% |
| `submitted (exit_cost)` | 6 | 0.9% |
| `submitted (exit_error)` | 5 | 0.8% |
| `exit_command_timeout` | 5 | 0.8% |

### Rate-limited instances only

| Exit Status | Count |
|---|---|
