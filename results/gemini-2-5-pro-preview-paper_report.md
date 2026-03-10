# SWE-bench Pro Rate Limit Analysis: gemini-2-5-pro-preview-paper

Analysis timestamp: 2026-03-10T10:12:31Z
Analysis time: 227.9s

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
| Instances with eval results | 719 |
| Instances without eval results | 11 |
| Resolved (all tests pass) | 90 |
| Failed | 629 |

## Impact on Scores

| Metric | Value |
|---|---|
| **Reported resolve rate** | **90/719 = 12.5%** |

## Exit Status Distribution

### All instances

| Exit Status | Count | % |
|---|---|---|
| `submitted (exit_cost)` | 405 | 55.5% |
| `submitted` | 220 | 30.1% |
| `submitted (exit_command_timeout)` | 32 | 4.4% |
| `submitted (exit_format)` | 23 | 3.2% |
| `exit_cost` | 13 | 1.8% |
| `None` | 11 | 1.5% |
| `submitted (exit_error)` | 7 | 1.0% |
| `submitted (exit_context)` | 7 | 1.0% |
| `exit_command_timeout` | 6 | 0.8% |
| `exit_format` | 5 | 0.7% |
| `exit_error` | 1 | 0.1% |

### Rate-limited instances only

| Exit Status | Count |
|---|---|
