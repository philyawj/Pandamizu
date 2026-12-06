#!/bin/bash
set -euo pipefail
old=.local/session4
s3=.local/session3
s4b=.local/session4b
panda=../Pandatran/.local/checkpoint-10
historic=../Pandafish/tools/research/validation/v1.0-release
oracle=../lichess-bot/venv/bin/python
historical=( "$s3"/families/{pilot,promotion-reserve,screen-{1..6},confirm-2,confirm-3}.tsv
  "$s3"/generated-families/{confirm-{4..6},rebase,direct}.tsv
  "$old"/families/{lmr-confirm,pawn-confirm,null-confirm,transfer,external,slow}.tsv
  "$old"/anchor-adjust/anchor-adjust.tsv "$old"/shelter-families/shelter-{screen,confirm}.tsv
  "$s4b"/families/{mobility-screen,mobility-confirm,rfp-screen,rfp-confirm,exchange-screen,exchange-confirm,history-screen,history-confirm,direct,panda,slow,nodes,anchors,stronger}.tsv )
if [ "${2-}" = replication ]; then
  current=.local/session4c/families
  historical+=( "$current"/{king-screen,king-confirm,activity-screen,activity-confirm,continuation-screen,continuation-confirm,direct,panda,slow,nodes,anchors}.tsv )
  allocation=( --seed 2026120601 --block stockfish-replay=36 --block arasan-replay=36 )
else
  allocation=( --seed 2026120501
    --block king-screen=33 --block king-confirm=255
    --block activity-screen=33 --block activity-confirm=255
    --block continuation-screen=33 --block continuation-confirm=255
    --block direct=120 --block panda=60 --block slow=18 --block nodes=24 --block anchors=48 )
fi
"$oracle" tools/development_openings.py \
  ../Pandatran/.local/checkpoint-01/downloads/8moves_v3.pgn.zip \
  .local/session2/pandamizu-neutral-v0-stack-safe "$1" \
  "${allocation[@]}" \
  --exclude-tsv "${historical[@]}" \
  --exclude-epd "$panda"/{primary,longer}.epd "$s3/families/anchors.epd" \
    ../Pandatran/benchmarks/{development,evaluation,exchange-retest}.epd \
  --exclude-pgn "$historic"/external/*/games.pgn "$historic"/concurrent/*/games.pgn
