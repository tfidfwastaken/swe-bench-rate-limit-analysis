# API rate limit errors silently counted as benchmark failures in SWE-bench Pro evaluation

## Summary

We analyzed all publicly available SWE-bench Pro trajectories (9,338 runs across 13 models) and found that **36 out of 730 Claude Sonnet 4.5 trajectories (4.9%) were terminated by Anthropic API rate limit errors** (`litellm.RateLimitError: 429`). These infrastructure failures are scored as benchmark failures with no mechanism to flag or exclude them, resulting in a **+1.3 percentage point undercount** of the model's resolve rate.

The issue is not Sonnet-4.5-specific in principle — GLM-4.5 (2 instances) and Kimi-K2 (1 instance) also hit Fireworks AI rate limits — but the Anthropic rate limit disproportionately affected the Sonnet 4.5 run.

## Root Cause

The SWE-agent harness routes API calls through a LiteLLM proxy (`litellm.ml.scaleinternal.com`). When the Anthropic org-level rate limit of **2,000,000 input tokens/min** is exceeded, `litellm.RateLimitError` is raised. This error is:

1. **Retried by tenacity** (it's not in the `retry_if_not_exception_type` list in `models.py`), but if the rate limit persists, all retries fail.
2. **Caught by the generic `except Exception` handler** in `agents.py:forward_with_handling()` — there's no specific `except litellm.RateLimitError` clause.
3. **Classified as `exit_error`** with the message `"Exit due to unknown error: litellm.RateLimitError..."`.
4. **Auto-submitted** with whatever partial patch exists (or `submission: None` if no edits were made).
5. **Included in evaluation** — `merge_predictions.py` converts `None` patches to empty strings, and `swe_bench_pro_eval.py` scores every entry in the predictions file.

The `should_skip()` method in `run_batch.py` *does* recognize `exit_error` as unreliable and deletes such trajectories on re-runs, but **no equivalent filter exists in the evaluation pipeline**.

## Evidence

### Full scan of all available trajectories on S3

We streamed all `.traj` files from `s3://scaleapi-results/swe-bench-pro/` and checked each for `RateLimitError` in the final trajectory step.

| Model | Trajectories | Fatal Rate Limit | RL % | Provider |
|---|---|---|---|---|
| **claude-45sonnet-10132025** | **730** | **36** | **4.9%** | Anthropic |
| glm-4p5-10222025 | 730 | 2 | 0.3% | Fireworks AI |
| kimi-paper | 729 | 1 | 0.1% | Fireworks AI |
| claude-45haiku-10222025 | 729 | 0 | 0.0% | Anthropic |
| claude-4sonnet-10132025 | 563 | 0 | 0.0% | Anthropic |
| claude-opus-4-1-paper | 730 | 0 | 0.0% | Anthropic |
| claude-sonnet-4-paper | 637 | 0 | 0.0% | Anthropic |
| gemini-2-5-pro-preview-paper | 730 | 0 | 0.0% | Google |
| gpt-4o-paper | 643 | 0 | 0.0% | OpenAI |
| gpt-5-250-turns-10132025 | 730 | 0 | 0.0% | OpenAI |
| gpt-5-codex-debug-oct22 | 729 | 0 | 0.0% | OpenAI |
| gpt-5-high-paper | 730 | 0 | 0.0% | OpenAI |
| gptoss-paper | 728 | 0 | 0.0% | OpenAI |

Zero rate limit errors were transient-and-recovered across all 9,338 trajectories. Every rate limit hit was fatal.

### Impact on Claude Sonnet 4.5 scores

| Metric | Value |
|---|---|
| Reported resolve rate | 319/730 = **43.7%** |
| Fatal rate-limited instances | 36 (4.9% of total) |
| Rate-limited → still resolved (lucky auto-submit) | 7 |
| Rate-limited → failed (unfair penalty) | 29 |
| Rate-limited → no patch at all | 8 |
| **Adjusted resolve rate** (excluding rate-limited) | **312/694 = 45.0%** |
| Score delta | **+1.3 pp** |

### Affected repositories

Rate limit errors are spread across 11 repositories, not concentrated in a single repo:

| Repository | Rate-Limited Instances |
|---|---|
| ansible/ansible | 6 |
| gravitational/teleport | 5 |
| element-hq/element-web | 4 |
| navidrome/navidrome | 4 |
| NodeBB/NodeBB | 3 |
| future-architect/vuls | 3 |
| internetarchive/openlibrary | 3 |
| qutebrowser/qutebrowser | 3 |
| flipt-io/flipt | 2 |
| protonmail/webclients | 2 |
| tutao/tutanota | 1 |

### Sample error from trajectory

```
Exit due to unknown error: litellm.RateLimitError: Error code: 429 -
{'error': {'message': 'litellm.RateLimitError: AnthropicException -
{"type":"error","error":{"type":"rate_limit_error","message":"This request
would exceed the rate limit for your organization (...) of 2,000,000 input
tokens per minute."}}'}}
```

### Behavior on error

Of the 36 rate-limited instances:
- **28 had partial patches** auto-submitted (`exit_status: "submitted (exit_error)"`) — the model was mid-work when cut off. 7 of these still resolved by luck.
- **8 had no patch** (`exit_status: "exit_error"`, `submission: None`) — hit the limit too early. These get `model_patch: ""` in `preds.json` via `merge_predictions.py`, guaranteeing failure.
- Median steps before kill: **40** (range: 2–81, mean: 39).

## Code path analysis

### Where the error is caught (`sweagent/agent/agents.py`)

```python
# forward_with_handling() — no specific handler for RateLimitError
except Exception as e:
    return handle_error_with_autosubmission(
        "exit_error",
        f"Exit due to unknown error: {e}",
    )
```

### Where should_skip recognizes it as unreliable (`sweagent/run/run_batch.py`)

```python
# On re-run, exit_error instances are deleted and retried
if exit_status == "early_exit" or exit_status is None or "exit_error" in exit_status:
    log_path.unlink()
    return False  # re-run this instance
```

### Where the evaluation does NOT filter it (`sweagent/run/merge_predictions.py`)

```python
# None patches become empty strings — included in evaluation
_data["model_patch"] = str(_data["model_patch"]) if _data["model_patch"] is not None else ""
```

### Where the scoring counts it as a failure (`swe_bench_pro_eval.py`)

```python
# Any exception or None output → False
eval_results[patch_sample["instance_id"]] = False

# Final score = simple ratio, no exclusions
print("Overall accuracy: ", sum(eval_results.values()) / len(eval_results))
```

## Suggested fixes

### Short-term: flag infra failures in eval output

Add an `excluded` or `infra_failure` field to the predictions or eval results when `exit_status` contains `exit_error` and the trajectory mentions `RateLimitError`. Compute resolve rate both with and without these instances.

### Medium-term: handle rate limits explicitly in the agent

Add `litellm.RateLimitError` to the specific exception handlers in `forward_with_handling()`, similar to how `ContextWindowExceededError` and `CostLimitExceededError` are handled. Options:
- Wait and retry with longer backoff (the current tenacity config retries but may not wait long enough)
- Set a distinct `exit_status` like `"exit_rate_limit"` so the eval pipeline can filter on it
- Exclude from evaluation automatically

### Long-term: evaluation pipeline should distinguish harness failure from model failure

The `_is_promising_patch()` function already exists and checks `exit_status == "submitted"` — a similar check could gate inclusion in the final score calculation.

## Reproduction

Analysis code: [link to repo/gist if published]

```bash
# Stream trajectories from public S3 and check for rate limits — no disk needed
git clone <this-repo>
cd swe-bench-rate-limit-analysis
uv run python -m swe_bench_rate_limit_analysis.analyze \
  --model claude-45sonnet-10132025 \
  --workers 20
uv run python -m swe_bench_rate_limit_analysis.report
```

The S3 bucket (`scaleapi-results`) is publicly readable; no AWS credentials required.
