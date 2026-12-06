#!/bin/bash
# Serial development diagnostics after the preregistered style stop.
set -eu
out="$PWD/.local/session5"
prior="$PWD/../Pandatran/.local/checkpoint-10"
oracle="$PWD/../lichess-bot/venv/bin/python"
export GOMAXPROCS=1
run() {
    local lane="$out/$1" policy="$2" style="$3" opponent="$4" pairs="$5" book="$6"
    mkdir "$lane"
    local control=()
    if [ "$1" = direct ] || [ "$1" = clock-match ]; then
        control=(option.Threads=1 option.Hash=32 option.Ponder=false "option.Move Overhead=75")
    fi
    local args=( "$prior/fastchess" -engine "cmd=$out/a/pandamizu" name=Pandamizu
        option.Threads=1 option.Hash=32 option.Ponder=false "option.Move Overhead=75"
        "option.Style=$style" "option.Time Policy=$policy"
        -engine "cmd=$opponent" "name=$(basename "$opponent")-control" "${control[@]}"
        -each tc=5+0.05 timemargin=0 restart=on
        -openings "file=$out/families/$book.epd" format=epd order=sequential
        -rounds "$pairs" -repeat -concurrency 1 -strict -autosaveinterval 2
        -config "outname=$lane/run.json" -pgnout "file=$lane/games.pgn" append=false nodes=true
        -events "file=$lane/events.jsonl" -log "file=$lane/wire.log" level=trace engine=true append=false )
    printf '%s\n' "${args[@]}" > "$lane/argv.txt"
    /usr/bin/time -p "${args[@]}" > "$lane/stdout.txt" 2> "$lane/time.txt"
    "$oracle" tools/audit_matches.py "$lane/games.pgn" "$out/families/$book.epd" --paired-prefix > "$lane/audit.json"
    "$oracle" -c 'import json,sys; d=json.load(open(sys.argv[1])); assert d["games"] == int(sys.argv[2])*2 and not d["faults"], d' "$lane/audit.json" "$pairs"
}
base="$PWD/.local/session4c/final/release-a/pandamizu"
run direct Fixed Zen "$base" 12 pilot
run clock-match Adaptive Neutral "$base" 12 pilot
run fish Fixed Zen "$prior/engine/pandafish-v1.0" 24 pandas
run tran Fixed Zen "$prior/engine/pandatran-cp10" 24 pandas
