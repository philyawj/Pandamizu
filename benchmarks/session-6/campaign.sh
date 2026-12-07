#!/bin/bash
set -euo pipefail

# Run from the repository root. Keep phase outputs in fresh directories.
phase=$1
slots=${2:-1}
inputs=.local/session6
out=${PANDAMIZU_RESULTS:-$inputs}
schedule=$inputs/schedule
tool=benchmarks/session-6
py=${PANDAMIZU_ORACLE:-../lichess-bot/venv/bin/python}
rc=$inputs/artifacts/pandamizu-v1.0-rc1-macos-arm64
frozen=$inputs/control-build/pandamizu
checkpoint=../Pandatran/.local/checkpoint-10
runner=$checkpoint/fastchess
fish=$checkpoint/engine/pandafish-v1.0
tran=$checkpoint/engine/pandatran-cp10
stockfish=../Pandatran/.local/stockfish-calibration-01/engine/stockfish-19
arasan=.local/session2/arasan-26.1/arasanx-64-neon

"$py" - "$tool" "$inputs" <<'PY'
from hashlib import sha256
import json
from pathlib import Path
import sys

tool, out = map(Path, sys.argv[1:])
freeze = json.loads((tool / 'freeze.json').read_text())
schedule = json.loads((tool / 'schedule.json').read_text())
history = json.loads(Path('benchmarks/session-4c-manifest.json').read_text())
groups = [(out / 'artifacts', freeze['artifacts']), (out / 'schedule', schedule['files']),
          (Path('..'), history['opponent_digests_relative_to_project_parent'])]
for directory, files in groups:
    for name, expected in files.items():
        path = directory / name
        assert sha256(path.read_bytes()).hexdigest() == expected, path
assert sha256((out / 'control-build/pandamizu').read_bytes()).hexdigest() == freeze['control_macos_sha256']
PY

mkdir -p "$out"

normal=(--opponent-option Threads=1 --opponent-option Hash=32 --opponent-option Ponder=false
        --opponent-option 'Move Overhead=75')

play() {
    local lane=$1 opponent=$2 label=$3 epd=$4
    shift 4
    local audit=(--qualification)
    for arg in "$@"; do
        if [[ $arg == --chess960 ]]; then audit+=(--chess960); fi
    done
    date -u +%FT%TZ
    "$py" "$tool/match.py" "$runner" "$rc" "$opponent" "$epd" "$out/$lane" --label "$label" "$@"
    "$py" tools/audit_matches.py "$out/$lane/games.pgn" "$epd" "${audit[@]}" > "$out/$lane/audit.json"
}

play_chess960() {
    "$py" tools/anchor_matches.py "$rc" "$stockfish" "$schedule/chess960.epd" "$out/chess960-anchor-stockfish" \
        --label Stockfish-19-Skill-7 --pairs 24 --skill 7 --clock 10+0.1 --chess960 \
        --event 'Pandamizu v1.0-rc1 Chess960 transfer' > "$out/chess960-anchor-stockfish.stdout"
    "$py" tools/audit_matches.py "$out/chess960-anchor-stockfish/games.pgn" "$schedule/chess960.epd" --chess960 \
        > "$out/chess960-anchor-stockfish/audit.json"
}

case $phase in
    primary)
        play primary-pandafish "$fish" Pandafish-v1.0 "$schedule/pandafish.epd" --concurrency "$slots" --wall-cap 14400
        play primary-pandatran "$tran" Pandatran-cp10 "$schedule/pandatran.epd" --concurrency "$slots" --wall-cap 14400
        ;;
    transfer)
        play direct-fixed "$frozen" 4C "$schedule/fixed-nodes.epd" --clock 300+5 --nodes 50000 \
            --concurrency "$slots" --wall-cap 1800 "${normal[@]}"
        play slower-pandatran "$tran" Pandatran-cp10 "$schedule/slower.epd" --clock 30+0.3 \
            --concurrency "$slots" --wall-cap 7200
        "$py" tools/anchor_matches.py "$rc" "$stockfish" "$schedule/stockfish.epd" "$out/stockfish" \
            --label Stockfish-19-Skill-7 --pairs 24 --skill 7 --event 'Pandamizu v1.0-rc1 external' \
            > "$out/stockfish.stdout"
        "$py" tools/audit_matches.py "$out/stockfish/games.pgn" "$schedule/stockfish.epd" > "$out/stockfish/audit.json"
        "$py" tools/anchor_matches.py "$rc" "$arasan" "$schedule/arasan.epd" "$out/arasan" \
            --label Arasan-26.1-Elo-2200 --pairs 24 --event 'Pandamizu v1.0-rc1 external' \
            --option Threads=1 --option Hash=32 --option OwnBook=false --option 'Position learning=false' \
            --option 'Use tablebases=false' --option UCI_LimitStrength=true --option UCI_Elo=2200 \
            > "$out/arasan.stdout"
        "$py" tools/audit_matches.py "$out/arasan/games.pgn" "$schedule/arasan.epd" > "$out/arasan/audit.json"
        play_chess960
        ;;
    chess960) play_chess960 ;;
    clocks)
        clocks=(60+0 60+1 180+0 180+2 600+5 1800+10)
        wall_caps=(600 1200 1500 2400 5400 14400)
        mkdir -p "$out/clock-openings"
        for index in "${!clocks[@]}"; do
            clock=${clocks[$index]}
            for extension in epd tsv; do
                sed -n "$((index + 1))p" "$schedule/real-clocks.$extension" > "$out/clock-openings/$clock.$extension"
            done
            play "real-$clock" "$frozen" 4C "$out/clock-openings/$clock.epd" --clock "$clock" \
                --concurrency "$slots" --wall-cap "${wall_caps[$index]}" "${normal[@]}"
        done
        ;;
    *) echo 'Expected primary, transfer, chess960 or clocks.' >&2; exit 2 ;;
esac
