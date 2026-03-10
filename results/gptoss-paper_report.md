# SWE-bench Pro Rate Limit Analysis: gptoss-paper

Analysis timestamp: 2026-03-10T11:34:18Z
Analysis time: 275.2s

## Summary

| Metric | Count | % |
|---|---|---|
| Total trajectories | 728 | 100% |
| Fatal rate limit error | 0 | 0.0% |
| Transient rate limit (recovered) | 0 | 0.0% |
| Clean (no rate limit) | 728 | 100.0% |
| S3 download errors | 0 | 0.0% |

## Eval Results Cross-Reference

| Metric | Count |
|---|---|
| Instances with eval results | 728 |
| Instances without eval results | 0 |
| Resolved (all tests pass) | 118 |
| Failed | 610 |

## Impact on Scores

| Metric | Value |
|---|---|
| **Reported resolve rate** | **118/728 = 16.2%** |

## Exit Status Distribution

### All instances

| Exit Status | Count | % |
|---|---|---|
| `submitted (exit_cost)` | 341 | 46.8% |
| `exit_cost` | 223 | 30.6% |
| `exit_format` | 66 | 9.1% |
| `submitted` | 48 | 6.6% |
| `submitted (exit_format)` | 29 | 4.0% |
| `exit_error` | 10 | 1.4% |
| `exit_total_execution_time` | 3 | 0.4% |
| `exit_command_timeout` | 2 | 0.3% |
| `submitted (exit_total_execution_time)` | 2 | 0.3% |
| `submitted (exit_error)` | 2 | 0.3% |
| `submitted (exit_command_timeout)` | 2 | 0.3% |

### Rate-limited instances only

| Exit Status | Count |
|---|---|
