#!/bin/bash
set -euo pipefail

# Run on the M2 after clocked tournaments, with permission to sample owned PIDs.
out=.local/session6
tool=benchmarks/session-6
py=${PANDAMIZU_ORACLE:-../lichess-bot/venv/bin/python}
rc=$out/artifacts/pandamizu-v1.0-rc1-macos-arm64
control=$out/control-build/pandamizu
wrapper=.local/session3/wrapper
qa=$out/native-qa
mkdir "$qa"
exec > "$qa/run.log" 2>&1
date -u +%FT%TZ
pmset -g batt
pmset -g therm
uptime

"$py" "$tool/openings.py" "$qa/schedule-reproduction" > "$qa/openings.log"
diff -r "$out/schedule" "$qa/schedule-reproduction"
"$py" tests/clock_samples.py "$rc" "$qa/clock-safety" --very-low

mkdir "$qa/fallback"
sed 's/^#if defined(__clang__) || defined(__GNUC__)$/#if 0/' src/position.cpp > "$qa/fallback/position.cpp"
cp src/position.hpp "$qa/fallback/"
xcrun clang++ -O2 -std=c++20 -I "$qa/fallback" benchmarks/session-4c/rays-check.cpp -o "$qa/fallback/attacks"
"$qa/fallback/attacks" > "$qa/fallback/result.txt"
xcrun clang++ -O2 -std=c++20 -Isrc benchmarks/session-4c/rays-check.cpp -o "$qa/attacks"
"$qa/attacks" > "$qa/attack-oracle.txt"
cmp "$qa/fallback/result.txt" "$qa/attack-oracle.txt"

xcrun clang++ -std=c++20 -O3 -mmacosx-version-min=26.6 -Isrc "$tool/evaluation.cpp" \
    "$out/release-a/libpandamizu_core.a" -o "$qa/evaluation"
"$py" - <<'PY' > "$qa/position-inputs.txt"
import sys
sys.path.insert(0, 'tests')
from bench import suite
for board in suite():
    print(int(board.chess960), board.fen(shredder=board.chess960, en_passant='fen'))
PY
"$qa/evaluation" < "$qa/position-inputs.txt" > "$qa/evaluation.txt"

for threads in 1 2; do
    for hash_size in 8 32 64; do
        profile_args=()
        if [[ $hash_size == 32 ]]; then profile_args+=(--idle); fi
        "$py" "$tool/native_profile.py" "$rc" "$threads" "$hash_size" ${profile_args[@]+"${profile_args[@]}"} \
            >> "$qa/profiles.jsonl"
    done
done

rollback=$qa/rollback
mkdir -p "$rollback/engines"
sed 's/Hash: 32/Hash: 16/' examples/lichess-bot.yml > "$rollback/known-good.yml"
install -m 0755 "$control" "$rollback/known-good"
install -m 0755 "$rc" "$rollback/engines/pandamizu.next"
printf 'uci\nisready\nquit\n' | "$rollback/engines/pandamizu.next" > "$rollback/candidate-handshake.log"
grep -qx 'id name Pandamizu v1.0-rc1' "$rollback/candidate-handshake.log"
mv -f "$rollback/engines/pandamizu.next" "$rollback/engines/pandamizu"
cp examples/lichess-bot.yml "$rollback/config.yml"
install -m 0755 "$rollback/known-good" "$rollback/engines/pandamizu.rollback"
mv -f "$rollback/engines/pandamizu.rollback" "$rollback/engines/pandamizu"
cp "$rollback/known-good.yml" "$rollback/config.yml"
cmp "$control" "$rollback/engines/pandamizu"
cmp "$rollback/known-good.yml" "$rollback/config.yml"
printf 'uci\nisready\nquit\n' | "$rollback/engines/pandamizu" > "$rollback/restored-handshake.log"
grep -qx 'id name Pandamizu' "$rollback/restored-handshake.log"
grep -qx readyok "$rollback/restored-handshake.log"
"$py" "$tool/wrapper_games.py" "$rollback/engines/pandamizu" "$wrapper" "$rollback/config.yml" \
    "$rollback/wrapper-games" --cycles 1

date -u +%FT%TZ
pmset -g therm
uptime
