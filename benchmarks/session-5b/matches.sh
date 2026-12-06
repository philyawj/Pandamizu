#!/bin/bash
# Run one fixed-N lane, retaining the exact argv and independent PGN audit.
set -euo pipefail
candidate="$1" opponent="$2" epd="$3" lane="$4" mode="$5" clock="$6" pairs="$7" profile="$8"
prior="$PWD/../Pandatran/.local/checkpoint-10"
oracle="$PWD/../lichess-bot/venv/bin/python"
mkdir "$lane"
export GOMAXPROCS=1
control=()
case "$mode" in
    1|2) style=("option.Style=Zen Eval" "option.Zen Intensity=$mode") ;;
    3) style=("option.Style=Zen Defense") ;;
    *) exit 2 ;;
esac
if [ "$profile" = direct ]; then
    control=(option.Threads=1 option.Hash=32 option.Ponder=false "option.Move Overhead=75" option.Style=Neutral)
fi
args=( "$prior/fastchess" -engine "cmd=$candidate" name=Pandamizu
    option.Threads=1 option.Hash=32 option.MultiPV=1 option.Ponder=false "option.Move Overhead=75"
    "${style[@]}" "option.Time Policy=Fixed"
    -engine "cmd=$opponent" name=Control "${control[@]}"
    -each "tc=$clock" timemargin=0 restart=on
    -openings "file=$epd" format=epd order=sequential
    -rounds "$pairs" -repeat -concurrency 1 -strict -autosaveinterval 2
    -config "outname=$lane/run.json" -pgnout "file=$lane/games.pgn" append=false nodes=true
    -events "file=$lane/events.jsonl" -log "file=$lane/wire.log" level=trace engine=true append=false )
printf '%s\n' "${args[@]}" > "$lane/argv.txt"
caffeinate -i /usr/bin/time -p "${args[@]}" > "$lane/stdout.txt" 2> "$lane/time.txt"
"$oracle" tools/audit_matches.py "$lane/games.pgn" "$epd" --one-sided > "$lane/audit.json"
"$oracle" -c 'import json,sys; d=json.load(open(sys.argv[1])); assert d["games"] == 2*int(sys.argv[2]) and not d["faults"], d' "$lane/audit.json" "$pairs"
