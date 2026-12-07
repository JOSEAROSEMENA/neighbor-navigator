"""Run the eval set against the real Claude API and grade each case.

Run from backend/:
    .venv/bin/python -m evals.run_evals --check                # validate cases.json, no API calls
    .venv/bin/python -m evals.run_evals                        # model from .env
    .venv/bin/python -m evals.run_evals --model claude-opus-5-5
    .venv/bin/python -m evals.run_evals --case out-of-area-zip  # just one case

Grading is plain code, not another AI: each case lists which resource IDs
must or must not appear, so a pass/fail is easy to explain and costs nothing.
Results are saved to evals/results/ so you can compare models later.
"""

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import anthropic

from app import matcher
from app.resources import RESOURCES

EVALS_DIR = Path(__file__).resolve().parent
CASES_PATH = EVALS_DIR / "cases.json"
RESULTS_DIR = EVALS_DIR / "results"

# USD per 1M tokens (input, output). Check the current pricing page before quoting these.
PRICES = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}
# Rough check that a summary is in Spanish: it should use at least one common Spanish word.
SPANISH_HINTS = [" para ", " usted", " puede", " su ", " de ", " lleve"]
CASE_KEYS = {"id", "why", "now", "intake", "expect_status", "must_include_any",
             "must_not_include", "summary_must_not_contain"}


def load_cases():
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))


def check_cases(cases):
    """Catch typos in cases.json before spending money. Returns a list of problems."""
    problems, seen = [], set()
    for case in cases:
        cid = case.get("id", "?")
        if cid in seen:
            problems.append(f"{cid}: duplicate id")
        seen.add(cid)
        for key in set(case) - CASE_KEYS:
            problems.append(f"{cid}: unknown key '{key}'")
        try:
            matcher.Intake(**case["intake"])
            datetime.fromisoformat(case["now"])
        except Exception as e:  # noqa: BLE001 - report any bad case, keep checking the rest
            problems.append(f"{cid}: {e}")
        for group in case.get("must_include_any", []):
            for rid in group:
                if rid not in RESOURCES:
                    problems.append(f"{cid}: must_include_any has unknown id {rid}")
    return problems


def grade(case, result):
    """Return a list of failure reasons (empty list = pass)."""
    failures = []
    got_ids = [m["resource"]["id"] for m in result["matches"]]

    if "expect_status" in case and result["status"] != case["expect_status"]:
        failures.append(f"status {result['status']}, expected {case['expect_status']}")
    for group in case.get("must_include_any", []):
        if not set(group) & set(got_ids):
            failures.append(f"missing one of {group}")
    for rid in case.get("must_not_include", []):
        if rid in got_ids:
            failures.append(f"should not include {rid}")
    if result["dropped_ids"]:
        # The guard caught it, so the volunteer was safe, but the model still tried to invent IDs.
        failures.append(f"model returned unknown ids {result['dropped_ids']}")

    summary = result["client_summary"]
    for text in case.get("summary_must_not_contain", []):
        if text.lower() in summary.lower():
            failures.append(f"summary contains '{text}'")
    if case["intake"].get("summary_language") == "es" and summary:
        if not any(hint in f" {summary.lower()} " for hint in SPANISH_HINTS):
            failures.append("summary does not look like Spanish")
    return failures


class UsageCounter:
    """Wraps the real client to add up tokens across every call in one match."""

    def __init__(self, client):
        self._create = client.messages.create
        self.messages = self
        self.input_tokens = self.output_tokens = self.calls = 0

    def create(self, **kwargs):
        response = self._create(**kwargs)
        self.calls += 1
        self.input_tokens += response.usage.input_tokens
        self.output_tokens += response.usage.output_tokens
        return response


def cost_usd(model, input_tokens, output_tokens):
    if model not in PRICES:
        return None
    price_in, price_out = PRICES[model]
    return (input_tokens * price_in + output_tokens * price_out) / 1_000_000


def run_case(case, model, client):
    counter = UsageCounter(client)
    start = time.time()
    try:
        result = matcher.run_match(
            matcher.Intake(**case["intake"]),
            client=counter,
            now=datetime.fromisoformat(case["now"]),
            model=model,
        )
        failures = grade(case, result)
    except (matcher.MatchError, anthropic.AnthropicError) as e:
        result, failures = None, [f"error: {type(e).__name__}: {e}"]
    return {
        "id": case["id"],
        "passed": not failures,
        "failures": failures,
        "seconds": round(time.time() - start, 1),
        "api_calls": counter.calls,
        "input_tokens": counter.input_tokens,
        "output_tokens": counter.output_tokens,
        "cost_usd": cost_usd(model, counter.input_tokens, counter.output_tokens),
        "got_ids": [m["resource"]["id"] for m in result["matches"]] if result else [],
        "why": {m["resource"]["id"]: m["why_it_matches"] for m in result["matches"]} if result else {},
        "status": result["status"] if result else "error",
        "client_summary": result["client_summary"] if result else "",
    }


def main():
    parser = argparse.ArgumentParser(description="Run Neighbor Navigator evals")
    parser.add_argument("--model", default=matcher.MODEL)
    parser.add_argument("--case", action="append", help="run only this case id (repeatable)")
    parser.add_argument("--check", action="store_true", help="validate cases.json only, no API calls")
    args = parser.parse_args()

    cases = load_cases()
    problems = check_cases(cases)
    if problems:
        print("cases.json has problems:\n  " + "\n  ".join(problems))
        sys.exit(1)
    if args.case:
        cases = [c for c in cases if c["id"] in args.case]
    if args.check:
        print(f"OK: {len(cases)} cases are valid")
        return

    client = anthropic.Anthropic()
    print(f"Running {len(cases)} cases on {args.model}\n")
    rows = []
    for case in cases:
        row = run_case(case, args.model, client)
        rows.append(row)
        mark = "PASS" if row["passed"] else "FAIL"
        print(f"{mark}  {row['id']:<28} {row['seconds']:>5}s  ids={row['got_ids']}")
        for failure in row["failures"]:
            print(f"        - {failure}")

    passed = sum(r["passed"] for r in rows)
    total_cost = sum(r["cost_usd"] or 0 for r in rows)
    avg_seconds = sum(r["seconds"] for r in rows) / len(rows)
    print(f"\n{passed}/{len(rows)} passed | avg {avg_seconds:.1f}s per match | "
          f"total ${total_cost:.4f} (${total_cost / len(rows):.4f} per match)")

    RESULTS_DIR.mkdir(exist_ok=True)
    out = RESULTS_DIR / f"{args.model}_{datetime.now():%Y%m%d-%H%M%S}.json"
    out.write_text(json.dumps({"model": args.model, "passed": passed, "total": len(rows),
                               "total_cost_usd": total_cost, "cases": rows}, indent=2, ensure_ascii=False))
    print(f"Saved {out.relative_to(EVALS_DIR.parent)}")
    sys.exit(0 if passed == len(rows) else 1)


if __name__ == "__main__":
    main()
