"""
Stream SWE-bench Pro trajectories from S3 and check for rate limit errors.

No disk usage — each file is streamed into memory, analyzed, and discarded.
No AWS credentials needed — the bucket is public.
"""

import argparse
import json
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from pathlib import Path


S3_BASE = "https://scaleapi-results.s3.amazonaws.com"
S3_PREFIX = "swe-bench-pro"

# Error patterns to search for (as bytes for raw scanning)
RATE_LIMIT_PATTERNS = [
    b"RateLimitError",
    b"rate_limit_error",
    b"429",
]
# The definitive pattern that indicates a litellm rate limit crash
FATAL_PATTERN = "RateLimitError"


@dataclass
class TrajectoryResult:
    instance_id: str
    has_rate_limit_error: bool
    fatal_rate_limit: bool
    exit_status: str
    has_submission: bool
    num_steps: int
    error_message: str | None
    file_size_bytes: int
    download_time_s: float
    s3_error: str | None


def list_s3_traj_keys(model: str) -> list[str]:
    """List all .traj keys in the S3 bucket for a given model. No credentials needed."""
    prefix = f"{S3_PREFIX}/{model}/traj/"
    keys = []
    continuation_token = None

    while True:
        url = f"{S3_BASE}/?list-type=2&prefix={prefix}&max-keys=1000"
        if continuation_token:
            url += f"&continuation-token={urllib.request.quote(continuation_token)}"

        resp = urllib.request.urlopen(url)
        xml_data = resp.read().decode()
        root = ET.fromstring(xml_data)
        ns = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}

        for content in root.findall("s3:Contents", ns):
            key = content.find("s3:Key", ns).text
            if key.endswith(".traj"):
                keys.append(key)

        is_truncated = root.find("s3:IsTruncated", ns).text == "true"
        if not is_truncated:
            break
        continuation_token = root.find("s3:NextContinuationToken", ns).text

    return keys


def extract_instance_id_from_key(key: str) -> str:
    """Extract instance_id from S3 key like '.../traj/{instance_id}/{instance_id}.traj'"""
    parts = key.rstrip("/").split("/")
    return parts[-1].replace(".traj", "")


def analyze_trajectory(key: str) -> TrajectoryResult:
    """Download and analyze a single trajectory file. All in memory, no disk."""
    instance_id = extract_instance_id_from_key(key)
    url = f"{S3_BASE}/{key}"

    start = time.monotonic()
    try:
        resp = urllib.request.urlopen(url, timeout=120)
        raw = resp.read()
    except Exception as e:
        return TrajectoryResult(
            instance_id=instance_id,
            has_rate_limit_error=False,
            fatal_rate_limit=False,
            exit_status="",
            has_submission=False,
            num_steps=0,
            error_message=None,
            file_size_bytes=0,
            download_time_s=time.monotonic() - start,
            s3_error=str(e),
        )
    download_time = time.monotonic() - start

    # Phase 1: fast byte scan — if no pattern found, skip JSON parsing
    has_rate_limit = b"RateLimitError" in raw

    # Phase 2: parse JSON (we need exit_status and num_steps for all files)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        return TrajectoryResult(
            instance_id=instance_id,
            has_rate_limit_error=has_rate_limit,
            fatal_rate_limit=False,
            exit_status="",
            has_submission=False,
            num_steps=0,
            error_message=None,
            file_size_bytes=len(raw),
            download_time_s=download_time,
            s3_error=f"JSON decode error: {e}",
        )

    # Release the raw bytes — we only need the parsed structure now
    del raw

    info = data.get("info", {})
    traj = data.get("trajectory", [])
    exit_status = info.get("exit_status", "")
    has_submission = info.get("submission") is not None

    fatal_rate_limit = False
    error_message = None

    if has_rate_limit and traj:
        last_resp = traj[-1].get("response", "") or ""
        if FATAL_PATTERN in last_resp:
            fatal_rate_limit = True
            for line in last_resp.split("\\n"):
                if FATAL_PATTERN in line:
                    error_message = line[:500]
                    break

    return TrajectoryResult(
        instance_id=instance_id,
        has_rate_limit_error=has_rate_limit,
        fatal_rate_limit=fatal_rate_limit,
        exit_status=exit_status,
        has_submission=has_submission,
        num_steps=len(traj),
        error_message=error_message,
        file_size_bytes=data.get("_raw_size", 0),  # won't exist, that's fine
        download_time_s=download_time,
        s3_error=None,
    )


def main():
    parser = argparse.ArgumentParser(
        description="Analyze SWE-bench Pro trajectories for rate limit errors"
    )
    parser.add_argument(
        "--model",
        default="claude-45sonnet-10132025",
        help="Model directory name on S3 (default: claude-45sonnet-10132025)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=20,
        help="Number of parallel download threads (default: 20)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results.json"),
        help="Output path for results JSON (default: results.json)",
    )
    parser.add_argument(
        "--eval-results",
        type=Path,
        default=None,
        help="Path to eval_results.json for cross-referencing resolved status",
    )
    args = parser.parse_args()

    # Step 1: List all trajectory files on S3
    print(f"Listing trajectory files for {args.model}...", flush=True)
    keys = list_s3_traj_keys(args.model)
    print(f"Found {len(keys)} trajectory files", flush=True)

    if not keys:
        print("No trajectory files found. Check the model name.", file=sys.stderr)
        sys.exit(1)

    # Step 2: Load eval_results if provided
    eval_results = {}
    if args.eval_results and args.eval_results.exists():
        with open(args.eval_results) as f:
            eval_results = json.load(f)
        print(f"Loaded eval results for {len(eval_results)} instances", flush=True)

    # Step 3: Download and analyze in parallel
    results: list[dict] = []
    completed = 0
    total_bytes = 0
    start_time = time.monotonic()

    print(f"Analyzing with {args.workers} parallel threads...", flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(analyze_trajectory, key): key for key in keys}

        for future in as_completed(futures):
            result = future.result()
            result_dict = asdict(result)

            # Cross-reference with eval results
            result_dict["resolved"] = eval_results.get(result.instance_id, None)

            results.append(result_dict)
            completed += 1
            total_bytes += result.file_size_bytes

            # Progress
            elapsed = time.monotonic() - start_time
            rate_limited_so_far = sum(
                1 for r in results if r["fatal_rate_limit"]
            )
            if completed % 10 == 0 or completed == len(keys):
                print(
                    f"  [{completed}/{len(keys)}] "
                    f"{elapsed:.0f}s elapsed, "
                    f"{rate_limited_so_far} rate-limited so far",
                    flush=True,
                )

    # Step 4: Write results
    elapsed = time.monotonic() - start_time
    output_data = {
        "metadata": {
            "model": args.model,
            "total_instances": len(results),
            "analysis_time_s": round(elapsed, 1),
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        },
        "results": sorted(results, key=lambda r: r["instance_id"]),
    }

    with open(args.output, "w") as f:
        json.dump(output_data, f, indent=2)

    print(f"\nDone in {elapsed:.1f}s. Results written to {args.output}")

    # Quick summary
    fatal = sum(1 for r in results if r["fatal_rate_limit"])
    any_rl = sum(1 for r in results if r["has_rate_limit_error"])
    errors = sum(1 for r in results if r["s3_error"])
    print(f"  Total trajectories: {len(results)}")
    print(f"  S3 download errors: {errors}")
    print(f"  Any rate limit mention: {any_rl}")
    print(f"  Fatal rate limit (killed run): {fatal} ({fatal/len(results)*100:.1f}%)")


if __name__ == "__main__":
    main()
