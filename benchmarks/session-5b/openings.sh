#!/bin/bash
# Reuse the complete historical exclusion inputs and keep S5 allocations disjoint.
set -euo pipefail
out="$1"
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
historical+=( .local/session4c/families/{king-screen,king-confirm,activity-screen,activity-confirm,continuation-screen,continuation-confirm,direct,panda,slow,nodes,anchors}.tsv
  .local/session4c/anchor-replication/{arasan-replay,stockfish-replay}.tsv )
allocation=( --seed 202612053 --block screen=33 --block pandas=60 --block direct=513 )
"$oracle" tools/development_openings.py \
  ../Pandatran/.local/checkpoint-01/downloads/8moves_v3.pgn.zip \
  .local/session2/pandamizu-neutral-v0-stack-safe "$out" \
  "${allocation[@]}" \
  --exclude-tsv "${historical[@]}" .local/session5/families/{pilot,pandas,direct}.tsv \
  --exclude-epd "$panda"/{primary,longer}.epd "$s3/families/anchors.epd" \
    ../Pandatran/benchmarks/{development,evaluation,exchange-retest}.epd \
  --exclude-pgn "$historic"/external/*/games.pgn "$historic"/concurrent/*/games.pgn
