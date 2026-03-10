# SWE-bench Pro Rate Limit Analysis: claude-opus-4-1-paper

Analysis timestamp: 2026-03-10T10:07:21Z
Analysis time: 295.2s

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
| Instances with eval results | 663 |
| Instances without eval results | 67 |
| Resolved (all tests pass) | 162 |
| Failed | 501 |

## Impact on Scores

| Metric | Value |
|---|---|
| **Reported resolve rate** | **162/663 = 24.4%** |

## Exit Status Distribution

### All instances

| Exit Status | Count | % |
|---|---|---|
| `submitted (exit_cost)` | 539 | 73.8% |
| `submitted` | 70 | 9.6% |
| `None` | 61 | 8.4% |
| `submitted (exit_command_timeout)` | 19 | 2.6% |
| `exit_error` | 17 | 2.3% |
| `exit_cost` | 11 | 1.5% |
| `submitted (exit_error)` | 11 | 1.5% |
| `exit_command` | 1 | 0.1% |
| `submitted (exit_context)` | 1 | 0.1% |

### Rate-limited instances only

| Exit Status | Count |
|---|---|
