#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SiaiLon-0.2 — fast chat client for RuskInfer HTTP server (smoke_v10).

Server is started by start_siailon02_fast.sh (ruskin-serve, preset=fast).
Default temperature 0 (greedy, matches the validated v10 behavior); /temp to change.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path("/root/siailon02")
DEFAULT_SYSTEM = Path("/mnt/d/XY/SiaiLon-1/system/siailon-1.system.md")


def clean_answer(text: str) -> str:
    text = (text or "").strip()
    text = re.sub(r"^[\s.…]+", "", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    return text.strip()


def api_chat(base: str, model: str, messages, *, temperature: float, max_tokens: int, timeout: int = 300):
    payload = {
        "model": model,
        "messages": messages,
        "temperature": float(temperature),
        "top_p": 0.9,
        "max_tokens": int(max_tokens),
        "stream": False,
        "reasoning_effort": "off",
    }
    req = urllib.request.Request(
        base.rstrip("/") + "/chat/completions",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8012/v1")
    ap.add_argument("--model", default="siailon-1")
    ap.add_argument("--system", default=str(DEFAULT_SYSTEM))
    ap.add_argument("--max-tokens", type=int, default=400)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--history-chars", type=int, default=1800)
    args = ap.parse_args()

    short = Path(args.system).read_text(encoding="utf-8")
    history = []
    now_line = None
    temperature = args.temperature
    interactive = sys.stdin.isatty()

    # warm up the real system prefix once; RuskInfer caches it for the session
    print("正在预热 SiaiLon-1 ...", flush=True)
    try:
        t0 = time.time()
        api_chat(args.base, args.model,
                 [{"role": "system", "content": short.replace("{now_line}", "")},
                  {"role": "user", "content": "……"}],
                 temperature=0.0, max_tokens=1, timeout=300)
        print(f"预热完成（{time.time()-t0:.1f}s）。", flush=True)
    except Exception as e:
        print(f"[提示] 预热失败：{e}", flush=True)

    print(f"\nSiaiLon-1 聊天入口 · {args.model} · RuskInfer · temp={temperature}", flush=True)
    print("（/help 查看命令）", flush=True)

    while True:
        try:
            if interactive:
                line = input("\n你：")
            else:
                line = sys.stdin.readline()
                if line == "":
                    break
                print(f"\n[你] {line.rstrip()}", flush=True)
            line = line.strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not line:
            continue
        if line in ("/exit", "/quit", "exit", "退出"):
            break
        if line in ("/new", "/reset"):
            history = []
            print("（已开始新对话）", flush=True)
            continue
        if line == "/help":
            print("/new 新对话；/now 2026-12-26 14:30 设日期；/now 清除；/temp 0.4 改采样温度；/exit 退出", flush=True)
            continue
        if line == "/now" or line.startswith("/now "):
            now_line = line[4:].strip() or None
            print(f"（日期行：{now_line or '已清除'}）", flush=True)
            continue
        if line == "/temp":
            print(f"（当前温度：{temperature}）", flush=True)
            continue
        if line.startswith("/temp "):
            try:
                temperature = float(line.split(None, 1)[1])
                print(f"（温度：{temperature}）", flush=True)
            except ValueError:
                print("（用法：/temp 0.4）", flush=True)
            continue

        system = short.replace("{now_line}", f"现在：{now_line}" if now_line else "")
        while history and sum(len(m["content"]) for m in history) + len(line) > args.history_chars:
            history = history[2:]
        messages = [{"role": "system", "content": system}] + history + [{"role": "user", "content": line}]
        print("SiaiLon：", end="", flush=True)
        t0 = time.time()
        try:
            data = api_chat(args.base, args.model, messages, temperature=temperature, max_tokens=args.max_tokens)
            raw = data["choices"][0]["message"].get("content") or ""
            answer = clean_answer(raw)
            usage = data.get("usage") or {}
            print(answer, flush=True)
            print(f"  [{time.time()-t0:.1f}s · {usage.get('completion_tokens', '?')} tok]", flush=True)
            history.append({"role": "user", "content": line})
            history.append({"role": "assistant", "content": answer})
        except urllib.error.URLError as e:
            print(f"\n[连接失败] {e}（服务还在吗？）", flush=True)
        except Exception as e:
            print(f"\n[出错] {e}", flush=True)

    print("\n再见。", flush=True)


if __name__ == "__main__":
    main()
