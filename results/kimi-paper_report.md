# SWE-bench Pro Rate Limit Analysis: kimi-paper

Analysis timestamp: 2026-03-10T11:40:43Z
Analysis time: 382.8s

## Summary

| Metric | Count | % |
|---|---|---|
| Total trajectories | 729 | 100% |
| Fatal rate limit error | 1 | 0.1% |
| Transient rate limit (recovered) | 0 | 0.0% |
| Clean (no rate limit) | 728 | 99.9% |
| S3 download errors | 0 | 0.0% |

## Eval Results Cross-Reference

| Metric | Count |
|---|---|
| Instances with eval results | 729 |
| Instances without eval results | 0 |
| Resolved (all tests pass) | 202 |
| Failed | 527 |

## Impact on Scores

| Metric | Value |
|---|---|
| **Reported resolve rate** | **202/729 = 27.7%** |
| Rate-limited instances (fatal) | 1 (0.1% of all) |
| Rate-limited → resolved (lucky auto-submit) | 0 |
| Rate-limited → failed (unfair penalty) | 1 |
| Rate-limited → no eval data | 0 |
| **Clean resolve rate** (excl fatal RL from both num & denom) | **202/728 = 27.7%** |
| Score delta (clean - reported) | +0.0 pp |

## Rate-Limited Instance Details

| Submission? | Resolved? | Count |
|---|---|---|
| Has patch | Failed | 1 |

## Exit Status Distribution

### All instances

| Exit Status | Count | % |
|---|---|---|
| `submitted (exit_cost)` | 384 | 52.7% |
| `submitted` | 232 | 31.8% |
| `submitted (exit_command_timeout)` | 65 | 8.9% |
| `submitted (exit_error)` | 12 | 1.6% |
| `submitted (exit_context)` | 11 | 1.5% |
| `exit_command_timeout` | 10 | 1.4% |
| `exit_error` | 9 | 1.2% |
| `exit_format` | 3 | 0.4% |
| `submitted (exit_total_execution_time)` | 2 | 0.3% |
| `submitted (exit_format)` | 1 | 0.1% |

### Rate-limited instances only

| Exit Status | Count |
|---|---|
| `submitted (exit_error)` | 1 |

## Steps Before Rate Limit Kill

| Metric | Value |
|---|---|
| Min steps | 33 |
| Median steps | 33 |
| Max steps | 33 |
| Mean steps | 33.0 |

## All Fatal Rate-Limited Instances

| Instance | Exit Status | Has Patch | Steps | Resolved |
|---|---|---|---|---|
| `ansible__ansible-ecea15c508f0e081525be036cf76bbb56dbcdd9d-vba6da65a...` | `submitted (exit_error)` | ✅ | 33 | ❌ |
