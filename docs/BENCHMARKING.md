# Benchmark protocol and approved compute ceilings

The owner approved these upper limits and provisional decision rules. Leave unused capacity unspent when the evidence answers the question. A capped test that misses its predeclared decision threshold remains inconclusive. No tournament was run in Session 1. Use M2 as the development host. A native Pi run is a separate result by model, cooling, memory and load. No Fishnet or shared production capacity is assumed.

## Freeze before looking at outcomes

* Record parent/candidate source and binary SHA-256, compiler/version/flags, OS/SDK, ISA, CPU model and core availability, governor/power/thermal state, background tasks, engine IDs/options, runner/version/hash, clocks/margin/adjudication and number of concurrent matches. Capture nested library and network IDs if used. Keep stderr/stdout, peak RSS, CPU seconds (both players and referee), wall time, NPS, depth, nodes, score/PV, PGN and result reasons. Hash large artifacts in a small committed manifest; store bulk evidence locally with recoverable paths.
* Freeze historical M2 opponents from Pandatran checkpoint 10. Pandafish v1.0 SHA-256 `085346c77e8d4e0040a9002e4182714a9ff3cab950b6ed4e88b654ffa01624e3`; Pandatran cp10 `d43220c05a75e8ff7a9968446efc4bd41a5a4355801d0fbcc5cad09b721d219b` from be79ccd44fe89756647182ce1f85f72c1d5f5420. For a v1.0-tag claim verify release playing-source/build parity or run the actual tagged binary separately. On Pi rebuild, hash and report fresh native opponents. [Historical manifest and settings](https://github.com/philyawj/Pandatran/blob/9e7c4e976be2e3f3ba96eb03fcf416cc13f181b1/benchmarks/CONFIRMATION.md)
* Independent anchors: start with Sacrifice v0.2.0 b528f0ba (Pandafish's archived opponent) and Stockfish 19 Skill 5 (Pandatran's historical pilot setting). Pilot 12 color pairs each. If outside 25–75% score, select a more competitive version or skill on development openings and freeze exact binary/options before confirmation. Document stochastic skill behavior. Two skill settings of one engine count as one family. Goal is evidence across opposition, no inference of absolute Elo from a skill setting.
* Curate licensed standard and 960 EPDs. Begin with the documented CC0 8-move source in Pandatran; verify upstream identity and license before redistribution. Split by opening family, deduplicate canonical positions/transpositions, exclude both pandas' historical test starts and the same early move families from published confirmation PGNs. A FEN-only book may lose family ancestry: recover source lines or use a separate traceable held-out book. Cover balanced, modestly unbalanced, quiet and tactical starts. Block endgame and rule stress tests separately. Use reproducible sorted SHA-256(seed LF normalized opening) stratified by family; record suite digest, seed, and allocation before matches. Reserve disjoint development, promotion and final families; reuse one final schedule across frozen candidates only for paired comparisons.
* Equal actual clocks, one search thread each, no ponder/book/tablebases, 32 MiB hash where supported. Older pandas have differing memory interfaces. Use identical operational RSS ceiling (initial 64 MiB HCE), report actual options and peaks; never pass unsupported Hash. GOMAXPROCS=1. Engines alternate colors on the same start, randomize pair order and balance host/concurrency slots. Fresh process per game; strict runner, zero time grace primary comparison, no score or move-count adjudication. Count flags, crashes and illegal moves as losses. Quarantine infrastructure errors, preserve originals and replay complete affected pairs with the same settings.
* Standard-clock syntax in the runner is seconds+seconds. Historical STC 5+0.05, promotion starting at 10+0.1, secondary 30+0.3 or 60+0.6 to check clock dependence. Real-play lanes use 60+0, 60+1, 180+0, 180+2, 600+5 and 1800+10. Use a short, stratified safety sample at each real clock with alternating colors, ponder on/off and injected load. Record rare flags honestly; a handful of long games tests integration but cannot resolve Elo.

### External anchor identities and memory exception

The historical Sacrifice macOS/ARM64 artifact at b528f0ba373910b72052d991700a990ca1cb07fd has SHA-256 `5c2c63f19ff6f8be65aaa127a7cbe884f6cb52d7c4daee6967b1da7a7f8fa0e5`. Its executable embeds a checkout path and its manifest separately hashes Tal.pgn. Check the actual opening-book behavior in a dry run. If it cannot be disabled, mark that lane as a distinct external profile or replace the anchor before freezing a book-free comparison. [Opponent manifest](https://github.com/philyawj/Pandafish/blob/27a34937c2aaee23d6e22bf60cee9b0075c16ad6/tools/benchmark/opponents/sacrifice.json)

The Stockfish 19 calibration binary was `dc2f18c34ae962dff591b66147d220ec06e61d756b93d8a4f5e04fd8e55c251f` with embedded nn-1a298aa575a0.nnue. It reached about 365 MiB RSS even with 3 MiB hash on M2. Use a separate external lane with equal clocks/threads and a declared common 512 MiB ceiling for this pairing; audit both processes and identify any difference from the historical 3 MiB hash profile. The 64 MiB gate applies to the HCE deployment/panda lane. A move-level book intervention or a larger neural opponent footprint must be visible in reported conditions. [Pandatran calibration](https://github.com/philyawj/Pandatran/blob/9e7c4e976be2e3f3ba96eb03fcf416cc13f181b1/benchmarks/STOCKFISH.md)

## Runner and microbench

Example **future** invocation for one 64-pair matched development comparison. Set the paths to the frozen executables and pre-shuffled 64-row EPD, create an empty result directory and record the expanded argv. Supply each supported option in its own engine stanza if options differ. The historical runner is 1.8.3-alpha; the reviewed development manual and current pin are in [Research](RESEARCH.md). Verify actual output is 128 games in 64 complete pairs before analysis.

```sh
GOMAXPROCS=1 "$FASTCHESS" \
  -engine "cmd=$CANDIDATE" name=trial option.Threads=1 option.Hash=32 \
  -engine "cmd=$CONTROL" name=control option.Threads=1 option.Hash=32 \
  -each tc=10+0.1 timemargin=0 restart=on \
  -openings "file=$OPENINGS" format=epd order=sequential \
  -rounds 64 -repeat -concurrency 2 -strict -autosaveinterval 2 \
  -config "outname=$RESULT_DIR/run.json" -pgnout "file=$RESULT_DIR/games.pgn" append=false
```

Independently replay each game, verify color/opening, termination and penta counts. Record missing/incomplete outcomes; never delete a forfeit to make qualification pass. Fix infrastructure before resuming a broken match. Use a second independent implementation for perft and rule decisions.

Measure correctness and deterministic fixed work first. A 32-position mixed middlegame/endgame/960 suite runs cold at 100k nodes, 1T, clean TT/history for each, repeat twice for identical move/score/nodes/PV. Count every qnode and main node once. Also run fixed depth on exact-speed-only changes; require identical visited-node signature and root outputs. Measure 5 alternating A/B batches after warmup, medians, per-position spread, RSS and max latency, repeat on a real Pi. Same node count across different evaluators does not equal same CPU. A fixed-node **match** on development starts complements equal-time games when both engines honor nodes; verify from traces, skip incompatible opponents. Keep clocks foremost for bot claims.

## Decisions and uncertainty

1. Correctness or safety failure blocks promotion. Then screen one predeclared change on 32 new development pairs (64 games, 1 wall-hour or 2 CPU-hours max). Screen for gross harm, technical cost, activation frequency and intended mechanism. A favorable screen buys an independent confirmation. It is never pooled with that confirmation.
2. For an early substantial change, test logistic Elo H0=0 vs H1=+20; late optimization H0=0 vs H1=+10 with minimum worthwhile point estimate +10. Use paired pentanomial SPRT, alpha=beta=0.05, LLR boundaries approximately ±2.944, update at complete pairs, record overshoot/model/software. Each confirmation stops by 512 pairs, 8 wall-hours or 16 CPU-hours. A crossed upper boundary favors H1 relative to H0; it does not establish a lower bound at H1. At cap without decision record inconclusive. Use one preregistered clock as primary, independent fixed-size slower check for promoted candidates. Choose fixed-N analysis in advance for quiet experiments or noninferiority. Never switch from a capped SPRT to a fixed-N significance claim.
3. For fixed N report W/D/L, flag/illegal/crash counts, pair bins, mean points/game and logistic Elo `400 log10(p/(1−p))`. Resample whole independent opening families (whole pairs if one per family), within preregistered strata, 20,000 replicates with a published seed. Transform interval endpoints, report saturation for p=0/1. For sparse or identical pair outcomes, bootstrap can collapse: use a bounded-mean distribution-free interval instead (e.g., Hoeffding on independent [0,1] pair scores); show width. Keep separate clock, hardware, mode and opponent estimates. For paired mode-vs-opponent comparisons resample matched opening blocks jointly. No independent-plies p-values.
4. Power illustration: with SD 0.30 of the pair score on [0,1], 256 pairs give a normal 95% half-width ~0.037 or ~26 Elo near 50%. A +10 Elo alternative is ~0.0144 score. Rough two-sided fixed-N 80% power needs ~3,400 pairs at that SD. Estimate variance from development only. Thousands of games for one small effect may exhaust the project budget. Repeated candidate selection raises false-positive risk; preserve a final untouched test. Report all attempts and the decision family.
5. Approved provisional definition of a convincing panda lead: each frozen mode scores at least 55% with lower confidence bound above 50% independently against **each** frozen panda on held-out equal-time standard games. For four primary comparisons use two-sided 98.75% intervals (Bonferroni family 95%) alongside descriptive 95%. Secondary clocks, 960 and outside opponents get separate results. Zen vs neutral uses a direct, independently predeclared one-sided 95% lower bound above −20 Elo plus demonstrated style shift. A point estimate within budget is insufficient. No transitive claims from neutral wins or online rating.

## Approved resource ceilings for Sessions 2–6

| Session | Maximum games | CPU-hours | Active host wall-hours | Allocation priority |
| --- | ---: | ---: | ---: | --- |
| 2 | 256 | 12 | 10 | Perft/sanitizers, baseline, pilot throughput and anchor calibration |
| 3 | 2,400 | 36 | 26 | Ranked search changes, frozen v0 comparison, both pandas |
| 4 | 3,200 | 48 | 32 | Up to three full confirmations or more early stops; reserve a slower cross-check |
| 5 | 2,400 | 40 | 30 | Zen vs neutral 512 fresh pairs, matched style/clock probes, robustness vs both pandas |
| 6 | 2,400 | 64 | 50 | Primary four cells × 192 pairs = 1,536 games, reserve 864 for independent opponents, clock stress and hardware checks |
| **Total** | **10,656** | **200** | **148** | Separate ceilings. First binding cap wins. |

For v1.0 the owner superseded the four-cell allocation. The ceilings
stay fixed. The [Session 6 plan](#session-6--v10-release-qualification)
assigns 768 starts to two primary Neutral cells.

One worker means one game at a time, one active thinking engine when pondering is off. Start one on M2; use at most two concurrent games after measuring identical control vs control, latency/thermal drift and no flags. Dedicated Pi qualification one game; shared Pi testing needs an approved slot, never fill its cores. At two workers and mean 35 s/game, 1,024 games take ~5 wall-hours before harness overhead, ~10 active core-hours. At 90 s/game the same batch needs ~13 wall-hours and hits the cap. Estimate rather than promise: allow 2–4× variability for slower hardware, longer clocks and contention. Pilot 12 pairs, forecast using p50/p90 duration and CPU, then reduce planned sample or mark underpowered **before** unblinding. Long-clock and soak work draws from the same caps, including opponent time, replay and referee. Rough calendar at four available host-hours/day is up to 37 active testing days plus review gaps. No paid/cloud compute or model training included.

Stop autonomous strength optimization at the **first** of three consecutive pre-ranked high-priority trials without established worthwhile gain, any applicable budget exhaustion, or a correctness blocker. Preserve the best validated baseline and adverse/inconclusive rows. Do not reset the failure count by renaming or retuning the same mechanism. A fix to invalid infrastructure is recorded separately. Small speed-only wins can be maintained with exact-equivalence evidence but cannot reset the strength plateau. Report unused budget, expected value of remaining ideas and what additional sample or hardware could change the decision; only the owner extends scope. Release safety work is independently gated.

## Session 2 frozen pilot reproduction

Run from the Pandamizu root. The archived binaries are local inputs from
neighboring checkouts. Verify their digests against the hashes above and
the Session 2 baseline manifest before launching games.

```sh
session_dir="$PWD/.local/session2"
oracle="$PWD/../lichess-bot/venv/bin/python"
checkpoint="$PWD/../Pandatran/.local/checkpoint-10"
book="$PWD/../Pandatran/.local/checkpoint-01/downloads/8moves_v3.pgn.zip"
archived_pgn="$PWD/../Pandafish/tools/research/validation/v1.0-release"
candidate="$session_dir/pandamizu-neutral-v0-stack-safe"

"$oracle" tools/openings.py "$book" "$session_dir/openings" \
  --exclude-epd "$checkpoint/primary.epd" "$checkpoint/longer.epd" \
    ../Pandatran/benchmarks/development.epd ../Pandatran/benchmarks/evaluation.epd \
    ../Pandatran/benchmarks/exchange-retest.epd \
  --exclude-pgn "$archived_pgn"/external/*/games.pgn "$archived_pgn"/concurrent/*/games.pgn

sh tools/panda_matches.sh "$checkpoint/fastchess" "$candidate" "$checkpoint/engine" \
  "$session_dir/openings/pilot.epd" "$session_dir/panda-reproduction"

"$oracle" tools/anchor_matches.py "$candidate" \
  "$PWD/../Pandafish/tools/benchmark/bin/sacrifice-source/target/release/Sacrifice-Engine" \
  "$session_dir/openings/anchors.epd" "$session_dir/sacrifice-reproduction" --label Sacrifice-0.2.0

"$oracle" tools/anchor_matches.py "$candidate" \
  "$PWD/../Pandatran/.local/stockfish-calibration-01/engine/stockfish-19" \
  "$session_dir/openings/anchors.epd" "$session_dir/stockfish-reproduction" \
  --label Stockfish-19-skill5 --skill 5

"$oracle" tools/audit_matches.py "$session_dir/panda-reproduction/pandafish-v1.0/games.pgn" \
  "$session_dir/openings/pilot.epd"
```

Repeat the audit for the second panda and both anchor PGNs with their
respective input EPD. The external python-chess runner measures wall from
the play call to its return and uses an increment after the move. Fastchess
includes one increment in the opening clock. Treat external and panda clock
lanes separately. W/D/L and confidence intervals are descriptive pilot
results. Sacrifice has a Tal PGN-dependent evaluation/ordering profile.
Its normal `go` performs a search and produced searched moves in the local
pilot. The Stockfish skill selector can legitimately select a move outside
its reported PV, so the external runner verifies the actual move rather than
requiring equality with PV[0].

The schedule generator recovered ancestry through exact eight-move
positions from the pinned archive. Among 186 excluded endpoints, 104 matched
within the book. Another source of early ancestry was the archived Pandafish
games from the ordinary starting position. In all, 63 four-ply families were
excluded. The generated EPDs cover the pilot, anchors and both reserves. Companion TSVs
preserve four-ply family metadata. Promotion/final
reserves are disjoint from the pilots. The small 60-family reserves are
starting blocks for later curation and cannot fill the eventual S6
held-out schedule on their own. The upstream pinned tree contained the
archive and a list of books, but no license file/grant was present in the
tree or archive. Retain derived inputs and match PGNs locally pending
confirmation of redistribution rights. [Pinned upstream archive](https://github.com/official-stockfish/books/tree/2ec69181c0b1367c5c58bcf5304a79c7b198b655)

Sacrifice scored above the 75% candidate ceiling and is retained as a weak
calibration trace. The independent replacement uses the standalone
`arasanx-64-neon` and `arasanv8-20261005.nnue` from the official
`arasan26.1.dmg` at `0c0bebd04b5e5b99560cfd0998fd1cc48a97f8a9`. Mount
the verified archive read-only, copy the two files and `arasan.rc` into
a local directory and unmount. The manifest records its archive, executable,
network and config hashes. [Official Arasan release](https://github.com/jdart1/arasan-chess/releases/tag/v26.1)

```sh
"$oracle" tools/anchor_matches.py "$candidate" \
  "$session_dir/arasan-26.1/arasanx-64-neon" "$session_dir/openings/anchors.epd" \
  "$session_dir/arasan-reproduction" --label Arasan-26.1-elo2250 \
  --option Threads=1 --option Hash=32 --option OwnBook=false \
  --option 'Position learning=false' --option 'Use tablebases=false' \
  --option UCI_LimitStrength=true --option UCI_Elo=2250
```

Arasan and Stockfish use the 512 MiB external RSS envelope. The closed
pilot scores identify these opponents only at the recorded settings and clock.

The 2250 pilot was outside the band. For the selected profile repeat the
same command with a new output directory, label `Arasan-26.1-elo2050`
and `--option UCI_Elo=2050`. Stockfish Skill 5's original calibration
used the immediately preceding search-equivalent build. Its result stands
as calibration under the Session 2 game ceiling. See the
[frozen identities and results](../benchmarks/neutral-v0-manifest.json).

## Session 3 reproduction

Use the Session 2 opening command with the same book and exclusions, an
empty output directory and --session3. This reproduces the original pilot
and reserves first, then allocates additional disjoint four-ply families
for the new screens and confirmations. The final reserve stays sealed.
The local directory .local/session3 contains binaries, PGNs, wire logs,
runner argv, per-lane time output and audited replay summaries. A screen is
run with the following argument order. Use the correct frozen paths and a
new output directory for every lane.

```sh
sh tools/neutral_match.sh "$FASTCHESS" "$CANDIDATE" "$CONTROL" \
  "$EPD" 5+0.05 32 "$OUT"
"$ORACLE" tools/audit_matches.py "$OUT/games.pgn" "$EPD"
```

For the 60-pair fixed-N confirmation pass 10+0.1 and 60. On macOS the
runner may be wrapped in caffeinate -i for the duration of a lane. Closing
the lid can still suspend the machine. Preserve runner events and reconcile
the wall-clock gap against the host sleep log before replaying an affected
pair. Count every start, including infrastructure losses, in the ledger.

For the selected build, replay the fixed-node and slower-clock transfer
lanes with the first 12 and 4 pilot families, respectively. These development
families also appear in the historical panda pilots. Set `FAMILIES` to the
generated Session 3 schedule directory and `OUT` to an empty directory.
The TSV preserves the strata used by the paired interval calculation.

```sh
for suffix in epd tsv; do
    head -n 12 "$FAMILIES/pilot.$suffix" > "$OUT/nodes.$suffix"
    head -n 4 "$FAMILIES/pilot.$suffix" > "$OUT/slow.$suffix"
done
sh tools/neutral_match.sh "$FASTCHESS" "$CANDIDATE" "$CONTROL" \
    "$OUT/nodes.epd" 300+5 12 "$OUT/fixed" 50000
sh tools/neutral_match.sh "$FASTCHESS" "$CANDIDATE" "$CONTROL" \
    "$OUT/slow.epd" 30+0.3 4 "$OUT/slower"
"$ORACLE" tools/audit_matches.py "$OUT/fixed/games.pgn" "$OUT/nodes.epd"
"$ORACLE" tools/audit_matches.py "$OUT/slower/games.pgn" "$OUT/slow.epd"
```

Use the same candidate with the Session 2 panda and anchor commands above.
The Stockfish skill selector is stochastic. The local wire traces retain
individual decisions. Run the synthetic wrapper fixture, full protocol
suite and CPU-contention samples separately from these timed matches.

## Session 4 promotion and reserve handling

Quiet history uses a fixed 240-pair test on four unused S3 generated
blocks. Confirmed strength is gated by the paired 95% lower bound
above 50%, estimated gain at least +10 Elo and fault-free qualification.
The prior S3 screen and confirmation remain separate evidence.
Later screens use 32 fresh book pairs at 5+0.05. Predeclared
confirmations use distinct blocks of up to 255 generated pairs at
10+0.1, paired logistic SPRT 0 vs +20 Elo, alpha=beta=.05.
Require upper-bound crossing and an estimate of at least +10 Elo.
See the [experiment register](EXPERIMENTS.md#s4-h1--confirm-quiet-cutoff-history-at-higher-power)
for the exact conditions, gates and timing caps.

`tools/development_openings.py` generalizes the S3 generator. It
excludes the pinned book's four-ply families and endpoints, archived
panda starts, every prior scheduled family and duplicate positions.
It records original moves and v0 depth-five scores. The original
eight-ply development lines use the fixed v0 selection band of ±85 cp
and equal counts of e4, d4 and c4/Nf3 ancestry. This selection defines
the population tested by the generated lanes. Book screens and actual
opponent comparisons provide complementary evidence. The final S6 book
families stay reserved. Their IDs are used only to exclude overlaps.

```sh
panda=../Pandatran/.local/checkpoint-10
historic=../Pandafish/tools/research/validation/v1.0-release
generated=.local/session3/generated-families
"$ORACLE" tools/development_openings.py \
  ../Pandatran/.local/checkpoint-01/downloads/8moves_v3.pgn.zip \
  .local/session2/pandamizu-neutral-v0-stack-safe "$OUT/families" \
  --seed 2026120402 \
  --block lmr-confirm=255 --block pawn-confirm=255 --block null-confirm=255 \
  --block transfer=72 --block external=48 --block slow=36 \
  --exclude-tsv .local/session3/families/*.tsv "$generated"/confirm-?.tsv \
    "$generated"/rebase.tsv "$generated"/direct.tsv \
  --exclude-epd "$panda/primary.epd" "$panda/longer.epd" \
    ../Pandatran/benchmarks/development.epd ../Pandatran/benchmarks/evaluation.epd \
    ../Pandatran/benchmarks/exchange-retest.epd \
  --exclude-pgn "$historic"/external/*/games.pgn "$historic"/concurrent/*/games.pgn
sh tools/neutral_match.sh "$FASTCHESS" "$CANDIDATE" "$CONTROL" \
  "$OUT/families/lmr-confirm.epd" 10+0.1 255 "$LANE" --sprt
"$ORACLE" tools/audit_matches.py "$LANE/games.pgn" "$OUT/families/lmr-confirm.epd" --paired-prefix
```

The auditor accepts a shorter schedule only when every scored family is
in the exact scheduled prefix and both colors are present. Use the full
audit for fixed-N promotion. For an interruption preserve original
referee events and raw PGN. Replay incomplete pairs only when the
incident is independently verified as infrastructure. Account for all
starts before computing the remaining game budget.

Use the 72-pair transfer block in order, 36 pairs each versus the original
S3 selected engine and v0 at 10+0.1, with the best frozen candidate.
Use a separately reported 12-pair 50k-node lane to check e.g. search
changes at fixed work. For both pandas use the unused 60-pair S3
generated `direct` schedule, as the same paired schedule against both
opponents, at 10+0.1. Use the 48 external families in two 24-pair
subsets for Stockfish Skill 5 and Arasan Elo 2050 at the frozen
python-chess anchor clock. Use the first 24 of 36 slower families,
12 per direct lane at 30+0.3 versus S3 and Pandatran. These estimates
describe distinct development match lanes. In particular, the
against-panda comparisons do not substitute for S6's held-out test
or its four-cell confidence requirement.

The frozen Arasan Elo 2050 profile remains a transfer comparison to S3.
If the selected S4 engine scores outside the 25–75% calibration band
against it, run one additional descriptive 24-pair Arasan comparison at
Elo 2150 if the original score exceeds 75%, or Elo 2000 if it falls
below 25%. Keep both results. Other options, clock and runner stay fixed.
Use the separate `anchor-adjust.epd` schedule with SHA-256
`8828d1abf9ab340f9df478deba6e87c5bb8dcf777e4a302982fc86c53841308f`.
Generate with the same archive and exclusions above, add all six S4
schedule TSVs to the excluded families, and pass seed 2026120403 and
`--block anchor-adjust=24` to a new output directory. Use the original
Stockfish Skill 5 conditions for its lane. No skill value serves as an
absolute engine rating or a promotion input.

The selected freeze completed all planned transfer lanes, including
the adjusted Arasan check. The two-panda match used the same generated
60-family block against each, with reversed colors. The slower-clock
checks and fixed 50k-node check used three disjoint 12-pair slices of
`slow.epd` in order. The independent anchor conditions preserve the
historical Python referee. Report those separately from the fastchess
head-to-heads. Archive hashes, output logs, penta counts, durations,
sampled memory and runner stop reasons are in the
[Session 4 manifest](../benchmarks/session-4-manifest.json).

The active CI expectation is
`benchmarks/neutral-selected-signature.json`. The GitHub integration
returned HTTP 403 for changes to the workflow file, and the existing
HTTPS credential lacks workflow-write scope. The existing workflow
resolves its legacy signature path through a symlink to the active
expectation. The original v0 signature is archived byte-for-byte
as `benchmarks/frozen-neutral-v0-signature.json`.

## Session 4B competitive development

The owner authorized separate ceilings of 3,200 starts, 48 CPU-hours
and 32 active host-hours. Single-game serial scheduling and the
Session 4 default match profile remain in force. Four ranked trials
reserve at most 2,296 starts (four 64-game screens and four
510-game confirmations). Direct/transfer qualification reserves up to
852 starts. The other 52 starts cover verified infrastructure retries.
Plan around a 7.5-hour transfer allowance and reserve two hours for
full build and correctness verification. The three-miss stopping
rule starts at zero. See the [trial register](EXPERIMENTS.md#session-4b--competitive-handcrafted-strength).

The source control is `380a1c3380fc58bbe4ed9ca0a5ebe5ce1ddb2591`,
the archived M2 binary at `.local/session4/selected/build/pandamizu`,
and [its archived cold signature](../benchmarks/session-4-signature.json).
A fresh Release C++20 rebuild at deployment target 26.6 matched both.
The historical v0, Session 3, Panda binaries, fastchess and independent
anchor assets matched their recorded SHA-256 digests. The ordinary
32-position test suite contains development positions only.

Reproduce the generated standard lanes with
`tools/development_openings.py`, seed `2026120405`, the pinned
Session 4 archive and v0 evaluator. Use Session 4's book and historical
PGN exclusions, plus its six generated TSVs, the adjusted-anchor
TSV and both shelter TSVs. Exclude the S3 pilot, promotion, six
screens, confirms 2–6, direct and rebase TSVs, and the pilot anchor
EPD endpoint list. The full book exclusion already includes the
sealed Session 6 families. The reserve files are not inputs to the
4B generator. Use these ordered `--block` arguments.

```text
mobility-screen=33  mobility-confirm=255
rfp-screen=33       rfp-confirm=255
exchange-screen=33  exchange-confirm=255
history-screen=33   history-confirm=255
direct=120  panda=60  slow=18  nodes=24  anchors=48  stronger=48
```

Use the first 32 rows of each screen block and its matching TSV.
A promotion confirmation uses all 255 pairs unless the SPRT crosses
a boundary or a resource cap intervenes. Preserve the 10+0.1
confirmation and the independent positive screen rule. Record the
paired bootstrap as descriptive at sequential stop. When torn down
by infrastructure, retain original events and count affected starts.
The exact local schedule generation command is
`.local/session4b/openings.sh`.

Lock the final candidate before direct transfer. Play 120 fresh
standard pairs against S4 at 10+0.1. If all strength changes miss,
run a 16-pair S4-versus-S4 identity check instead. Report the primary
fixed-N direct interval independently from each incremental trial.
A direct relative regression with an upper 95% endpoint below even
requires diagnosis before selection. Test 18 fresh pairs at 30+0.3,
24 pairs at 50,000 nodes with 300+5 nonbinding clocks, and 24 pairs
at 10+0.1 from deterministic distinct Chess960 starting indices.
The same 60-pair standard development schedule goes to each frozen
panda at 10+0.1, with the development 55% score and lower 95%
endpoint above even reported for each. Session 6 retains its
separate four-cell held-out requirement.

External comparisons use the established `tools/anchor_matches.py`
referee at 5+0.05. Play 24 fresh pairs each versus Stockfish Skill 5
and Arasan Elo 2150 using separate slices of `anchors`. If the
respective point estimate is at least 25%, run 24 further pairs on a
new slice of `stronger` at Skill 7 or Elo 2250. Preserve the old
2050 comparison, binary identity, exact options and clock semantics.
The stronger rung is descriptive calibration, including if it
falls outside the 25–75% band. If an engine change qualifies and the
Arasan 2250 lane runs, repeat that exact lane with frozen S4. Resample
the two engines' score differences jointly by paired opening family.
This matched comparison checks external transfer with one unchanged
opponent. Record historical and current opening populations explicitly.
Direct score differences across different opening families are
descriptive comparisons. The Chess960 check uses Python
`Random(2026120406).sample` over indices 0–959 excluding orthodox
index 518. Store all 24 indices and file-letter EPDs, and play both
colors on each start.

If the Elo 2250 lane runs and 4B promoted a new engine, play the
frozen S4 engine versus that same rung on the identical 24 pairs.
Resample the matched opening-level difference in points per game
within strata using 20,000 replicates and seed 2026120407. This
estimates transfer on the same schedule without equating Arasan's
configured Elo to a pool rating.

The selected scope completed all 17 planned lanes for which it was
eligible. A second generation pass reproduced every EPD, TSV and
ancestry record byte-for-byte. The 4B manifest includes exact lane
argv, binary, schedule and artifact SHA-256 values, paired audits,
CPU, wall time and selected signature. The recorded S4 binary and
signature rebuilt byte-identically before play. Reproduce the
standard direct lane with the two frozen executables and an empty
output directory.

```sh
GOMAXPROCS=1 sh tools/neutral_match.sh "$FASTCHESS" "$CANDIDATE" "$S4" \
  "$FAMILIES/direct.epd" 10+0.1 120 "$OUT"
"$ORACLE" tools/audit_matches.py "$OUT/games.pgn" "$FAMILIES/direct.epd"
```

Run the same command with `slow.epd`, 30+0.3 and 18 pairs, or
`nodes.epd`, 300+5, 24 pairs and a final argument of `50000`.
Use the generated Chess960 schedule with 10+0.1, 24 pairs and
`--chess960` as the last argument to both the runner and auditor.
The panda and external lanes use the commands recorded in the
manifest. [4B manifest](../benchmarks/session-4b-manifest.json)

## Session 4C competitive development

Use the exact 4B match profile and promotion criteria. Primary control
is `bdfa20cc862614a16f22e308dc7572585a7fb8a8` and its archived M2 binary.
Archive a copy of the 4B selected signature before any new freeze and
keep the historical match manifests intact. The 3,200 starts, 48
CPU-hours and 32 active host-hours are independent 4C ceilings.
Run one timed lane at a time, with no concurrent profiling or other QA.
Allow 9.5 host-hours for transfer and qualification before launching any
more confirmations. [Trial register](EXPERIMENTS.md#session-4c--handcrafted-evaluation-and-efficiency)

Generate fresh development families with seed 2026120501 and the
4B generation inputs and historical exclusions, adding all 14 Session
4B family TSVs. Use the same pinned v0 depth-five filter. The sampled
positions from older losses stay out of the generator and promotion
inputs. The sealed Session 6 reserve stays
unopened. Excluding the full book excludes its development and reserved
families. Run a second generation into an empty directory and compare
the EPDs, ancestry and filter-score records byte-for-byte.

```text
king-screen=33           king-confirm=255
activity-screen=33       activity-confirm=255
continuation-screen=33   continuation-confirm=255
direct=120  panda=60  slow=18  nodes=24  anchors=48
```

Freeze the final candidate before playing the fresh 120-pair 10+0.1
direct comparison against 4B. When the selected binary is identical to
4B, use the historical 16-pair identity check instead and report the
sampling interval. Diagnose a direct upper 95% endpoint below even
before selection. Use a fresh 18-pair 30+0.3 lane, 24 pairs at 50,000
nodes with 300+5 nonbinding clocks, and 24 fresh Chess960 start pairs
at 10+0.1. Generate 960 with Python `Random(2026120502)` from unplayed
indices, excluding orthodox index 518 and the archived 4B schedule.
Replay and report castles and verify per-move fixed-node requests.
Repeat the 60-pair standard 10+0.1 schedule against each frozen panda
and apply the development threshold of 55% with lower 95% endpoint
above 50%. The eventual Session 6 criterion is separate.

Use the existing `anchor_matches.py` clock and runner for 24 fresh
pairs against Stockfish 19 Skill 7 and a distinct 24 against Arasan
26.1 with configured Elo 2200, our midpoint calibration. If the
selected binary differs from 4B, run frozen 4B on the same pairs for
each of those rungs. Bootstrap differences jointly by opening within
ancestry strata with 20,000 draws and seed 2026120503. Preserve
historical Skill 5 and Arasan 2050/2150/2250 as provenance, and
describe the new 2200 score as a calibration of a configured setting.
Allocate up to 804 starts for final lanes including both matched
controls. The public release and native-build status of optional
outside engines are separate from the measured ladder.

### Replicate the independent-opponent transfer

The primary matched Stockfish and Arasan lanes moved in opposite
directions and each descriptive paired interval excluded even.
Before any replication starts, reserve 288 additional transfer
games within the authorized 4C ceilings. Keep both engine
builds, both opponent configurations, the 5+0.05 clock and the
existing serial referee. Use 36 entirely fresh standard pairs
per opponent and per build. Run frozen 4B first within each
opponent pair of lanes, reversing the first comparison's order.
The purpose is to see if the opposing transfer effects recur.

Generate two disjoint 36-family blocks, `stockfish-replay` and
`arasan-replay`, with seed 2026120601 and every 4C standard block
added to the historical exclusions. Apply the matched-pair
bootstrap to the new lanes independently. Treat a signed effect
as reproduced if its interval excludes zero in the same direction.
Keep the original and replication results separate. The selected
engine, main direct interval and ranked decision criteria stay
frozen. This post-result diagnostic is external transfer, so it
does not restart ranked strength trials or change their miss count.

Reproduce the 4C opening inputs and main comparison with the
tracked generator wrapper and the existing build and referee.
The unchecked local source snapshots, large match logs and opening
ancestry stay in the local archive. The manifest pins their hashes.

```sh
out="$PWD/.local/replay-session4c"
oracle="$PWD/../lichess-bot/venv/bin/python"
runner="$PWD/../Pandatran/.local/checkpoint-10/fastchess"
control="$PWD/.local/session4b/bin/mobility"
candidate="$PWD/.local/session4c/final/release-a/pandamizu"
bash benchmarks/session-4c/openings.sh "$out/families"
bash benchmarks/session-4c/openings.sh "$out/anchor-replication" replication
sh tools/neutral_match.sh "$runner" "$candidate" "$control" \
    "$out/families/direct.epd" 10+0.1 120 "$out/direct"
"$oracle" tools/audit_matches.py "$out/direct/games.pgn" "$out/families/direct.epd"
```

The replication wrapper excludes all 4C development assignments
at `.local/session4c/families`. For a fresh reconstruction, populate
that location with the first command's reproduced families before
running the second. Exact runner arguments for the slower, 960,
fixed-node, Panda and external lanes are in the
[Session 4C manifest](../benchmarks/session-4c-manifest.json).

## Session 5 · disjoint style replay and diagnostics

Use the pinned 4C manifest binaries, AppleClang release flags and local
python-chess environment. Z1/T1 source is `e4610b9`. The referee
generator requires the historical 4C development PGNs on disk. The
committed 240 FENs and referee labels allow decision replay without
those PGNs. Each split has 20 positions per stratum. All 216 orthodox
positions come from distinct four-ply families, checked against the
4C allocation TSVs. The 24 Chess960 positions come from distinct start
arrays. Minority 960 representation varies from two to seven per stratum.
Dev has 3–32 pieces (median 19), final has 4–30 (median 20).
Aggregate material distributions are similar; there are no exact
phase-by-stratum quotas. Position reconstruction starts at the recorded
FEN, so historical repetitions before the FEN are absent. Separate
protocol tests replay draw history.

Generate in a fresh local output directory or clean checkout. The
historical opening source and binary hashes are in the 4C manifest.
The six-stratum position selection and independent labels preceded
all candidate observations. The public referee files are evidence
from this trial and cannot serve as a blind test of a later redesign.

```sh
py=../lichess-bot/venv/bin/python
out=.local/session5
mkdir -p "$out"
cmake -S . -B "$out/a" -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_DEPLOYMENT_TARGET=26.6
cmake --build "$out/a" --parallel 2
bash benchmarks/session-5/openings.sh "$out/families"
"$py" benchmarks/session-5/decisions.py "$out/a/pandamizu" dev "$out/development.jsonl"
"$py" benchmarks/session-5/decisions.py "$out/a/pandamizu" clock "$out/clock.jsonl"
"$py" benchmarks/session-5/decisions.py "$out/a/pandamizu" final "$out/final.jsonl"
"$py" benchmarks/session-5/feasibility.py > "$out/feasibility.jsonl"
"$py" benchmarks/session-5/calibrate.py > "$out/calibration.jsonl"
"$py" benchmarks/session-5/secondary.py > "$out/secondary.jsonl"
"$py" benchmarks/session-5/safeguards.py > "$out/safeguards.log"
bash benchmarks/session-5/qualify.sh > "$out/qa-replay.log" 2>&1
"$py" benchmarks/session-5/ponder.py > "$out/ponder.jsonl"
bash benchmarks/session-5/matches.sh
```

Fixed-work replay uses 100,000 nodes total with cold hash. The clock
pilot randomizes the four cells on every fourth development position
(30 families) under 3 seconds remaining and 30 moves to go. The
additional-work control and Zen independently reproduce the same
verification work. The primary validation endpoint has one eligible
family and zero discordances. A degenerate zero-width bootstrap
would grossly overstate precision. Across 120 validation FENs, zero
substitutions gives an illustrative one-sided binomial upper bound of
2.47% assuming independent, exchangeable draws. Stratified selection
limits generalization to ordinary games.

The fresh paired match schedules exclude the whole source book and
prior development families. The generated 513-family direct allocation
allows selection of the first 512 when divisible-by-three generation
is required. This allocation was left unused. The smaller game lanes
are descriptive diagnostics under the development stop. The committed
manifest ties primitive identities and compact results to their raw
UCI, PGN, timing and event artifacts.

For descriptive outcome analysis, take the first position after 16
played plies of every diagnostic game that reaches it. The independent
Stockfish referee runs cold at 200k nodes. For a candidate advantage
of ≥150 cp count wins, for a deficit of ≤−150 count wins and draws.
Resample whole opening families within the qualifying subgroup for
exploratory 95% intervals. Endpoint selection is independent of mode
choices. Report the candidate's median played plies by result. Also
count wins within 60 played plies, wins with at least four consecutive
plies one or more material points below the starting material balance,
and draws ending three points ahead. These are descriptive components.
A lost pawn can qualify as a material investment. No official EAS rating
or sound-sacrifice award follows from these counts.

After the match lanes, reproduce the evidence audit and compact
manifest from the repository root:

```sh
py=../lichess-bot/venv/bin/python
out=.local/session5
"$py" benchmarks/session-5/control.py
"$py" benchmarks/session-5/check-labels.py > "$out/label-check.jsonl"
"$py" benchmarks/session-4c/performance.py "frozen=$PWD/.local/session4c/final/release-a/pandamizu" "neutral=$PWD/$out/a/pandamizu" > "$out/performance.jsonl"
"$py" benchmarks/session-5/outcomes.py > "$out/outcomes.jsonl"
"$py" benchmarks/session-5/summarize.py > benchmarks/session-5/manifest.json
```

The five alternating M2 batches matched the frozen search work on
every position. Median depth-six time was 0.578 s frozen and 0.579 s
candidate Neutral; median 300k-node batch time was 1.650 s and 1.651 s.
No throughput advantage was established. The two independently eligible
label cases replayed with equal completed depth across the competing
moves and no bound flags at either referee budget (development 17/23,
validation 14/18).

## Session 5B · fixed-work activation and enriched opportunities

Use frozen 4C as the competitive control. The known source commit and
the archived binary are independently identified in the 4C manifest.
Regenerate an isolated checkout with `git archive 02a206b src tests CMakeLists.txt`
and build Release with C++20 and deployment target 26.6. Confirm a
byte-identical engine, the committed Neutral signature and the
historical 240-decision control replay. The comparison profile is
one thread, Hash=32, Move Overhead=75, Fixed, MultiPV=1 and Ponder=false.

The split and screen recipes operate only on archived development games.
A family contributes at most one position to a given final endpoint.
The natural samples are distinct from the enrichment search and from
each other. R1's source is 4C, R2's source is 4B. Draw includes live
post-opening play with enough remaining archived plies for the screen.
FEN replay omits reversible game history before that FEN. The rule suite
supplies full history separately. Match schedules, if a candidate
advances, have independent generated opening families. The source-book
exclusion removes the sealed reserve without reading its allocation.

Run from the repository root with a fresh output directory for a replay.
Guide the second and final replay through the preregistered development decision. Source `a70095f` reproduces the
R1 release binary. Source `f0b40ac` adds the R2 binary.

```sh
py=../lichess-bot/venv/bin/python
out=.local/session5b
tool=benchmarks/session-5b
"$py" "$tool/corpus.py" "$out/corpus"
"$py" "$tool/enrich.py" "$out/corpus" dev
"$py" "$tool/enrich.py" "$out/corpus" validation
"$py" "$tool/resilience.py" "$out/corpus-r2" "$out/corpus" dev
"$py" "$tool/resilience.py" "$out/corpus-r2" "$out/corpus" validation
"$py" "$tool/decisions.py" "$out/release/pandamizu" "$out/corpus/dev-natural.json" \
  "$out/dev-natural.jsonl" --referee
"$py" "$tool/decisions.py" "$out/resilience/pandamizu" "$out/corpus-r2/dev-natural.json" \
  "$out/r2-dev-natural.jsonl" --modes 3 --referee
bash "$tool/qualify.sh" "$out/final-qa"
"$py" "$tool/performance.py" "$out/resilience/pandamizu"
bash "$tool/openings.sh" "$out/families"
```

Use `--nodes 100000` for the registered enriched primary decision.
The independent referee verifies all different moves at both announced
budgets and retains bound and mate flags. The quality summarizer reports
unflagged matched differences, persistent adverse findings and
comparable changes in checking replies. Timing in decision replays
documents cost under the concurrently running referee jobs. Use the
dedicated serial alternating benchmark for controlled comparison.
Compile `evaluation.cpp` with
`c++ -std=c++20 -O3 -mmacosx-version-min=26.6 -Isrc` and the
Release static core library. Its input is one flag (0 for orthodox,
1 for Chess960), a space and a six-field FEN per line. Use the 32
`tests/bench.py` suite positions and alternate evaluation modes.
The reported elapsed nanoseconds per evaluation include traversal and
checksum accumulation.

R1, R2, and later independent final qualification require separate
evidence. Do not pool the natural or enriched estimates across profiles.
The owner authorized separate Session 5B ceilings of 2,400 starts,
40 CPU-hours and 30 active host-hours. Reserve 1,024 starts for
512 direct pairs at 10+0.1 before secondary work. The registered stop
permits zero tournament starts when activation and development style
gates fail. See the [preregistration](EXPERIMENTS.md#session-5b-preregistration--supported-activity)
for thresholds and screen rules.

## Session 5C · independent alternatives and root-policy replays

The one-thread M2 profile is Hash=32 MiB, MultiPV=1, Move Overhead=75 ms,
Fixed and Ponder=false. Root preferences act at the same requested
node budgets of 100k, 300k and 1M. Compare against the archived binary
and the frozen source rebuild. The ordinary runner still searches
within its existing node or clock envelope. Report completed work and
elapsed time separately. Stockfish 19 assesses objective quality
through independent cold, single-PV forced searches at 200k and 800k,
with bound flags excluded. Arasan 26.1 checks a 24-position standard
development subsample at fixed depths eight and ten. The Arasan
preflight showed that its node requests did not produce the expected
work on restricted per-root searches. For example, both 200k and 600k
returned the same depth-two 17-node result on one line. Preserve that
pilot separately and report the actual matched-depth repeat.

Verify opening ancestry against the archived four-ply TSVs and exclude
any cross-split or natural/enriched family overlap. One archived
positional draw per natural family is unfiltered by style traits and
includes its true move history. Additional enrichment draws
condition on the trait and only extend enrolled enriched families.
Arasan's second-opinion check records corroboration in its own score
units. Multiple plausible Stockfish replies use equal descriptive
weights with a separate worst-reply statistic and matched reply
budgets. They are a stress sample of possibilities. A close score
under a fixed referee budget remains provisional.

```sh
py=../lichess-bot/venv/bin/python
tool=benchmarks/session-5c
out=.local/session5c
mkdir -p "$out/frozen-source"
git archive 02a206b src tests CMakeLists.txt | tar -xf - -C "$out/frozen-source"
cmake -S "$out/frozen-source" -B "$out/frozen-build" \
    -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_DEPLOYMENT_TARGET=26.6
cmake --build "$out/frozen-build" --parallel 2
cmp "$out/frozen-build/pandamizu" .local/session4c/final/release-a/pandamizu
"$py" benchmarks/session-5/control.py
for split in dev validation; do
    "$py" "$tool/corpus.py" "$split" "$out/certified"
    "$py" "$tool/enrich.py" "$out/certified/$split-enriched.jsonl" "$out/certified/$split-expanded.jsonl"
    cat "$out/certified/$split-enriched.jsonl" "$out/certified/$split-expanded.jsonl" > "$out/$split-certified.jsonl"
done
"$py" "$tool/audit.py" "$out/certified"
"$py" "$tool/corroborate.py" "$out/certified/dev-enriched.jsonl"
"$py" "$tool/coverage.py" "$out/certified/dev-enriched.jsonl"
bash "$tool/qualify.sh" "$out/qa" 'Zen Lines'
"$py" "$tool/isolation.py" "$out/qa/release-a/pandamizu"
"$py" "$tool/performance.py" "$out/qa/release-a/pandamizu"
```

Run `replay.py replay ENGINE CORPUS OUT --style "Zen Replies"` or
`--style "Zen Lines"`. Pass `--enriched` for the joined enriched
inputs. Bias 0 is always included, and Zen Lines' exact node and depth
parity is asserted across all three biases. Run `replay.py tactical
ENGINE --style STYLE` for the 15 independently labelled Session 5B
mandatory decisions, and `replay.py quality DECISIONS OUT` for
objective checks of differing choices. Output files must be fresh.
The frozen build, candidate build options, corpus counts and experiment
commands are recorded in the [manifest](../benchmarks/session-5c/manifest.json).

The 4C direct match gives pair SD 0.291 and mean 32.5 seconds/game.
At SD 0.30 the preregistered 512-pair normal approximation gives 70%
power for −20 Elo noninferiority at true equality and 29% at a true
−10 Elo. Fresh openings and 10+0.1 remain the primary settings.
Reserve 1,024 starts, roughly 9.3 serial hours at the historical
mean, with a 13-hour active allocation. The two 60-pair Panda
regressions reserve 240 starts and approximately 2 hours at their
historical means. The position study and its diagnostics use neither
the 512-pair match allocation nor the separate Session 6 reserve.

The original archive under `.local/session5c/corpus` retains incomplete
MultiPV groups as provisional evidence. Run `certify.py INPUT OUTPUT`
on each natural, enriched and archived expanded file to repair only
rows that contain mixed-depth or duplicate-move groups. Then run
`enrich.py` against the corrected first pass, with the corrected
expanded file passed as `--reuse`. The fresh procedure above
incorporates those checks in the first pass. Accounting logs used
macOS `time -p` or `time -lp`. In the sandbox the latter can exit
with a kernel clockrate permission error after the wrapped program
has finished and emitted the user/system time. Match and analysis
completion are established independently from engine output and
artifact counts.

## Session 6 · v1.0 release qualification

Freeze `49546cfe8dd2a27d693b3b059c94afd940f39202` before opening the
reserve. M2 runs the checksummed Release artifact defined in
[`freeze.json`](../benchmarks/session-6/freeze.json). The approved
competitive profile is Neutral and Fixed, 1T, Hash=32, MultiPV=1,
75 ms overhead, Ponder=false. The archived Pandafish v1.0 and Pandatran
cp10 binaries expose no tunable UCI options. Each has a fixed 65,536-slot
transposition table. `GOMAXPROCS=1` applies to both engines in the referee
environment. Stockfish's embedded network
is `nn-1a298aa575a0.nnue`, with an empty Syzygy path. Arasan 26.1 runs
with its pinned `arasanv8-20261005.nnue`, OwnBook=false, tablebases off,
position learning off and Elo configured to 2200. Both external engines
use one thread and Hash=32, and their lanes have a 512 MiB envelope.

The opening audit recovered all 60 sealed starts and ancestry from the
pinned book. It excluded previous start positions and four-ply families
using 61 historical ancestry files, seven separate EPD files and 19
predecessor PGNs. The original 60 divide evenly between the two primary
lanes. Each lane adds 162 new families selected by the frozen S2 Neutral
v0 evaluator at cold depth five, ≤85 cp absolute. Each of the two primary
lanes has 64 e4, 64 d4 and 64 other families. The canonical four-ply
position and the tested endpoint are distinct across the final standard
lanes. Every selected line was replayed from the initial board. Do not
reuse these final families to develop subsequent changes. The runner
starts from the scheduled EPDs. Ancestry is retained separately.
[Frozen schedule hashes](../benchmarks/session-6/schedule.json)

The primary cells use independent 192-pair schedules at 10+0.1. Report
two-sided 97.5% intervals to control the 95% two-cell family confidence,
plus 98.75% and ordinary 95%. All use 20,000 within-stratum bootstrap
resamples of the same pairs and seed `20261202`, with the bounded-mean
fallback when degenerate. Each primary cell needs ≥55% score, a lower
97.5% endpoint above 50% and zero unexplained faults. The 4C identity
pilot on the same four development pairs at 1 and 2 game slots took
262.28 s and 133.72 s, with clean replay, minimum pre-increment margins
of 72 and 75 ms and no steep NPS drop. Two slots are used within one
timed primary lane. The arrays of legal lines and scores are compared
separately from equal-time results.

The M2 closed its lid during the first primary lane. The power record
reported 917 seconds asleep, and the two active games exceeded their
clocks by about 907 and 911 seconds simultaneously. The original
records are preserved. Retain the 73 complete pairs and replay the
remaining 119, including both colors of the one partly finished pair.
Charge all 149 original starts and the recovery starts to the ceiling.
The recovery uses the same frozen executable, referee, opponent,
opening order, clock and options. PGNs are combined only for independent
pair replay and inference. [Recovery implementation](../benchmarks/session-6/recover_pairs.py)

Reproduce the allocation after the candidate freeze, then follow the
lane commands and raw digest record under `.local/session6`. Runner
paths below use the historical sibling checkouts. The held-out and
transfer data stay local with their provenance and checksums.

```sh
py=../lichess-bot/venv/bin/python
out=.local/session6
"$py" benchmarks/session-6/openings.py "$out/schedule-reproduction"
cmp "$out/schedule/schedule.json" "$out/schedule-reproduction/schedule.json"
export PANDAMIZU_RESULTS="$out/reproduction"
caffeinate -i bash benchmarks/session-6/campaign.sh primary 2
caffeinate -i bash benchmarks/session-6/campaign.sh transfer 2
caffeinate -i bash benchmarks/session-6/campaign.sh clocks 2
export PANDAMIZU_NATIVE_QA="$out/native-qa-reproduction"
caffeinate -i bash benchmarks/session-6/native_qa.sh
caffeinate -i "$py" benchmarks/session-6/soak.py \
  "$out/artifacts/pandamizu-v1.0-rc1-macos-arm64" "$out/soak-reproduction"
for threads in 1 2; do
    for hash_mib in 8 32 64; do
        "$py" benchmarks/session-6/native_profile.py \
          "$out/artifacts/pandamizu-v1.0-rc1-macos-arm64" "$threads" "$hash_mib" --peak-rss
    done
done
```

Use fresh output directories. On an independently verified host or
referee interruption, retain logs, replay complete pairs and make a new
schedule for the missing pairs from the original frozen order. Keep the
same resource and candidate settings. Use `--qualification` on the final
PGN audit and retain the per-game reasons in `events.jsonl`. The native
soak and contention runs have separate evidence and budget lines.

The first Chess960 referee stopped on the first pair when Stockfish
Skill 7 returned the legal `b2b3` from the scheduled start and its
displayed PV began `d2d4`. Both games were interrupted before a result.
Charge both starts. Use the same 24 frozen families, opponent, options
and 10+0.1 with the established Python anchor runner, which strictly
verifies every actual move, flag and terminal result. Its initial
clock is the base and increments are credited on completed moves.
For a standalone replay use `campaign.sh chess960` with fresh outputs.
