#!/bin/sh
set -eu
if [ "$#" -lt 5 ] || [ "$#" -gt 7 ]; then
    echo "Usage: $0 FASTCHESS PANDAMIZU HISTORICAL_ENGINE_DIR EPD OUTPUT_DIR [pairs [tc]]" >&2
    exit 2
fi
runner=$1 candidate=$2 opponents=$3 openings=$4 output=$5
pairs=${6-16} tc=${7-5+0.05}
mkdir -p "$output"
export GOMAXPROCS=1
for opponent in pandafish-v1.0 pandatran-cp10; do
    lane="$output/$opponent"
    mkdir "$lane"
    set -- "$runner" \
        -engine "cmd=$candidate" name=Pandamizu option.Threads=1 option.Hash=32 option.Ponder=false "option.Move Overhead=75" \
        -engine "cmd=$opponents/$opponent" "name=$opponent" \
        -each "tc=$tc" timemargin=0 restart=on \
        -openings "file=$openings" format=epd order=sequential \
        -rounds "$pairs" -repeat -concurrency 1 -strict -autosaveinterval 2 \
        -config "outname=$lane/run.json" \
        -pgnout "file=$lane/games.pgn" append=false nodes=true \
        -events "file=$lane/events.jsonl" \
        -log "file=$lane/wire.log" level=trace engine=true append=false
    printf '%s\n' "$@" > "$lane/argv.txt"
    /usr/bin/time -p "$@" > "$lane/stdout.txt" 2> "$lane/time.txt"
done
