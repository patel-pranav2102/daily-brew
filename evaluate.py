"""Run real evaluation, --mock offline smoke test, or --reuse without API calls."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import time
import statistics
import baseline
import optimized
import llm
from pricing import get_prices, usd_inr

ROOT = Path(__file__).resolve().parent

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def inputs_hash():
    files = [*sorted((ROOT / "kb").glob("*.md")), ROOT / "eval/questions.txt", ROOT / "eval/expected.md"]
    files += [ROOT / n for n in ("baseline.py", "optimized.py", "retrieval.py", "llm.py", "evaluate.py", "pricing.py")]
    return digest({str(p.relative_to(ROOT)): p.read_text(encoding="utf-8") for p in files})

def load_inputs():
    qs = [q.strip() for q in (ROOT / "eval/questions.txt").read_text(encoding="utf-8").splitlines() if q.strip()]
    exp = {}
    for line in (ROOT / "eval/expected.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 3 and cells[0].isdigit():
            exp[int(cells[0])] = cells[2]
    if len(qs) != 15 or set(exp) != set(range(1, 16)):
        raise ValueError("Need 15 questions and 15 numbered expected answers.")
    return qs, exp

def validate_results(rows, qs):
    if not isinstance(rows, list) or len(rows) != len(qs):
        raise ValueError("Result count does not match questions.")
    for q, row in zip(qs, rows):
        if row.get("question") != q or not isinstance(row.get("answer"), str) or not row["answer"].strip():
            raise ValueError("Missing answer or mismatched question.")
        for key in ("input_tokens", "output_tokens", "latency_s"):
            v = row.get(key)
            if type(v) not in (int, float) or not math.isfinite(v) or v < 0:
                raise ValueError(f"Invalid {key}.")
            if key.endswith("tokens") and type(v) is not int:
                raise ValueError("Token counts must be integers.")

def validate_grades(grades, n, run_id):
    if grades.get("run_id") != run_id:
        raise ValueError("Grades belong to another run.")
    for name in ("baseline", "optimized"):
        values = grades.get(name)
        if not isinstance(values, list) or len(values) != n or any(v is not None and type(v) is not bool for v in values):
            raise ValueError(f"{name} grades must contain {n} true/false/null values.")

def summarize(rows, grades, prices, rate):
    n = len(rows)
    tin = sum(r["input_tokens"] for r in rows) / n
    tout = sum(r["output_tokens"] for r in rows) / n
    return {"avg_in": tin, "avg_out": tout,
            "cost": (tin * prices[0] + tout * prices[1]) / 1_000_000 * 1000 * rate,
            "latency": sum(r["latency_s"] for r in rows) / n,
            "good": sum(v is True for v in grades), "pending": sum(v is None for v in grades),
            "calls": sum(r.get("llm_called", True) for r in rows),
            "median_latency": statistics.median(r["latency_s"] for r in rows),
            "retry_wait": sum(r.get("retry_wait_s", 0) for r in rows),
            "http_attempts": sum(r.get("http_attempts", 0) for r in rows)}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--reuse", action="store_true")
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--write-readme", action="store_true")
    ap.add_argument("--interval", type=float, default=0, help="Benchmark spacing in seconds, outside answer latency")
    ap.add_argument("--resume", action="store_true", help="Continue a matching interrupted run from its checkpoint")
    args = ap.parse_args()
    if not math.isfinite(args.interval) or args.interval < 0 or args.interval > 60:
        raise ValueError("--interval must be between 0 and 60 seconds.")
    if args.resume and args.reuse:
        raise ValueError("Use --resume for an unfinished run or --reuse for a completed run.")
    os.chdir(ROOT)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.write_readme and (args.mock or not args.reuse):
        raise ValueError("Publish only with --reuse --write-readme after grading a real run.")
    qs, exp = load_inputs()
    folder = ROOT / "eval/mock" if args.mock else ROOT
    grade_path = folder / "grades.json" if args.mock else ROOT / "eval/grades.json"
    sheet_path = folder / "grading_sheet.md" if args.mock else ROOT / "eval/grading_sheet.md"
    meta_path = folder / "results_metadata.json"
    paths = {n: folder / f"results_{n}.json" for n in ("baseline", "optimized")}
    if args.reuse:
        meta = read_json(meta_path)
        if meta["mock"] != args.mock or meta["inputs_hash"] != inputs_hash():
            raise ValueError("Saved run uses different code/KB/questions or mock mode.")
        results = {n: read_json(p) for n, p in paths.items()}
        if digest(results) != meta["results_hash"]:
            raise ValueError("Saved answers changed since recording.")
        grades = read_json(grade_path)
    else:
        if not args.mock and any(p.exists() for p in [meta_path, *paths.values()]):
            raise ValueError("Results exist. Use --reuse, or archive old results and grades before a new run.")
        if args.mock:
            llm.PROVIDER, llm.MODEL = "mock", "mock"
            prices, rate = (0.0, 0.0), 1.0
        else:
            if llm.PROVIDER == "mock":
                raise ValueError("Configure .env for a real provider, or explicitly use --mock.")
            prices, rate = get_prices(), usd_inr()
            if not os.getenv("PRICE_SOURCE") or not os.getenv("PRICE_CHECKED_ON"):
                raise ValueError("Set PRICE_SOURCE and PRICE_CHECKED_ON in .env.")
        folder.mkdir(parents=True, exist_ok=True)
        checkpoint = folder / "results_checkpoint.json"
        config = {"inputs_hash": inputs_hash(), "provider": llm.PROVIDER, "model": llm.MODEL,
                  "prices": list(prices), "usd_inr": rate, "interval_s": args.interval, "mock": args.mock}
        if args.resume:
            state = read_json(checkpoint)
            if state["config"] != config:
                raise ValueError("Checkpoint configuration differs; restore the original configuration or archive it.")
            results = state["results"]
            if digest(results) != state["results_hash"]:
                raise ValueError("Checkpoint answers changed since recording.")
            for rows in results.values():
                validate_results(rows, qs[:len(rows)])
        else:
            if checkpoint.exists() and not args.mock:
                raise ValueError("Unfinished run exists. Use --resume with the same --interval.")
            results = {"baseline": [], "optimized": []}
        optimized.clear_cache()  # Unique-question comparison must never use a prewarmed cache.
        answered = 0
        # Alternate versions so network/load drift is not confined to one entire block.
        for i, q in enumerate(qs):
            for name, module in (("baseline", baseline), ("optimized", optimized)):
                if i < len(results[name]):
                    continue
                if answered and args.interval and not args.mock:
                    time.sleep(args.interval)
                print(f"[{name}] {i+1}/{len(qs)}", flush=True)
                llm.reset_metrics()
                row = module.answer(q)
                row.update(llm.request_metrics())
                validate_results([row], [q])
                results[name].append(row)
                write_json(checkpoint, {"config": config, "results": results, "results_hash": digest(results)})
                answered += 1
        run_id = digest(results)
        meta = {"run_id": run_id, "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
                "provider": llm.PROVIDER, "model": llm.MODEL, "mock": args.mock,
                "prices_usd_per_m": prices, "usd_inr": rate,
                "price_source": os.getenv("PRICE_SOURCE", ""), "price_checked_on": os.getenv("PRICE_CHECKED_ON", ""),
                "inputs_hash": inputs_hash(), "results_hash": run_id,
                "benchmark_interval_s": args.interval, "execution_order": "question-major, baseline then optimized",
                "cache_state": "cold at run start; unique questions", "resumed": args.resume}
        grades = {"run_id": run_id, "baseline": [None] * len(qs), "optimized": [None] * len(qs)}
        folder.mkdir(parents=True, exist_ok=True)
        for name, path in paths.items():
            write_json(path, results[name])
        write_json(meta_path, meta)
        write_json(grade_path, grades)
        checkpoint.unlink()
    for rows in results.values():
        validate_results(rows, qs)
    validate_grades(grades, len(qs), meta["run_id"])
    sheet = ["# " + ("MOCK ONLY - not quality evidence" if args.mock else "Manual grading sheet"),
             "Mark true/false in the matching grades.json; leave unreviewed answers null."]
    for i, q in enumerate(qs, 1):
        sheet += [f"## {i}. {q}", f"Expected: {exp[i]}"]
        for name in ("baseline", "optimized"):
            row = results[name][i-1]
            sheet += [f"**{name}:** {row['answer']}"]
            if name == "optimized":
                sheet += [f"Route: {row['route']}; KB: {row['retrieved_ids']}"]
    sheet_path.write_text("\n\n".join(sheet) + "\n", encoding="utf-8")
    if args.mock:
        print("MOCK ONLY: offline workflow passed. No measured cost or answer-quality claim.")
        return
    lines = [f"Model: {meta['provider']}/{meta['model']}; run: {meta['recorded_at_utc']}.",
             f"Prices: {meta['prices_usd_per_m']} USD/M input/output; USD_INR={meta['usd_inr']} (conversion assumption).",
             f"Pricing source: {meta['price_source']} (checked {meta['price_checked_on']}).", "",
             "| Version | Avg input tokens | Avg output tokens | Est. cost / 1,000 Qs (INR) | Avg latency (s) | Good answers (of 15) |",
             "|---|---|---|---|---|---|"]
    summaries = {}
    for name, label in (("baseline", "Baseline"), ("optimized", "Mine")):
        s = summarize(results[name], grades[name], meta["prices_usd_per_m"], meta["usd_inr"])
        summaries[name] = s
        quality = f"{s['good']}/15" if not s["pending"] else f"Pending ({s['pending']} ungraded)"
        lines += [f"| {label} | {s['avg_in']:.2f} | {s['avg_out']:.2f} | {s['cost']:.4f} | {s['latency']:.4f} | {quality} |"]
    lines += ["", f"Optimized LLM calls: {summaries['optimized']['calls']}/15."]
    lines += [f"Benchmark spacing: {meta.get('benchmark_interval_s', 0)}s outside each answer timer. "
              "Answer latency includes any HTTP retries and their waits."]
    for name, s in summaries.items():
        lines += [f"{name}: median latency {s['median_latency']:.4f}s; total retry wait {s['retry_wait']:.3f}s; "
                  f"HTTP attempts {s['http_attempts']}."]
    if not any(s["pending"] for s in summaries.values()):
        method = grades.get("method", "manual")
        lines += [f"Grading method: {method}."]
        if method == "AI-assisted rubric review":
            lines += ["These are assistant-assigned grades, not independent human grades. Candidate review is pending. "
                      "See eval/grading_rationale.md for each decision."]
        worse = [str(i+1) for i, (b, o) in enumerate(zip(grades["baseline"], grades["optimized"])) if b and not o]
        lines += ["Questions worse than baseline: " + (", ".join(worse) if worse else "none in this test set") + "."]
    report = "\n".join(lines) + "\n"
    print(report)
    (ROOT / "eval/results_summary.md").write_text(report, encoding="utf-8")
    if args.write_readme:
        if any(s["pending"] for s in summaries.values()):
            raise ValueError("Grade all 30 answers before publishing README results.")
        path = ROOT / "README.md"
        text = path.read_text(encoding="utf-8")
        start, end = "<!-- RESULTS:START -->", "<!-- RESULTS:END -->"
        if text.count(start) != 1 or text.count(end) != 1:
            raise ValueError("README result markers missing or duplicated.")
        before, tail = text.split(start)
        _, after = tail.split(end)
        path.write_text(before + start + "\n" + report + end + after, encoding="utf-8")

if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, RuntimeError) as error:
        raise SystemExit(f"Evaluation stopped: {error}") from None
