#!/bin/bash
# Run from the repository root with a fresh output directory.
set -euo pipefail
out="$1"
style="${2:-Zen Replies}"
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
printf 'perft 5\nquit\n' | "$bin" | tee "$out/start-perft.txt"
printf 'position fen r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1\nperft 4\nquit\n' | "$bin" | tee "$out/kiwipete-perft.txt"
rg '4865609' "$out/start-perft.txt"
rg '4085603' "$out/kiwipete-perft.txt"
"$py" tests/protocol.py "$bin" "$out/protocol-neutral" --skip-game
"$py" tests/protocol.py "$bin" "$out/protocol-experimental" --style "$style"
"$py" tests/wrapper.py "$bin" .local/session3/wrapper "$out/wrapper.log" --style "$style"
"$py" tests/clock_samples.py "$bin" "$out/clock" --style "$style"
"$py" benchmarks/session-5c/rules.py "$bin" "$style" "$out/mode-switch.log"
for sanitizer in address,undefined thread; do
    dir="$out/build-$sanitizer"
    cmake -S . -B "$dir" -DCMAKE_BUILD_TYPE=RelWithDebInfo -DPANDAMIZU_SANITIZER="$sanitizer"
    cmake --build "$dir" --parallel 2
    ctest --test-dir "$dir" --output-on-failure
    "$py" tests/protocol.py "$dir/pandamizu" "$out/protocol-$sanitizer" --style "$style" --skip-game
    "$py" benchmarks/session-5c/rules.py "$dir/pandamizu" "$style" "$out/mode-switch-$sanitizer.log"
done
