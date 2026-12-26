#!/bin/bash
# SiaiLon-1 local fast launcher: RuskInfer (port 8012) + terminal chat.
set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PKG_DIR="$(dirname "$SCRIPT_DIR")"
MODEL="/root/models/Qwen4-35B-A3B-Q4_K_M.gguf"
ADAPTER="$PKG_DIR/adapter/siailon-1.adapter.gguf"
SYSTEM="$PKG_DIR/system/siailon-1.system.md"
RUNTIME="$PKG_DIR/runtime"
LOG="$RUNTIME/ruskin_serve.log"
PIDFILE="$RUNTIME/ruskin_serve.pid"
URL="http://127.0.0.1:8012/v1/models"
mkdir -p "$RUNTIME"

if [ ! -f /root/ruskinfer-env/bin/activate ]; then
    echo "找不到 /root/ruskinfer-env；请先按 docs/INSTALL.md 安装 RuskInfer。"
    exit 1
fi
source /root/ruskinfer-env/bin/activate
export FREETOKEN_SPARSE_PREFILL_MAX_TOKENS=64
export PYTHONIOENCODING=utf-8

STARTED=0
cleanup() {
    if [ "$STARTED" = "1" ] && [ "${SIAILON_KEEP_SERVER:-0}" != "1" ]; then
        if [ -f "$PIDFILE" ]; then
            kill "$(cat "$PIDFILE")" 2>/dev/null || true
        fi
    fi
}
trap cleanup EXIT

if ! curl -fsS --max-time 2 "$URL" >/dev/null 2>&1; then
    echo "正在启动 SiaiLon-1 推理服务（首次约 30–45 秒）..."
    nohup ruskin-serve "$MODEL" \
        --lora "siailon-1=$ADAPTER" \
        --preset fast --host 127.0.0.1 --port 8012 --max-seq-len 4096 \
        > "$LOG" 2>&1 &
    echo $! > "$PIDFILE"
    STARTED=1
    for i in $(seq 1 120); do
        if curl -fsS --max-time 1 "$URL" >/dev/null 2>&1; then
            break
        fi
        sleep 1
    done
    if ! curl -fsS --max-time 2 "$URL" >/dev/null 2>&1; then
        echo "推理服务没有就绪，最近日志："
        tail -20 "$LOG" 2>/dev/null || true
        exit 1
    fi
fi

python "$SCRIPT_DIR/siailon02_chat_fast.py" \
    --base "http://127.0.0.1:8012/v1" \
    --model siailon-1 \
    --system "$SYSTEM" "$@"
