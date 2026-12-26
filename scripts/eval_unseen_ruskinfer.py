# -*- coding: utf-8 -*-
"""Evaluate v10 through RuskInfer HTTP (fast) on the 40 unseen questions."""
import argparse
import json
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SYS = (ROOT / "data" / "system_0.2_short.md").read_text(encoding="utf-8").replace("{now_line}", "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8011/v1")
    ap.add_argument("--model", default="smoke_v10")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--out", default=str(ROOT / "results" / "unseen_v10_ruskinfer_t0.jsonl"))
    ap.add_argument("--questions", default=str(ROOT / "data" / "eval_unseen.json"))
    args = ap.parse_args()
    QS = json.loads(Path(args.questions).read_text(encoding="utf-8"))
    out_path = Path(args.out)
    done = {}
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[r["id"]] = r
    with out_path.open("a", encoding="utf-8") as f:
        for q in QS:
            if q["id"] in done:
                continue
            payload = {
                "model": args.model,
                "messages": [{"role": "system", "content": SYS}, {"role": "user", "content": q["question"]}],
                "temperature": args.temperature, "top_p": 0.9, "max_tokens": 180,
                "stream": False, "reasoning_effort": "off",
            }
            req = urllib.request.Request(args.base + "/chat/completions",
                                         data=json.dumps(payload, ensure_ascii=False).encode(),
                                         headers={"Content-Type": "application/json"}, method="POST")
            t0 = time.time()
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    d = json.loads(r.read())
                c = d["choices"][0]["message"].get("content", "").strip()
                rec = {"id": q["id"], "category": q["category"], "question": q["question"],
                       "answer": c, "seconds": round(time.time() - t0, 2),
                       "tokens": d.get("usage", {}).get("completion_tokens"),
                       "finish": d["choices"][0].get("finish_reason")}
            except Exception as e:
                rec = {"id": q["id"], "category": q["category"], "question": q["question"],
                       "answer": "", "error": repr(e), "seconds": round(time.time() - t0, 2)}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            print(q["id"], rec["seconds"], rec.get("tokens"), rec["answer"][:40].replace("\n", " "), flush=True)


if __name__ == "__main__":
    main()
