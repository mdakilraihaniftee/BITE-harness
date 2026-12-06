#!/usr/bin/env bash
# Start the live-comparison services in a detached tmux session "parsec" (survives logout):
# SAM3 + depth, then OCR, then Qwen (staggered so vLLM's memory profiling does not collide).
# GPUs come from .env (QWEN_GPUS, SAM3_GPUS, OCR_GPUS, DEPTH_GPUS). Logs: outputs/parsec_vl/services/.
#   bash scripts/start_live_services.sh          start whatever is not already healthy
#   tmux attach -t parsec                         watch them (Ctrl-b n: next window, Ctrl-b d: detach)
set -uo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
mkdir -p outputs/parsec_vl/services
up() { curl -s -m 3 -o /dev/null -w '%{http_code}' "http://127.0.0.1:$1/health" | grep -q 200; }
start() {  # name port extra-args...
    local name=$1 port=$2; shift 2
    if up "$port"; then echo "$name: already running on :$port"; return; fi
    tmux has-session -t parsec 2>/dev/null || tmux new-session -d -s parsec -n shell
    tmux kill-window -t "parsec:$name" 2>/dev/null
    tmux new-window -t parsec -n "$name" "bash scripts/service.sh $name $* 2>&1 | tee outputs/parsec_vl/services/$name.log"
    echo -n "$name: starting"
}
wait_for() {  # name port
    for _ in $(seq 1 120); do up "$2" && { echo " → $1 ready on :$2"; return 0; }; echo -n "."; sleep 5; done
    echo " → $1 did not start; see outputs/parsec_vl/services/$1.log"; return 1
}
start sam3 8086; start depth 8087; wait_for sam3 8086; wait_for depth 8087
start ocr 8085; wait_for ocr 8085
# .env's QWEN_CONTEXT_LENGTH (168000) does not fit on one GPU; 131072 does.
start qwen 8222 --max-model-len "${QWEN_MAX_MODEL_LEN:-131072}"; wait_for qwen 8222
up 18103 && echo "router: running on :18103" || echo "router (:18103) is not running: bash scripts/service.sh router"
