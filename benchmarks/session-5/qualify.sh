#!/bin/bash
set -euo pipefail
out="$PWD/.local/session5"
oracle="$PWD/../lichess-bot/venv/bin/python"
bin="$out/a/pandamizu"
cmake -S . -B "$out/b" -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_DEPLOYMENT_TARGET=26.6
cmake --build "$out/b" --parallel 2
cmp "$bin" "$out/b/pandamizu"
ctest --test-dir "$out/a" --output-on-failure
"$oracle" tests/bench.py "$bin" "$out/bench"
cmp benchmarks/neutral-selected-signature.json "$out/bench/signature.json"
"$oracle" tests/differential.py "$bin"
"$oracle" tests/protocol.py "$bin" "$out/protocol"
"$oracle" tests/wrapper.py "$bin" .local/session3/wrapper "$out/wrapper.log"
"$oracle" tests/clock_samples.py "$bin" "$out/clock-samples" --style Zen --policy Adaptive
for sanitizer in address,undefined thread; do
    dir="$out/build-$sanitizer"
    cmake -S . -B "$dir" -DCMAKE_BUILD_TYPE=RelWithDebInfo -DPANDAMIZU_SANITIZER="$sanitizer"
    cmake --build "$dir" --parallel 2
    ctest --test-dir "$dir" --output-on-failure
    "$oracle" tests/protocol.py "$dir/pandamizu" "$out/protocol-$sanitizer" --skip-game
    "$oracle" benchmarks/session-5/decisions.py "$dir/pandamizu" dev "$out/decisions-$sanitizer.jsonl"
done
"$oracle" benchmarks/session-5/rss.py "$bin"
