#!/bin/bash
# Step-wise offload of gemma4:26b: start with all experts on the CPU, move expert layers to the GPU 4 at a time,
# stop before VRAM use passes the cap (headroom for the desktop). One llama-server at a time.
B=/home/maldun/.local/share/containers/storage/volumes/ollama/_data/models/blobs
M=/models/sha256-a8bdd07a49b895083bb1420bb895ad9ab3e3b8f7d5cc42c7582ca0fa765eede2
CAP=14800   # MiB of 16368
S=/tmp/claude-1000/s/606082594858/scratchpad
vram() { echo $(( $(cat /sys/class/drm/card1/device/mem_info_vram_used) / 1048576 )); }
start() { podman rm -f llamacpp-bench >/dev/null 2>&1
  podman run -d --name llamacpp-bench --device /dev/kfd --device /dev/dri --group-add keep-groups --security-opt label=disable \
    -v $B:/models:ro -p 127.0.0.1:8089:8080 ghcr.io/ggml-org/llama.cpp:server-rocm -m $M -c 4096 -ngl 99 --host 0.0.0.0 --port 8080 --no-webui "$@" >/dev/null
  for i in $(seq 1 120); do curl -sf -m 3 localhost:8089/health >/dev/null && return 0; sleep 5; done; return 1; }
echo "base vram $(vram) MiB"
NL=30   # gemma4.block_count from the GGUF header
echo "n_layer=$NL experts 128, 8 used per token"
N=$NL
while [ "$N" -ge 0 ]; do
  [ "$N" -ne "$NL" ] && { start --n-cpu-moe $N || { echo "start failed at $N"; break; }; }
  V=$(vram); echo "--- n-cpu-moe=$N vram_after_load=${V} MiB"
  if [ "$V" -gt "$CAP" ]; then echo "over the cap $CAP, stop"; break; fi
  python3 $S/bench_llama.py http://localhost:8089 llama 2>&1 | tail -3; echo "vram_after_run=$(vram) MiB"
  N=$((N-4))
done
podman rm -f llamacpp-bench >/dev/null 2>&1; echo "done, vram $(vram) MiB"
