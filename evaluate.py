"""Run baseline vs optimized on eval/questions.txt and print the README results table.

    python evaluate.py            # calls the LLM for both versions, writes results_*.json
    python evaluate.py --reuse    # re-use results_*.json (re-score after editing grades)

Good-answer counts come from eval/grades.json, which YOU fill in by hand (true/false per question,
same order as questions.txt). A grading sheet is generated at eval/grading_sheet.md to make that easy.
"""
import argparse, json, os, re
import baseline, optimized
from llm import PROVIDER, MODEL
from pricing import get_prices, usd_inr

Q_PATH, EXP_PATH, GRADES = "eval/questions.txt", "eval/expected.md", "eval/grades.json"


def load_questions():
    return [q.strip() for q in open(Q_PATH, encoding="utf-8") if q.strip()]


def load_expected():
    exp = {}
    for line in open(EXP_PATH, encoding="utf-8"):
        m = re.match(r"^\|\s*(\d+)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|?\s*$", line)
        if m:
            exp[int(m[1])] = m[3]
    return exp


def run_or_load(name, mod, qs, reuse):
    path = f"results_{name}.json"
    if reuse and os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    res = []
    for i, q in enumerate(qs, 1):
        print(f"[{name}] {i}/{len(qs)}", end="\r")
        res.append(mod.answer(q))
    json.dump(res, open(path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    return res


def summarize(res, grades):
    n = len(res)
    avg_in = sum(r["input_tokens"] for r in res) / n
    avg_out = sum(r["output_tokens"] for r in res) / n
    p_in, p_out = get_prices()
    usd_per_q = (avg_in * p_in + avg_out * p_out) / 1_000_000
    g = grades or [None] * n
    good, ungraded = sum(1 for x in g if x is True), sum(1 for x in g if x is None)
    return {"avg_in": avg_in, "avg_out": avg_out, "inr_per_1000": usd_per_q * 1000 * usd_inr(),
            "avg_latency": sum(r["latency_s"] for r in res) / n,
            "llm_calls": sum(1 for r in res if r.get("llm_called", True)),
            "good": good, "ungraded": ungraded, "n": n}


def write_grading_sheet(qs, base, opt, exp):
    with open("eval/grading_sheet.md", "w", encoding="utf-8") as f:
        f.write("# Grading sheet (generated): mark true/false in eval/grades.json\n\n")
        for i, q in enumerate(qs):
            f.write(f"## {i+1}. {q}\n**Expected:** {exp.get(i+1, '?')}\n\n"
                    f"**Baseline:** {base[i]['answer']}\n\n"
                    f"**Optimized** ({opt[i]['route']}, KB={opt[i]['retrieved_ids']}): {opt[i]['answer']}\n\n---\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reuse", action="store_true")
    a = ap.parse_args()
    qs, exp = load_questions(), load_expected()
    base = run_or_load("baseline", baseline, qs, a.reuse)
    opt = run_or_load("optimized", optimized, qs, a.reuse)
    write_grading_sheet(qs, base, opt, exp)
    if not os.path.exists(GRADES):
        json.dump({"baseline": [None] * len(qs), "optimized": [None] * len(qs)}, open(GRADES, "w"), indent=2)
    grades = json.load(open(GRADES))
    p_in, p_out = get_prices()
    print(f"\nModel: {PROVIDER}/{MODEL}  |  price ${p_in}/M in, ${p_out}/M out  |  USD_INR={usd_inr()}")
    print("Cost/1000 Qs (INR) = (avg_in*price_in + avg_out*price_out)/1e6 * 1000 * USD_INR\n")
    print("| Version | Avg input tokens | Avg output tokens | Est. cost / 1,000 Qs (₹) | Avg latency (s) | LLM calls | Good answers |")
    print("|---|---|---|---|---|---|---|")
    for label, res in (("Baseline", base), ("Mine", opt)):
        s = summarize(res, grades["baseline" if label == "Baseline" else "optimized"])
        good = f"{s['good']}/{s['n']}" + (f" ({s['ungraded']} ungraded)" if s["ungraded"] else "")
        print(f"| {label} | {s['avg_in']:.0f} | {s['avg_out']:.0f} | {s['inr_per_1000']:.2f} | "
              f"{s['avg_latency']:.2f} | {s['llm_calls']}/{s['n']} | {good} |")
    print("\nNext: open eval/grading_sheet.md, grade by hand in eval/grades.json, then `python evaluate.py --reuse`.")


if __name__ == "__main__":
    main()
