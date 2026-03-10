# SWE-bench Pro Rate Limit Analysis: gpt-5-codex-debug-oct22

Analysis timestamp: 2026-03-10T11:24:28Z
Analysis time: 1482.5s

## Summary

| Metric | Count | % |
|---|---|---|
| Total trajectories | 729 | 100% |
| Fatal rate limit error | 0 | 0.0% |
| Transient rate limit (recovered) | 0 | 0.0% |
| Clean (no rate limit) | 729 | 100.0% |
| S3 download errors | 0 | 0.0% |

## Exit Status Distribution

### All instances

| Exit Status | Count | % |
|---|---|---|
| `submitted` | 279 | 38.3% |
| `submitted (exit_total_execution_time)` | 98 | 13.4% |
| `submitted (exit_context)` | 90 | 12.3% |
| `submitted (exit_command_timeout)` | 72 | 9.9% |
| `exit_error` | 45 | 6.2% |
| `None` | 40 | 5.5% |
| `exit_total_execution_time` | 35 | 4.8% |
| `submitted (exit_error)` | 27 | 3.7% |
| `exit_context` | 16 | 2.2% |
| `exit_command_timeout` | 15 | 2.1% |
| `submitted (exit_cost)` | 10 | 1.4% |
| `exit_cost` | 2 | 0.3% |

### Rate-limited instances only

| Exit Status | Count |
|---|---|
