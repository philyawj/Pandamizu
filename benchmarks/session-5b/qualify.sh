#!/bin/bash
# Run from the repository root. Pass a fresh output directory.
set -euo pipefail
out="$1"
py=../lichess-bot/venv/bin/python
mkdir "$out"
for build in release-a release-b; do
    cmake -S . -B "$out/$build" -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_DEPLOYMENT_TARGET=26.6
    cmake --build "$out/$build" --parallel 2
done
bin="$out/release-a/pandamizu"
cmp "$bin" "$out/release-b/pandamizu"
ctest --test-dir "$out/release-a" --output-on-failure
"$py" tests/bench.py "$bin" "$out/bench"
cmp "$out/bench/signature.json" benchmarks/neutral-selected-signature.json
"$py" tests/differential.py "$bin"
"$py" tests/protocol.py "$bin" "$out/protocol-neutral" --skip-game
"$py" tests/protocol.py "$bin" "$out/protocol-defense" --style "Zen Defense"
"$py" tests/wrapper.py "$bin" .local/session3/wrapper "$out/wrapper-defense.log" --style "Zen Defense"
"$py" tests/clock_samples.py "$bin" "$out/clock-defense" --style "Zen Defense"
"$py" benchmarks/session-5b/safety.py "$bin" "$out/switch.log" 1 2 3
for sanitizer in address,undefined thread; do
    dir="$out/build-$sanitizer"
    cmake -S . -B "$dir" -DCMAKE_BUILD_TYPE=RelWithDebInfo -DPANDAMIZU_SANITIZER="$sanitizer"
    cmake --build "$dir" --parallel 2
    ctest --test-dir "$dir" --output-on-failure
    "$py" tests/protocol.py "$dir/pandamizu" "$out/protocol-$sanitizer" --style "Zen Defense" --skip-game
    "$py" benchmarks/session-5b/safety.py "$dir/pandamizu" "$out/switch-$sanitizer.log" 1 2 3
done
