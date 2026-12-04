#!/bin/sh
set -eu
if [ "$#" -lt 7 ] || [ "$#" -gt 8 ]; then
    echo "usage: $0 runner candidate control openings tc rounds output [nodes]" >&2
    exit 2
fi
runner=$1 candidate=$2 control=$3 openings=$4 tc=$5 rounds=$6 lane=$7
nodes=${8-}
mkdir "$lane"
set --
if [ -n "$nodes" ]; then
    set -- "nodes=$nodes"
fi
set -- "$runner" -engine "cmd=$candidate" name=Pandamizu -engine "cmd=$control" name=Control \
    -each "$@" "tc=$tc" timemargin=0 restart=on option.Threads=1 option.Hash=32 \
    option.Ponder=false "option.Move Overhead=75" \
    -openings "file=$openings" format=epd order=sequential \
    -rounds "$rounds" -repeat -concurrency 1 -strict -autosaveinterval 2 \
    -config "outname=$lane/run.json" -pgnout "file=$lane/games.pgn" append=false nodes=true \
    -events "file=$lane/events.jsonl" -log "file=$lane/wire.log" level=trace engine=true append=false
printf '%s\n' "$@" > "$lane/argv.txt"
/usr/bin/time -p "$@" > "$lane/stdout.txt" 2> "$lane/time.txt"
