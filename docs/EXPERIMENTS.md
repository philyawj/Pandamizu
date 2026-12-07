# Experiment register

Session 1 has zero Pandamizu engine trials. The historical panda measurements and upstream test results are recorded in [Research](RESEARCH.md). The approved ceilings and provisional promotion criteria live in [Benchmarking](BENCHMARKING.md).

## Record one entry before each trial

| Field | Required record |
| --- | --- |
| Identity | ID/date/session, parent commit and binary SHA-256, candidate commit/diff and binary SHA-256, owner of decision |
| Mechanism | Specific observed failure/hotspot, hypothesis, intended population, activation counter, expected tradeoff, alternative explanation |
| Predeclared design | Primary endpoint, direction, minimum worthwhile effect, test type/model, error rates, fixed N or sequential bounds, caps, exclusions, slower/independent checks |
| Inputs | Opponent pins, toolchain/flags, host/CPU/thermals, options/hash/threads, exact clocks, seed, split/family and suite digest, runner argv and build/replay commands |
| Preflight | Legality, make/undo, sanitizer, protocol and tactical results, fixed-node signatures; expected invariants and observed deviations |
| Results | W/D/L, five pair bins, uncertainty or LLR, adverse rows, forfeits/illegal/crashes, fixed-node/time differences, RSS, CPU-hours, wall-hours, games, unused budget |
| Artifacts | PGNs, runner state, stderr/transcripts and manifest paths/hashes; record interruptions, invalid runs, replacements and reasons |
| Disposition | Accepted / rejected / inconclusive / invalid infrastructure / deferred. Justification, retained baseline ID and revert or disable action. Update consecutive unsuccessful trials and spend. |
| Next decision | What evidence would change the outcome, estimated remaining cost and status at next approval gate |

Keep failed entries when revising an experiment. Use a new ID for a changed threshold, reused candidate on fresh starts or a new primary endpoint. Stop for the recorded plateau or resource limit.

## S2-FREEZE — Neutral v0, 2 December 2026

Predeclared qualification on Apple Silicon M2, one active game and one search
thread. Use 16 paired openings per historical panda and 12 paired openings per
independent pilot. Primary clock is 5+0.05 with zero grace, a fresh engine per
game, no score adjudication and no pondering. Use 32 MiB where available. The
Stockfish lane uses the 512 MiB common ceiling and Skill 5 at initial
calibration. Sacrifice uses the historical Tal evaluation profile. Keep
opponents frozen within a lane. Calibrate on pilot openings only. None of
these runs is a strength-promotion test.

The gates are legal paired games and complete rule, build and protocol evidence.
Record relative scores with paired uncertainty and faults individually. A
weak score is acceptable. The opening schedule is SHA-256 ordered and
four-ply-family-separated, with e4/d4/other strata. The 60 promotion and 60
final reserve families remain unused. Preserve exact inputs and outputs locally.

**Clock failure and retry.** An early process using the preflight binary was
interrupted after 10 completed games when the raw UCI checks exposed that
bare `go` could release a solved result without `stop`. The corrected binary
preserves that work until stopped. Its first strict-clock run stopped in game
1 with a Pandamizu time loss by 18 ms and the default 20 ms engine overhead.
Keep both logs. Retry from the same complete schedule with candidate
`Move Overhead=75`, zero referee grace and full protocol/event logging.
Stockfish and Sacrifice pilots use the same 75 ms candidate profile. Record
the benchmark override separately from the UCI default.

**PV compatibility retry.** The 75 ms strict retry halted when fastchess
treated a claimable threefold as immediate termination and rejected a legal
continuation. The final engine ends the displayed PV at the claim position.
Internal claim and continuation scores stayed the same. A restricted root
fixture confirms the zero score, the first move and the omitted ponder reply
when the first move reaches the claim boundary. The cold suite signature
matched across the display change. [Referee validation at d7b47e8](https://github.com/Disservin/fastchess/blob/d7b47e8/app/src/matchmaking/match/match.cpp)

**Compiler probe.** The default GCC 14.1/macOS SDK build failed in the
compiler package's fixed system headers. An explicit include search path
with the current SDK passed core tests and reproduced the Apple Clang
signature. The baseline remains the byte-reproducible Apple Clang build.

**External calibration policy.** If the Stockfish Skill 5 score falls outside
25–75%, use Skill 3 if Pandamizu scores below 25%, or Skill 7 if above 75%,
in one additional 12-pair pilot. If Sacrifice falls outside range, use Arasan
v26.1 as the independent replacement, with OwnBook off, 1 search thread,
32 MiB hash, UCI_LimitStrength true and UCI_Elo 2250 as the trial starting
point. Arasan belongs in the external memory lane with Stockfish. Treat
those additional samples as calibration. Keep the original scores separate.

**Worker stack fix and refreeze.** Apple Clang Release stack usage showed
5,408 bytes for the recursive visit frame and another 160 bytes for its
branch caller. The measured std::thread stack was 536,576 bytes. At the
128-ply limit the static frame estimate exceeded that capacity. This was
a static risk and did not produce a match crash. The final build allocates
move pickers once per search outside the stack. The measured visit frame
fell to 3,344 bytes. An upper estimate for 127 stacked visits and branch
callers plus main search storage is about 471 KiB on this compiler.
The revised binary matched the full 32-position cold signature and passed
dual Release rebuilds, ASan/UBSan and TSan. Timed panda pilots were started
again with the final binary. This was a correctness fix with a fixed-work
equivalence check, not a search strength trial.

The earlier otherwise qualified `fdee6a8` build is archived locally.
It scored 16/5/11 vs Pandafish and 7/4/21 vs Pandatran with zero audited
faults. Its external calibration went 17/5/2 against Sacrifice and 5/10/9
against Stockfish Skill 5, both over 24 games. The former's 81.25% candidate
score triggered the predeclared Arasan replacement. Stockfish Skill 5
was within range at 41.67%. Earlier PGNs and traces remain under
`.local/session2/panda-final` and `.local/session2/anchors`.

If the Arasan 2250 trial falls outside 25–75%, use one additional 12-pair
pilot at Elo 2050 when Pandamizu scores below 25%, or Elo 2450 when it
scores above 75%. In that case retain the completed Stockfish Skill 5
calibration on the search-equivalent earlier binary to stay within the
256-game Session 2 ceiling. If Arasan 2250 is in range, repeat Stockfish
Skill 5 with the final stack-safe binary. Treat the repeat as calibration,
since it reuses the same opening pairs.

During position development the incremental-state property check caught
a repetition scan that skipped the most recent possible four-ply match.
The correction entered the foundation before match qualification. The
regression fixtures verify both the occurrence count and the intended-move
claim across make/unmake.

**Closed disposition.** Neutral v0 at `60db7c7` is the accepted Session 2
reference. Its matched panda pilots returned 20/8/4 and 9/6/17 with no
faults, and the adjusted Arasan trial returned 13/1/10. Arasan Elo 2250
was outside the band at 6.25%. Keep Arasan Elo 2050 and the earlier
Stockfish Skill 5 profile as the two independent anchors. No search
strength candidate or later-stage technique was accepted. Both panda
strength thresholds and longer-clock transfer remain open for
confirmation. The 241 charged games include every interrupted start.
The runners measured 0.843 CPU-hours and 0.936 wall-hours. Exact audits,
engine and PGN identities, perft counts, and timing summaries are in the
[Neutral v0 manifest](../benchmarks/neutral-v0-manifest.json).

## S3-H1 · quiet cutoff history

Against Neutral v0, give quiet moves that previously caused a beta cutoff
priority within the quiet stage. Use a bounded piece/destination table per
search. Expect better ordering in repeated middlegame positions. First
require parity with shallow reference search, two equal cold signatures,
and legal protocol output. Screen 32 fresh screen-1 pairs at 5+0.05 on
the M2 with the S2 panda runner settings and both overheads at 75 ms.
Advance on a positive score without faults. Confirm on the 60 S2 promotion
pairs at 10+0.1 using the preregistered fixed-N stratified paired 95%
interval, lower endpoint above even. Keep final families untouched.

## S3-X1 · exchange ordering

The original least-valuable-attacker evaluator refreshes sliding attacks
after every capture and excludes attackers pinned to their king. It handles
EP and promotion material explicitly. As in the Alexandria study, a losing
capture can move behind quiet moves but remains available to search.
The candidate also deprioritizes these captures in quiescence. Compare with
its quiet-history parent on 32 independent screen-2 pairs at 5+0.05. Require
positive score and zero faults to advance, then confirm on fresh families.
The 32-position cold suite and shallow reference search are correctness
preflights. This tests ordering only. No SEE-dependent pruning is authorized
by an ordering win.

## S3-A1 · aspiration preflight

Center a 36 cp window on the last completed score from depth four. Double
the margin on a failed bound, including mate-band failures, and search the
whole iteration again. Only a completed exact iteration can replace the
last PV. Use the previous search as control. First compare depth-6 node
totals on the 32 cold positions and require score parity for this
nonselective change. Reject on a node increase, any score discrepancy or
loss of legal PV. Separately screen survivors on screen-3 under H1's
equal-time conditions. Commission a timed confirmation only after a
fault-free positive screen. Skip a timed lane for a failed preflight.

H1 ran through 16 complete pairs. Game 33 overlapped M2 clamshell sleep at
21:52:40 and another 252 s sleep at 22:09:25. Fastchess recorded the v0
control taking 249280 ms on a move with 3189 ms left, aborted the game and
exited. The original PGN, events and wire trace remain in .local/session3/h1.
Count the start and the control timeout in the incident ledger. The replay
starts at opening 17 in a new directory with both colors. No finished pair
was discarded. Both binaries and settings are identical across lanes.

A1 preflight versus X1 used 4,770,761 versus 4,961,827 nodes over 32 cold
depth-six searches. All scores agreed. For X1 and later positive screens,
allocate 60 fresh families per confirmation before play. Same clock and
fixed-N criterion as H1. A failed or inconclusive component is removed
from a promoted chain. Prototypes built atop one require fresh independent
testing if rebased. Three consecutive unsuccessful trials end optimization.

## S3-L1 · guarded late quiet reductions

Reduce by one ply from the fifth legal move at non-PV scout nodes of depth
at least three. Exclude checks, evasions, captures, promotions, castling,
mate bands and positions with potential intended-move claims. A reduced
alpha improvement requires full-depth verification. Development preflight
used 2,860,396 nodes at depth six against A1's 4,770,761, with one changed
score on 32 positions. Screen on screen-4 with the same conditions as H1
if the preceding trials permit continuation. A1 and L1 builds and
depth comparisons remain reproducible at their respective commits.

## S3-N1 · null-move prototype

Prototype a reduced null probe in scout nodes with depth ≥4, static score
at beta or better, at least two friendly non-pawn pieces plus a pawn, no
check, no immediate claim and a halfmove clock below 80. Suppress further
null probes until return. Verify deep fail-highs on the actual board. The
test saves/restores the entire state, severs repetition across the synthetic
pass and expires EP. Pawn-only and minor-piece zugzwangs are ineligible.
Reserve screen-5 against the corresponding LMR parent after earlier gates.

## S3-P1 · passed pawns in the endgame

Trial a tapered bonus for a frontmost pawn that has no opposing pawn ahead
on its file or either adjacent file. The existing PSQT rewards advancement
for all pawns. This term measures only the additional value of a clear
corridor and reaches full weight only at zero phase. Cache the signed
score on pawn changes and check it against FEN rebuilds, including EP and
promotions. Screen on screen-6 versus its search-identical HCE parent if
the plateau rule permits. Keep the original evaluator for frozen controls.

The fixed-node secondary uses the first 12 pilot families with both colors,
50,000 nodes and a generous 300+5 clock to keep time nonbinding. The slower
secondary uses four reversed-color pilot pairs at 30+0.3. These repeated
development starts measure transfer and are reported separately. The two
panda comparisons repeat the 16 paired Session 2 development starts at
5+0.05 to enable direct comparison of conditions. None of these secondary
lanes establishes held-out superiority. Run these on the strongest eligible
candidate after the primary trials close.

The completed H1 development screen scored 31/10/23 (W/D/L), 56.25%,
95% paired interval 46.09–65.63%, bins 4/1/15/7/5. The 64 replayed
games contained 6,990 legal plies and zero faults. The extra sleep-aborted
start is accounted separately above. Its positive screen enabled the
predeclared promotion run. X1's control is c1fdec2 with MultiPV=1 and
Threads=1, SHA-256 22a2f3cc2e190c36868d7666f3fff40c8d80d77019ef52dd5031b23fa09652aa.
Its complete cold signature matched f3cbccf. Using the immediate source
parent isolates SEE from the optional analysis machinery.

### Mechanism checks on the prototype stack

Apple Clang source-coverage counters on the 32 cold depth-six positions
recorded 192 completed iterations, 16 aspiration retries, about 64,600
captures deferred behind quiets and 71,200 quiet cutoff history updates.
About 31,600 reduced scouts ran; 589 raised alpha and required full-depth
verification. There were about 1,490 null probes. At depth six none needed
the deep verification branch. Two separate 4M-node probes (startpos and
Kiwipete, depth capped at ten) reached completed depths nine and eight,
triggering 55 deep verifications. These instrumented runs diagnose activation;
equal-time matches use the clean, frozen Release binaries. The local
profiles and annotated counts are in .local/session3/profile.

**H1 confirmation inconclusive.** The 60 fresh pairs at 10+0.1 finished
56/25/39, 57.08%, +49.6 Elo (paired 95% −2.9 to +104.4), bins
4/11/22/10/13, 13,964 legal plies, zero faults. The interval includes
even. Retain v0 as validated strength control. The runner completed all
120 games before its shell reported an error because the script file
changed during execution. Independently replaying the PGN recovered the
missing audit. Later secondary jobs use immutable local script copies.

**2T allocation correction.** The first 32 MiB split used replacement
allocations when switching from 1T to 2T. On the M2 the v0-search protocol
build peaked at 35,667,968 bytes for 1T and 69,861,376 for 2T. Dividing
one backing array into disjoint cluster ranges reduced the respective
peaks to 35,684,352 and 36,241,408 bytes. On a one-second start-position
request the workers used 0.93 and 1.83 CPU seconds, respectively, reaching
depths 8 and 7. This shows actual parallel work and the cost of independent
full-window roots on this input. Single-thread cold signatures were
identical before and after the change.

For the selected candidate also repeat the 12-pair S2 external checks against
Stockfish 19 Skill 5 and Arasan v26.1 Elo 2050, on the S2 anchor schedule.
Both binary identities and Arasan assets were verified before promotion.
These use the external runner's separate clocks and 512 MiB RSS envelope.

X1 screened 25/18/21, 53.125%, bins 0/11/11/5/5, on screen-2. The
positive fault-free screen opened the 60-pair fixed-N confirm-2 lane.

### Conditional promotion schedule locked before X1 confirmation

If all first three trials miss their criteria, stop and qualify the
protocol-only build with v0 search. Otherwise compose only positively
confirmed X1/A1 changes onto v0 plus the qualified protocol work. Compare
that rebased build directly against frozen v0 on 60 fresh pairs. Require
the same lower paired 95% limit above even at 10+0.1. On a miss retain the
last directly qualified build. Count each unsuccessful trial, including a
failed rebase, toward the existing consecutive-failure limit. If the limit
permits, screen L1, N1 and P1 individually on screen-4 through screen-6
against the current validated parent. Confirm positive screens on distinct
60-family blocks. For a final stack that changed after the direct comparison,
repeat a direct fixed-N comparison against frozen v0 on a new block. Retain
the strongest directly qualified build if that final check misses.

After the book allocations, only 110 unused four-ply families remained,
109 outside e4/d4. Conditional additional blocks therefore use original
eight-ply development lines. Seed 6120304 generates legal pawn and minor
piece development, captures and castles. Exclude four-ply families and
endpoints in the entire original book and the archived Pandafish PGNs,
deduplicate all new families and endpoints, and keep only positions that
v0 scores within 85 cp at cold depth five. Each block has 20 e4, 20 d4 and
20 c4/Nf3 starts and is shuffled before play. This selection conditions
the population on v0's shallow evaluation. Results are specific to that
population. Local generator fresh.py, input lines, filter scores, EPDs and
ancestry TSVs are stored in .local/session3. The final S6 reserve stays
untouched. The five blocks were generated before reading X1 confirmation.

**X1 confirmation inconclusive.** The independent 120 games finished
48/32/40 for exchange ordering, 53.33%, +23.2 Elo (paired 95% −26.1 to
+76.5), bins 7/9/22/13/9. All 15,167 plies replayed legally. The second
consecutive trial missed the promotion gate.

**A1 screen and interrupted confirmation.** The 64-game screen against
X1 finished 26/18/20, 54.69%, +32.7 Elo (paired 95% −10.9 to +77.2),
bins 0/4/20/6/2, 7,332 legal plies. During confirmation, game 32 overlapped
the host's 235-second clamshell sleep at 09:16:23 PST on December 3.
Fastchess charged the aspiration candidate 234674 ms on a legal move with
6066 ms remaining. The wire log, timeout and original 31-game PGN are
preserved. Retain the first 15 complete pairs. Re-run both sides of family
16 and the remaining families on unchanged binaries/settings; count the
original unpaired draw and the aborted timeout as starts.

### Session 3 promotion decision

The recovered A1 confirmation finished 43/30/47 (W/D/L), 48.33%,
−11.6 Elo (paired 95% −46.6 to +20.3), bins 4/6/42/6/2. The audit
replayed all 15,551 legal plies across the 60 scheduled pairs with zero
engine faults. Three successive confirmations missed the decision threshold.
The optimization loop closed at that point. The first three trials together
used 555 starts for 552 scored games, including the quarantined results.

| Isolated change | Screen W/D/L (64) | Confirmation W/D/L (120) | Score, paired 95% | Relative Elo, paired 95% |
| --- | ---: | ---: | --- | --- |
| Quiet cutoff history vs frozen v0 | 31/10/23 | 56/25/39 | 57.08% [49.58%, 64.58%] | +49.6 [−2.9, +104.4] |
| SEE ordering vs history with protocol changes | 25/18/21 | 48/32/40 | 53.33% [46.25%, 60.83%] | +23.2 [−26.1, +76.5] |
| Aspiration windows vs SEE | 26/18/20 | 43/30/47 | 48.33% [43.33%, 52.92%] | −11.6 [−46.6, +20.3] |

Each row used its own independent confirmation. The relative estimates
refer to different controls. The selected engine source is `618291c`;
it retains v0 search and evaluation with the Session 3 protocol improvements.
LMR, null move and passed pawns remain preflight-only prototypes. Their
mechanism measurements are available above for review. They received zero
promotion games. Continuation history, killers, futility and further
positional terms did not reach a trial before the stopping rule.

The selected build completed 24 fixed-node and eight slower-clock games
against v0, 32 games against each panda, and 24 games against each frozen
external anchor. It scored 67.19% against Pandafish and 31.25% against
Pandatran on the development starts. All six secondary replays were clean.
The [Session 3 handoff table](https://github.com/philyawj/Pandamizu/blob/1b65d59/docs/HANDOFF.md#selected-engine-comparisons) gives each
interval, and the [manifest](../benchmarks/session-3-manifest.json)
preserves raw counts, digests and the resource ledger.

## S4-H1 · confirm quiet cutoff history at higher power

Preregistered before the first game on 3 December 2026. Session 4 starts
its consecutive-miss count at zero. Reapply only the search diff from
`f3cbccf` to merged main `1b65d59`. The identical quiet-history policy
had two positive point estimates on independent S3 samples, including
+49.6 Elo on the 60 confirmation pairs. This trial isolates the policy
on the qualified protocol engine and uses four times as many fresh pairs.
The S3 screen is prior development evidence. No S3 result enters the S4
interval. Keep its 10+0.1 primary clock and use a fixed 240 pairs. Promotion
requires the lower two-sided stratified paired 95% bound above even, a
point estimate of at least +10 Elo, and clean correctness and match replay.

The runner is the pinned checkpoint-10 fastchess, single serial game, 1T,
32 MiB, Ponder false, 75 ms overhead, zero grace, fresh engines and no
adjudication. Selected S3 is the primary control. The v0 control remains
frozen for direct transfer checks. Use the formerly conditional S3
`rebase` and `confirm-4` through `confirm-6` blocks. Their four-ply
families and endpoints are disjoint from each other, all used S3 blocks
and the sealed S6 reserve. Concatenate the four TSVs in that order,
shuffle with Python Random(2026120401), and extract the third TSV field
as EPD. The shuffled TSV SHA-256 is
`d91b301953ce8fe61c4c5f91d9d24afa64514606bd94ee61db5ee4c2e45a900e`.
EPD SHA-256 is
`07c6f611b1f4e85f3bea551141c23663f239d492a8d1930e4dc36fd5d6c1af94`.
Each stratum has 80 pairs. This tests balanced generated development
starts selected by v0 depth-five evaluation. Reserve `direct` and the
three unused book screens for separate checks. The S6 reserve is
`699917d851aec6266ed277adef4a7d9cdd992a2f9318610b29e14cb01eca4a48`.

Use the S3 bootstrap (20,000 within-stratum pair resamples, seed 20261202).
A pair SD of 0.30 implies about 26 Elo half-width and 96% approximate
power at +50 Elo, 61% at +30, 32% at +20. At the observed S3 H1 SD of
about 0.30, a 10 Elo effect remains below practical resolution.
At the measured 31.5 seconds/game, expect about 4.2 serial hours.
Ceiling 8 wall-hours / 16 CPU-hours for this lane. Count every start
and preserve the complete-pair prefix if there is a verified host sleep.
Repeat only an affected incomplete pair with unchanged settings. Freeze
candidate before play. AppleClang 21.0.0, Release C++20, SDK 27.0, target
26.6. Candidate binary SHA-256
`92d5891359384628e9c43fb365f83664564b4be2159936bf3896b9ecf4016cb0`.
Selected control SHA-256
`26515a99c2d7100ae7309e12661dbed121b3fece112c50bb43885047a0655396`.
Release core tests passed before play. Verify deterministic cold work and
the protocol matrix before any promotion.

### S4-H1 confirmation disposition

**Accepted.** At 10+0.1, the isolated history build won 221, drew 99
and lost 160 against the frozen S3 engine. Score 56.35%, paired 95%
interval 52.71–59.90%. Logistic estimate +44.4 Elo, paired interval
+18.8 to +69.7. Complete pair counts from 0 to 2 points are
19/33/101/42/45. All 480 scheduled games completed, with 56,448 legal
plies and zero engine faults. The primary result meets both
preregistered strength thresholds. It resets the consecutive-miss
count to zero. Both sides' median reported depth was eight, which
does not resolve the move-level effect of ordering.

The native match ran from 17:46 to 22:01 PST with no interrupted
starts. The runner measured 15,263.89 s wall and 15,251.91 s CPU
(4.2400 and 4.2366 hours). The PGN SHA-256 is
`14a5c0684a102bc89449e8aeefc31b53c769a423425330ba51056e68bf035438`.
The full audit and referee argv, configuration and events are under
`.local/session4/history-confirm`. The server recovered during the
match. The same referee process completed all 480 scheduled starts.
L1 began at 22:01 PST against the exact history match binary.

## S4-QW · exact-work quiescence legality

CPU samples pointed to move generation and attack checks. The S3
quiescence path probes for any legal move before evaluating and then
generates tactical moves if stand pat fails. Generate tactical moves
directly on that continuation path. A nonempty list proves liveness,
and the empty, non-check list falls back to a quiet legality probe.
In check, an empty evasion list is mate. Stand-pat exits and the ply cap
still probe for a legal move. Automatic draws can bypass generation
out of check. In check, mate retains precedence.

Five alternating warm runs over the mixed 32-position suite on M2
measured median depth-six wall time of 0.800 s versus 0.894 s for S3
(10.5% less). At 300k nodes, 1.296 versus 1.398 s (7.3% less).
Each depth-six batch visited 5,960,534 nodes. Completed iterations at
300k contained 5,967,981 nodes. All five batches agreed on per-position
depth, nodes, score and PV; the cold 100k signature matched v0.
Retain the exact-work speed change subject to final correctness and
transfer checks. These measurements carry no Elo estimate and do not
affect the strength stopping counter.

Exploratory alternatives on quiet history also preserved the cold
signature when checked. Skipping projection for origins off king rays
saved 0.5% at depth six and 1.1% at 300k. Computing sole blockers between
king and enemy sliders saved 3.0% and 3.5%, at the cost of a new 32 KiB
table and a second legality path. Undo without duplicate incremental
accounting saved 2.2% and 1.6%. Incremental castling-right XOR saved
1.4% at 300k and was 17.7% slower in a noisier depth-six batch. Set these
aside given the larger measured quiescence improvement. Local patches,
timing batches and CPU sample stacks are in .local/session4.

## S4-L1 · guarded late quiet reductions

Use the S3 LMR implementation from `366f3fb`, isolated from SEE and
aspiration. Choose the current promotion-validated search parent after H1.
Upgrade to the history parent only if H1 qualifies. Search every legal
move, but reduce later quiet scouts by one ply at eligible non-check,
non-PV nodes. Preserve the original protections for checks, evasions,
castles, captures, promotions, draw claims and mate bands and verify
a reduced improvement at full depth. The rank threshold assumes early
moves are better ordered, which is why both history contexts received
preflight.

At cold depth six, 3,177,340 versus 5,085,822 nodes on history (37.5%
less, 3 small score changes, max 8 cp). On S3 without history, 3,993,776
versus 5,960,534 (33.0% less, 6 score changes, max 16 cp). Each candidate
passed core and the 1,000 randomized UCI sequences. These counts measure
tree reduction on the sampled depth. The 32 open-book screen-4 families
receive both colors at 5+0.05. Require a score above even, fault-free
replay and clean critical tactical probes. For the 10+0.1 confirmation,
use the fresh 255 generated families in lmr-confirm.epd
(`0628ef39abe20156ca3b62fda9434f73730cb55986dc66c3310fe46d8074739a`).
Use paired logistic SPRT 0 vs +20 Elo, alpha and beta .05, at most
255 pairs / 8 wall-hours / 16 CPU-hours. Promotion also requires a point
estimate of at least +10 Elo and no correctness faults. A capped SPRT
without an upper boundary crossing remains inconclusive even if its
descriptive interval excludes even. A negative or even complete screen
ends this trial before confirmation.

### S4-L1 screen disposition

The guarded LMR build on accepted history scored 36/15/13 over 32
disjoint reversed-color book pairs at 5+0.05. Score 67.97% with paired
95% interval 57.81–78.13%. The audit replayed 7,201 legal plies with
zero engine faults. Candidate/control median reported depths were
eight/seven. Its binary SHA-256 is
`ff77c148c0be292e13ec607fe2d8db23404870e67c400ea2f8a8f912a8b8eeca`.
Advance to the preregistered SPRT on `lmr-confirm.epd`; it began at
22:18 PST. The screen has no promotion role in the SPRT. Keep the
two outcomes separate.

### S4-L1 confirmation disposition

**Accepted.** The paired logistic SPRT crossed its upper boundary at
LLR 2.97 against the predeclared boundaries ±2.94 after 67 fresh
pairs at 10+0.1. W/D/L 71/33/30, score 65.30%, estimated +109.8 Elo
against quiet history. Pair bins 2/5/25/20/15. The stratified pair
bootstrap gives a descriptive interval of +65.6 to +157.8 Elo at this
stopping point. The sequential boundary is the decision criterion.
All 15,834 plies replayed legally with zero engine faults. The match
took 4,248.90 s wall and 4,256.76 s CPU. The H1/L1 gains refer to
different controls and samples. Measure the combined effect directly
against the frozen reference engines.

The subsequent automation stopped before opening any P1 lane because
the local screen-6 pin was mistyped. Confirmed the original file
against the committed S3 manifest, corrected the local pin and
relaunched without changing any inputs, clocks, binaries or results.
The consecutive-miss count is zero.

## S4-P1 · tapered pawn structure

Use the S3 passers prototype as the basis for a cached pawn score. Reward
a clear corridor more as the pawn advances. Charge a fixed smaller penalty
to isolated pawns and each rear pawn on a doubled file. The rearmost pawn
gets neither the front pawn's passer bonus nor a second contribution for
the same corridor. Score both colors symmetrically. Recompute only after
pawn moves or pawn captures and restore from Undo. This single evaluation
family tests positional information absent from material/PSQT, with one
update pass for isolation, doubling and passing. Activate on standard
and 960 only if qualified. Preserve the same search as the selected
parent. Require make/unmake and evaluation symmetry checks, tactical
preflight and two repeated cold signatures.

Use the 32 unused screen-5 book pairs under L1's conditions, then
pawn-confirm.epd
(`48856c1e8e3ea3398c49f5678b0bde081894b8b0de5654133cddfa3c599557cf`),
with L1's independent 255-pair confirmation and decision rules.
A positive bundled result establishes the pawn evaluator as a whole.
Use ablation only for diagnosing a material reversal or cost.

The pawn rebase at depth six visited 5,873,323 versus 5,960,534 nodes
and changed 19 scores. The deterministic 100k signature was
`83b1621c8254bfc0508acf0b3b2e1cf22328b213f4ade95ecf4586423ad993d3`.
The mirrored score, isolated, doubled, blocked passer and native
make/unmake tests passed. The 1,000 protocol sequences passed.
These are implementation checks. Promotion requires the planned clocked
comparison.

### S4-P1 screen disposition

The pawn-structure candidate on confirmed history plus LMR scored
36/9/19 over 32 pairs, 63.28% with a paired 95% interval of
52.34–74.22%. Zero engine faults across 7,315 legal replayed plies.
The candidate SHA-256 is
`a2a8f9a9a5c8d13a3c4a331e1b299415b49d90f1ffac20df58f8fa4593b136ff`.
Its two cold runs matched signature
`058dfc7f96f907edb622d8a19eaec2287f3dc5fd1a67467349514a2eadf4407d`.
The preflight passed core and the 1,000-sequence UCI test.
The independent confirmation began at 23:49 PST. Its sequential
decision determines whether the pawn evaluator enters the freeze.

### S4-P1 confirmation disposition

**Accepted.** The paired logistic SPRT stopped at its upper boundary
after 121 pairs at 10+0.1. Final reported LLR 2.94 (rounded).
W/D/L 126/39/77, score 60.12%, estimated +71.3 Elo over validated
quiet history and LMR. The descriptive interval at the stopping
point was +33.1 to +111.3 Elo. Pair bins 12/9/47/24/29. All
29,546 plies replayed legally with zero engine faults. Time was
7,782.16 s wall and 7,803.27 s CPU. PGN SHA-256
`25a48829bb562acdf8b96309effbbda8fb449f8566ce894a7e6247971e12c3cf`.
The consecutive-miss count remains zero. N1 began at 01:59 PST on
the same accepted pawn candidate.

## S4-N1 · guarded null probes

Rebase the S3 null prototype from `26deaa0` onto the validated search
only if the stopping count permits and cold-depth work improves next
to that parent. Null serves a distinct high-beta opportunity from LMR.
Review repetition barriers and any draw-rule or TT interaction.
Require exact state restoration, preserved zugzwang and mate probes,
and useful observed probe activity. Use the unused screen-6 block and,
if it advances, null-confirm.epd
(`9f8b7a798d21fa214a7e2ef1bbcae92233122eb14ea34fc3c7be62d36480a036`)
with the L1 rules. Aspiration stays out of the queue. Its smaller
fixed-depth tree and positive initial screen did not transfer to the
independent timed confirmation.

The independent S3 null rebase used 5,362,159 versus 5,960,534 nodes
at depth six (10.0% less), with all 32 scores equal. It restored the
legal EP, FEN and repetition state on unmake and passed core and the
1,000-sequence protocol test. Clear the verification search's temporary
PV when returning to the original ply. A subordinate scout bound cannot
supply the resumed normal search's line. The entry gate uses a fresh
repeat of this comparison on the parent selected after P1.

### S4-N1 screen disposition

On the accepted history/LMR/pawn parent, guarded null reduced sampled
depth-six work from 2,933,808 to 2,842,153 nodes (3.1%), with scores equal
on all 32 positions. The smaller gain than on S3 illustrates
interaction with the selected search. The screen scored 29/16/19
over 32 book pairs, 57.81% with paired 95% interval 49.22–66.41%.
All 7,678 plies replayed legally and all games were fault-free.
Candidate SHA-256
`4ac018bf2febf3cec9a8aba41c65b42898811edcdfdcf0f6ad64da0f805cec20`.
Advance to the independent confirmation, begun at 02:17 PST.

### S4-N1 confirmation disposition

**Accepted.** The paired logistic SPRT stopped at LLR 3.03
after 171 pairs at 10+0.1. W/D/L 158/79/105, score 57.75%,
estimated +54.3 Elo over the validated pawn candidate. The
descriptive interval at the stopping point was +21.4 to +88.2
Elo. Pair bins 19/21/54/42/35. The audit replayed all 43,187 plies
with zero engine faults. Total 11,158.06 s wall and 11,192.99 s CPU.
PGN SHA-256
`6b535958366870785363e5f7e0e9cc8ebf16ded2f3dbbe10fad9669533a3d1ad`.
The consecutive-miss count remains zero. This independently
qualifies the null-move prototype with selected LMR, history and
pawn evaluation. The S4 king-shelter screen began at 05:23 PST
against this same match binary.

## S4-K1 · tapered king shelter

Fifth ranked candidate, preregistered before the P1 confirmation
result. Several S3 losses involved pawn advances in front of the
moving king, and the frozen Pandatran study found a positive king
safety screen. Test a neutral positional score for the pawn cover on
three files around each king, plus enemy pawns that are closer than
the friendly shield. Scale by the opponent's attacking material,
taper with the normal middlegame phase and cache until a king or pawn
moves or material is captured. This measures king-relative protection
separately from the global isolation, doubling and passer terms.
The existing PSQT retains its location term. Use the last validated
parent after N1. Require repeated cold signatures, make/unmake and
mirrored score checks, and clean UCI preflight.

Run only if fewer than three consecutive trials have missed and there
is sufficient budget left for transfer and a useful independent
confirmation. Screen on the first 32 of 33 disjoint S4 generated starts,
SHA-256 `7d6415e0e69429ab64e9846858ecf1716629198d0cc53c3a7353f36396d44d66`.
Use L1's screen and promotion rules with a 192-pair confirmation cap
and independent EPD SHA-256
`219fa1b44c08000548aa864f37e058613b16dc3f11e46685e7bc3dae9432aea3`.
The S4 opening generator used seed 2026120404, block arguments
shelter-screen=33 and shelter-confirm=192, and the same archive and
exclusions as the adjustment schedule plus anchor-adjust.tsv.

### S4-K1 screen disposition

Tapered king shelter on the four-change validated parent scored
30/13/21, 57.03% across 64 games. The paired 95% interval was
47.66–66.41%. Zero faults and 7,811 legal replayed plies. Both
players' median reported depth was eight. Repeated cold runs
matched signature
`368813d43821c303f1b0607b730c40090d3da6566b52e39fe0116b0b358e58b8`.
The benchmark binary SHA-256 is
`d58a5d1a9ea3076b442a5bd71ebef4c8fec22725c25a4663fd89bb3b9b2e60b1`.
The positive screen opened the independent 10+0.1 SPRT at 05:41 PST.

### S4-K1 confirmation disposition

**Inconclusive at cap.** The confirmation completed all 192 pairs at
10+0.1 with final LLR 1.68 inside the predeclared ±2.94 boundaries.
W/D/L 166/85/133, score 54.30%, estimated +29.9 Elo. The bootstrap
at stop was +0.9 to +60.3 Elo and remains descriptive under the
sequential design. Pair bins 23/26/71/39/33. All 49,129 plies
replayed legally with zero engine faults. Match time was
12,622.56 s wall and 12,662.36 s CPU. PGN SHA-256
`a7cfe21fb12aea7d409b9908c5004a02e517d56b1a18496708542b1feb7a6d08`.
Keep the king-shelter prototype in .local/session4/shelter-trial.
The strongest promoted parent remains history, LMR, pawn structure
and null move. The consecutive-miss count closes at one. The
five ranked trials are complete, with four promotions. This
does not establish a practical strength ceiling.

The final selection adds S4-QW to that promoted parent. The cold
32-position parent and final runs matched at 2,041,748 completed
nodes, including scores and PVs, and the final engine passed the
native protocol/sanitizer checks. The M2 binary SHA-256 is
`0fef6d25f14208adaa8919aca6d06589943d62a2088f37ceac62cd5871e1fc23`.
A clean build from the repository reproduced it byte-for-byte.
The exact search source is `380a1c3380fc58bbe4ed9ca0a5ebe5ce1ddb2591`.
The stronger engine and the two historical references each retain
their own build identities and content signatures.

## Session 4B · competitive handcrafted strength

The primary parent is frozen Session 4 at `380a1c3` (binary SHA-256
`0fef6d25f14208adaa8919aca6d06589943d62a2088f37ceac62cd5871e1fc23`).
Start the consecutive miss count at zero. No more than 3,200 starts,
48 CPU-hours or 32 active host-hours. Run one game at a time on M2
with 1T, 32 MiB, Neutral, 75 ms overhead, pondering off and zero
referee grace. Fresh process per game, reversed colors, no score or
move-count adjudication. Use pinned fastchess d7b47e8. Screen 32
fresh pairs at 5+0.05. Advance only with a score above even and zero
faults after independent replay. Confirm at 10+0.1 on a separate
block of up to 255 pairs, 8 wall-hours or 16 CPU-hours, whichever
comes first. Use logistic paired SPRT 0 vs +20 Elo at α=β=.05 and
require the upper boundary plus an estimate of at least +10 Elo.
Keep the immediate validated parent on any miss. Do not reinterpret
a capped test using its descriptive paired interval. Three consecutive
misses end ranked trials. Reserve final transfer capacity before
starting any confirmation.

At opening pair SD 0.30, a 255-pair fixed-N analogue has roughly
33% two-sided power at +20 Elo and 97% at +50 Elo. The sequential
threshold is different. At equal play and a game duration around
32 s, even all 510 games cost roughly 4.5 wall-hours. Treat a
confirmation as a test for substantial gain. An inconclusive outcome
at this scale leaves smaller gains unresolved.

### S4B-M1 · tapered piece mobility

The selected evaluation has square and pawn-structure terms, so it can
assign the same marginal value to a bishop on the same square with
different pawn walls. Count knight, bishop, rook and queen reach off
friendly squares and enemy pawn attacks. Use the existing occupied rays
and smaller queen weights for overlapping reach. Apply symmetric
midgame/endgame weights (N 5/3, B 5/4, R 3/4, Q 1/2 cp per square).
This tests the developed piece's options on the current board. The
mask is a positional heuristic and can include pinned destinations.
Evaluation recomputes mobility from the bitboards, with zero added
per-ply state. Expect useful signal on trapped minors and inactive
rooks and a measurable cost at quiescence stand-pat. Require native
core, repeated cold signature and protocol before play. Measure timed
depth and NPS to account for that cost.

Opening seed 2026120405. Screen on the first 32 rows of mobility-screen
(source 33-row EPD SHA-256 `017f23cb6b6ffa3ce416219bc29048b91a4131df43ea6132e294b3a7b8f36321`).
Confirmation EPD SHA-256 `a94f4f24ee944e76fb90d2cf94f270917e0b292777d41ec207c150514f940630`.
See [mobility and pawn-controlled squares](https://www.chessprogramming.org/Mobility).


### S4B-M1 screen disposition

Mobility advanced at 31/15/18 W/D/L, 60.16%, paired 95%
52.34–67.97% (+71.6 Elo, +16.3 to +130.7). Penta 2/3/12/10/5.
Replay checked all 8,173 plies with zero faults. The fixed-node
signature repeated at `01fd460943a607a8777a5ff2fb1425a8ecdf3869121320df1842b252851ce125`.
Core and 1,000 UCI sequences passed. The candidate's SHA-256
is `63207bccbc69e572733007390aea848c6ba3b18e253a6dcb8cf8ce746f01ee01`.
The 32-pair EPD SHA-256 is
`debb7f27b808a77fc6df934b3e2cf90e00b5942482e26f2bfe44d0848a63d276`.
The 17.94-minute screen establishes eligibility only. Independent
10+0.1 SPRT started 15:33 PST against the same frozen Session 4 binary.
In the screen, median reported NPS was 5.32M versus 6.80M for S4
(21.9% lower), and both sides' median reported depth was 8.
Effective work and the added information are both reflected in
the timed score. There is no speed claim for this evaluator.

### S4B-M1 confirmation disposition

**Accepted.** At 10+0.1, the upper paired logistic SPRT boundary
crossed after 66 pairs at LLR 2.98. M1 finished 79/30/23 W/D/L,
71.21%, with estimated relative Elo +157.3. The paired interval at
stop was 64.77–77.65%, or +105.8 to +216.4 Elo, descriptive under
the sequential design. Pair bins 3/3/17/21/22. All 16,544 plies
replayed legally with zero engine faults. The lane used 4,282.74 s
wall and 4,296.22 s CPU. The consecutive-miss count is zero.
R1's parent is the frozen M1 match binary.

### S4B-R1 · guarded reverse futility

Shallow fail-high scouts at depths 1–3 cannot use Session 4's
depth-4-plus null probe. In those scouts only, return beta when
evaluation exceeds it by 120/210/300 cp respectively. Require the
existing null material guard, no check, no null subtree, less than
80 halfmoves, no draw claim and a non-mate window. Run after terminal
checks. The mechanism removes proof work on clearly favorable shallow
nodes and risks false fail-highs when static advantage conceals a
tactical threat. Gate on a reduction in 32 cold depth-six node totals
against the then-validated parent, legal deterministic signatures
and core/reference and protocol qualification. Use the common screen
rules on the first 32 rfp-screen rows (source EPD SHA-256
`c567d78be708cdb081b1ddf63b20954699796db5cff7d64921c9877cd6f90045`).
The independent confirmation EPD SHA-256 is
`312d011d4e9c0f86e0f0e0ca613801b2ba11f9012c51ebc11d6604c435a107ac`.
[Futility method](https://www.chessprogramming.org/Reverse_Futility_Pruning)

### S4B-R1 screen disposition

**Did not advance.** At 5+0.05 on 32 fresh pairs, the reverse
futility candidate scored 25/12/27 W/D/L, 48.44%. Paired 95%
range 40.63–56.25%, estimated −10.9 Elo [−65.9, +43.7]. Penta
3/5/17/5/2. All 7,242 plies replayed with zero faults. Wall time
1,023.11 s and CPU 1,025.34 s. Median depth rose from 8 to 9.
Cold depth-six work fell from 3,176,761 to 1,782,071 nodes (43.9%),
with four score changes and a maximum absolute change of 82 cp.
Core, the deterministic signature and 1,000 UCI sequences passed.
The small screen leaves the strength effect uncertain. The candidate
missed the advancement rule and received no confirmation games.
Its SHA-256 is `376da2e20f6c7e9ad550f53fcb8ab9ba68b2115adf7e77872198928afbe59075`.
Preserve the R1 source and match under `.local/session4b`. The
consecutive-miss count is one. H1 runs against confirmed M1.

### S4B-H1 · signed quiet cutoff history

Session 4's table only rewards a cutoff. A move which worked early
can stay ahead of useful moves even after repeated misses. When a
quiet move cuts off, give the existing depth-squared reward to it
and apply equal signed feedback to earlier searched quiets in that
node. Use gravity toward ±4096. This excludes unsearched moves and
leaves captures, LMR thresholds and TT unchanged. Record candidates
in the existing per-ply heap picker. The mechanism should reduce
unproductive early quiets without growing the history table.

Use the first 32 rows of history-screen (33-row EPD SHA-256
`5a23046580a9388d3a591ae462c73ff9175b2ffbbf2a842dfb80a75020385fc4`).
The independent confirmation EPD SHA-256 is
`73e68002e0f70f6c3ec5a1ee2d8cb171e4d657292c0a6a3e1fa2d5f3722215f5`.

### S4B-H1 screen disposition

Signed quiet history scored 27/15/22 W/D/L over 64 games, 53.91%,
with a paired 95% interval of 42.97–64.06%. Estimated +27.2 Elo
[−49.2, +100.4], penta 4/6/9/7/6. Both sides reported median depth
8 and replay found zero faults in 7,411 plies. The cold signature
repeated at `0cda65fa4edf4d0c0610d188732277d6c50e1a407e5466b880465c2d432f7a08`.
Core and 1,000 UCI sequences passed. Binary SHA-256
`a189a347a84094fcd5f91e60ff16fd3e9e50f9b35a3d12f3f087a38eb76cfdaf`.
The screen met the advancement rule. The independent 10+0.1 SPRT
started at 17:19 PST against the confirmed mobility parent.

### S4B-H1 confirmation disposition

**Inconclusive at cap.** At 10+0.1, the candidate finished
206/128/176 W/D/L across 510 games, a 52.94% score and an estimate
of +20.5 Elo. Paired 95% at stop 49.22–56.67%, or −5.5 to +46.6 Elo.
The final LLR was 1.21, inside ±2.944. Penta 28/48/84/56/39.
All 64,286 plies replayed legally with zero faults. The runner
used 16,654.66 s wall and 16,684.82 s CPU. Keep M1 selected.
The consecutive-miss count is two.

### S4B-X1 · threshold-based capture staging

S3's full-score exchange prototype failed to confirm and spent work
simulating legal recaptures in both main search and quiescence.
This trial asks only whether an ordinary capture breaks even on its
destination. Use a cheap material gate and alternate least valuable
attackers with occupancy refreshed after each recapture. Stop when
either side can secure its preferred threshold result by declining
another exchange. Account for recapture promotion and defended king
recaptures. Other pins are approximated in this ordering heuristic.
Keep the preferred hash move first, promotions and en passant in
the normal tactical stage, and losing exchanges in their prior
relative order after quiets. Evasions and quiescence retain their
existing order. Every candidate move remains available to search.
This tests the effect of substantially lower exchange cost and
staging on the stronger, selectively searched Session 4 parent.
Use the shared correctness gates plus direct classifier fixtures.

Screen on the first 32 rows of exchange-screen (33-row source
SHA-256 `77e95b68a907184399d2d67225e0a7de1ef6a23e7e24b44ba7b56416e627d45b`).
Independent confirmation EPD SHA-256
`011a5620ec209520a9c01d7fd76b584f953391cfc0ac783f7bafffd29b211aa7`.
[Threshold SEE](https://www.chessprogramming.org/Static_Exchange_Evaluation)

The initial X1 core fixture put the opposing king in check in a
White-to-move FEN. The parser correctly rejected it. Move the fixture's
king off that diagonal and rerun the preflight. A restart of the local
driver now recognizes the already completed first screen. No X1 games
started before the recovery. The corrected fixture, core, repeated cold
signature and UCI preflight all passed with the same playing code.

### S4B-X1 screen disposition

**Did not advance.** At 5+0.05 on 32 fresh pairs, the capture
staging candidate scored 26/11/27 W/D/L, 49.22%. Paired 95%
38.28–60.16%, estimated −5.4 Elo [−83.0, +71.6]. Penta 6/4/13/3/6.
Both sides' median depth was 8, and all 7,875 plies replayed
legally with zero faults. Wall time 1,058.42 s and CPU 1,062.63 s.
Candidate SHA-256
`e3fc49789b31105eeb0cc1b90651bb41889ddf1d4aebb2d49e1fa574c8d8fbd6`.
The classifier's ordering effect remains uncertain. It received
no confirmation games. Preserve this exact candidate and its logs.

The consecutive-miss count reached three after R1, H1 and X1.
Close strength optimization. Transfer uses only the previously
qualified M1 engine. The four ranked trials consumed 898 starts
and replay passed every game. The stopping rule covers this trial
queue. It leaves the broader handcrafted ceiling open after M1's
large independent gain.

## Session 4C · handcrafted evaluation and efficiency

The primary immutable parent is Session 4B source `bdfa20c`, as
merged at `6bc0af5`, binary SHA-256
`63207bccbc69e572733007390aea848c6ba3b18e253a6dcb8cf8ce746f01ee01`.
Track ceilings of 3,200 starts, 48 CPU-hours and 32 active host-hours
independently, starting at zero misses. Use the established single-game
concurrency, 1T, 32 MiB, Neutral, 75 ms overhead, no ponder, zero grace
and fresh processes. Use fastchess at 5+0.05 on 32 fresh opening pairs
per screen. Advance strictly above even after a fault-free independent
replay. At 10+0.1 use fresh families, at most 255 pairs (8 elapsed
hours or 16 CPU-hours) and paired logistic SPRT 0 vs +20 Elo,
α=β=.05. Require the upper boundary and at least +10 Elo to promote.
A capped confirmation is inconclusive. Stop after three consecutive
misses; exact speed improvements carry the count forward. At paired
SD 0.30, the 255-pair fixed-N analogue has about 33% power at +20
Elo and 97% at +50 Elo at two-sided 5%. Use about five serial hours
as the planning upper estimate for an ordinary capped confirmation.
Reserve 9.5 host-hours for transfer and qualification. Up to 1,722
starts cover three screens plus confirmations and up to 804 starts
cover final direct, transfer, Panda and matched independent lanes.

### S4C-K1 · coordinated king pressure

Use each non-pawn piece's existing pawn-safe reach to count targets
in the enemy king's adjacent ring. For the king term only, also count
contact with defending pieces on the ring; the mobility mask already
excludes the attacker's own pieces. Count the number of pieces with
any contact, and sum targets weighted N/B/R/Q 3/3/4/6. Add
`min(120, units * max(0, attackers - 1) / 2)` to the midgame score
before tapering, signed by attacker color. A single attacker produces
zero; phase and saturation protect sparse and promoted-material
positions. The design tests coordinated live piece contact. It shares
the occupied rays, preserves the opponent pawn cover filter and
adds no pawn-shield measurement or check/pin legality claims.
Search verifies captures and mates. Before play, check color symmetry,
isolated versus coordinated contact, protected squares, mate and rule
fixtures, repeated cold signatures and normal UCI. Measure wall time
on equal node limits separately from the timed Elo decision.

Seed 2026120501. Screen uses the first 32 rows of the source EPD
`bd1c1f0d87bef93b2fb44bff5ca4a8281017cc53eaa4d7ef3680fc8c570fd751`.
Confirmation EPD SHA-256
`bc112b97f9479cd884cbfce1a8016bc6ba826dd24821dde6013165d7382ac1b8`.

### S4C-E1 · portable sliding-attack cost

The archived profile of the identical 4B binary counts 2.65M
evaluations on the cold depth-six suite, with roughly 24.1M calls
from the evaluator to four-direction slider kernels and 30.6M
from attack queries. Use an independent geometric walker over all
same-line occupancies to qualify two implementations of the same
attack contract. Compare the original four clipped rays, four rays
with a branchless far-corner sentinel, and a 2 KiB representation
using unsigned subtraction on files/diagonals and a rank lookup.
Only consider retaining a variant with exact static scores and
search parity, including fixed depth and nodes, and a repeatable
representative speed benefit. This is a semantics-preserving
experiment and does not enter the promotion counter.
[Sliding-line arithmetic](https://www.chessprogramming.org/Hyperbola_Quintessence)

### S4C-P1 · minor-piece complementarity

The material and square terms treat every bishop pair equally and
reward central knights independently of whether a pawn can dislodge
them. Test a single minor-piece activity package using original scores.
A bishop on each square color is worth 24/30 mg/eg cp per side.
Pawn-supported minors on relative ranks four through six are worth
24/12 cp for a knight and 10/6 for a bishop where no enemy pawn
ahead on an adjacent file can challenge the square. Enemy pawn
presence is a conservative structural veto even if the pawn looks
blocked. Two same-color bishops from promotion do not get a pair
bonus. Use existing passed-pawn corridors and pawn attack shifts.
The package measures structural activity alongside existing current
mobility, with tests for color symmetry, pawn challenges and
promoted bishops. Qualification is for the package. A positive
result would leave separate feature strength unresolved without
an ablation match.

Use the first 32 rows of activity-screen (33-row source SHA-256
`39b04faa7e5b833e26ba148c9ae3691c50390683e30544edc4845c9408382a78`).
The independent confirmation EPD SHA-256 is
`d52e7748d884dfa63df49b4ae217bcbcb669d7ad02033ee127b3676168ee65fb`.

### S4C-H1 · compact one-ply continuation ordering

Try a distinct context mechanism after the 4B signed global-history
trial. Key by previous moving piece and a 2×2 destination region,
then responding piece type and exact destination. Add the bounded
positive continuation score to the existing positive quiet score.
Update it only for a quiet beta cutoff, using the existing bonus
and a separate 2,048 saturation. At a root, on a null transition,
or after castling, provide no prior context. Underpromotion uses
the resulting piece type, and ordinary captures can provide context
without changing tactical ordering. Allocate 144 KiB per worker in
one contiguous, private table, once per search. Leave LMR eligibility
and retry rules intact so the trial isolates the ordering change.
Earlier useful quiets should avoid a forced full-depth re-search
after a late reduced scout. Inspect cutoff ordering, fixed-depth work
and timing. Timed Elo is the promotion gate.

Use the first 32 rows of continuation-screen (33-row source
SHA-256 `b5b8276184acf2fc7a8889174983e6f133aa562fd93beed38269adea9fa907d6`).
The confirmation EPD SHA-256 is
`9e760734e8de43158e0a87623eb2cced0abb2f46dc8c2e30b0d7d8ed3c418157`.

Before timing E1, inspect the AppleClang 4B machine code. It
still selects the piece type and loads the scalar weights inside
the mobility function. Add a third exact alternative that fixes
the four types at compile time and retains the existing slider
kernels. The E1 gate is exact per-position score parity, exact
depth, completed nodes, score and PV in every fixed-work batch,
and at least 1.05× median throughput with at least four of five
faster batches at both depth six and 300k nodes. Choose the
largest smaller-of-two speed ratios when multiple variants pass.
If a playing candidate has already qualified, repeat the exact
gate on that immediate evaluator before combining the changes.

### S4C-K1 screen disposition

The isolated king-pressure candidate scored 25/15/24 over 64 games,
50.78%, with a paired 95% interval of 40.63%–60.16%. Its relative
estimate was +5.4 Elo [−65.9, +71.6], and the five bins were
4/5/12/8/3. All 8,150 plies replayed with zero faults. Both sides
reported median depth eight. The candidate cleared the predeclared
above-even screen and started the independent 255-pair-capped
confirmation. The screen's wide interval leaves the effect unresolved.

Core fixtures covered lone versus coordinated ring contact and
mirrored score. Core and 1,000 UCI sequences passed. Two cold
signatures matched at
`13dfe3492550e8606a53d21334fc4e3a9320fbe71218246db69d004c01d1e379`.
The match binary SHA-256 was
`dfaa869899d0fa58a5bfaf9223391dd74e649eb41b92c6242577be3aa5736acc`.

### S4C-K1 confirmation disposition

**Inconclusive at cap.** The independent 10+0.1 lane finished
187/136/187 over 510 games, 50.00%, +0.0 relative Elo with a
descriptive paired 95% interval of −24.6 to +24.6. The final LLR
was −1.25 inside ±2.944. Penta 31/47/100/45/32. All 64,949
plies replayed cleanly. Both engines reported median depth nine.
The runner used 16,727.74 s wall and 16,779.17 s CPU. Retain the
4B evaluation. The consecutive miss count is one. Relative to
4B, K1 took 4.2% more wall time on the depth-six batch and 3.6%
more at 300k requested nodes. The depth-six node total changed
from 3,176,761 to 3,178,947. These timings include an altered
tree and should not be treated as isolated evaluation overhead.

### S4C-E1 timing disposition

**Retain the compact line arithmetic.** All score probes matched
4B at 16,706 generated standard and Chess960 positions. Both
replacement attack kernels matched an independent coordinate
walker for 2,239,488 cases each, covering all blocker subsets of
the four rook or four bishop rays on each square with the board
outside those rays empty and filled. All three alternatives
matched 4B's 32-position cold signature and preserved every
recorded depth, completed node count, score and PV in five
alternating batches at each limit.

| M2 Release variant | Median depth-six wall | Median 300k-node wall | Decision |
| --- | ---: | ---: | --- |
| Frozen 4B | 0.68747 s | 1.85182 s | Control |
| Sentinel rays | 0.63394 s | 1.74224 s | Qualified speed, slower than selected |
| File/diagonal arithmetic and rank lookup | 0.60088 s | 1.67012 s | Selected |
| Compile-time mobility piece types | 0.66518 s | 1.80390 s | Below speed gate |

The selected implementation saved 12.6% and 9.8% of elapsed
time with identical work, or 1.144× and 1.109× throughput. Its
binary SHA-256 is
`7ce1498e11bb183277351e8deb41615a421c04129ca333c615d35e1ecb3119ca`.
The per-search size of the new tables is zero. The shared
read-only arrays total 2,048 bytes. The 2 KiB layout costs less
memory than a full occupancy-to-attack table and needs no
CPU-specific lookup instruction. The consecutive miss count
is still one. P1 uses this binary as its immediate parent.

### S4C-P1 screen and confirmation disposition

The minor-piece package screened 29/15/20, 57.03% on 64 games
(+49.2 Elo, paired 95% −10.9 to +112.3). The independent
confirmation reached its cap at 199/133/178, 52.06% on 510
games. The estimate is +14.3 relative Elo, descriptive paired
95% −10.2 to +39.0. Final LLR 0.55, inside ±2.944, with penta
29/39/100/56/31. Both engines reported median depth nine in
confirmation. The audits covered 8,567 and 69,124 legal plies
with zero faults. **Inconclusive.** Keep the exact-work E1
build with 4B evaluation. The consecutive miss count is two.

Static score probes showed +12 cp for the supported stable
knight and zero when an enemy pawn could dislodge it. Opposite
color bishops earned +29 cp in the two-bishop fixture while
same-color bishops earned zero. Mirrored positions agreed.
Core, the repeated cold suite and 1,000 UCI sequences passed.
The trial binary SHA-256 is
`8fbf631e7cd9ac07ffce74c12d4915883855c91ce5d96eba78daa866ac65d152`.
Its signature is
`e3b060a89bfecf31741aed92488f4407fe842177f51bb7f4b626f0518bcb3495`.
The result establishes neither the package nor either component
individually. H1 uses the unchanged E1 parent.

### S4C-H1 screen disposition

Continuation ordering screened 30/14/20 over 64 games, 57.81%,
+54.7 relative Elo with paired 95% −10.9 to +124.5. Pair bins
2/4/14/6/6. The audit replayed 8,784 plies with zero faults. Both
engines reported median depth eight. Release core, 1,000 UCI
sequences and repeated cold signature
`b9a823bbaf422a033deeaf2fae6c6453bedd05c2daee2a6e3a8d663163aa7976`
passed. Binary SHA-256
`4f49b7e25a0bab57805d1ed16678531aed77766151bf37eceaf01ed8f3169565`.
The positive screen opened the independent 10+0.1 confirmation.

### S4C-H1 confirmation disposition

**Rejected by the promotion SPRT.** The independent 10+0.1 lane
crossed the lower boundary at LLR −3.00 after 220 pairs.
W/D/L 156/104/180, score 47.27%, relative estimate −19.0 Elo.
The descriptive paired 95% interval is −46.1 to +7.9 Elo.
The result favors the 0 Elo hypothesis over +20 under this design,
and the interval leaves the size and direction of a true
difference versus even uncertain. Penta 29/52/78/36/25.
All 56,586 plies replayed cleanly. Both sides reported median
depth nine. The runner used 14,448.75 s wall and 14,490.61 s CPU.
Retain E1 with the 4B evaluation and search. The consecutive
miss count reached three and closed ranked trials.

Review the original candidate sources outside the playing build.
In a scratch checkout of `bdfa20c`, apply `king.patch` using
`git apply`, or `sentinel.patch` and `types.patch` individually
with `git apply --unidiff-zero`. The minor activity and continuation
patches are each based on E1 at `02a206b` and also use
`--unidiff-zero`. The compact [replay files](../benchmarks/session-4c)
contain original Pandamizu trial code. The local archive preserves
the exact match source snapshots, selected and unsuccessful binaries,
traces, opening maps and referee inputs.

### Selected build cross-check

A second set of five alternating fixed-work batches measured
0.602 s at depth six and 1.663 s at 300k nodes, versus 0.689
and 1.852 s for frozen 4B, with exact work parity again. The
older pre-mobility S4 engine took 0.466 and 1.458 s on the same
input. The selected optimization recovered about 39% and 48% of
the measured 4B-to-S4 elapsed-time gap. S4 searches a different
tree, so these ratios describe workload time and cannot isolate
the cycle cost of one evaluation call.

The initial direct 4B lane had median depth nine for both sides.
Median reported throughput rose from 5.39M to 6.11M NPS (+13.2%)
with the 4C implementation. Relative Elo was +7.2 with a paired
95% interval of −29.0 to +43.7. All 24 fixed-node pairs replayed
exactly the same move sequence under reversed engine identities.
The 4C speed gain is established at equal work. The tournament
leaves its Elo effect unresolved.

Continuation-ordering instrumentation recorded 59.2k contextual
updates across the 32 cold depth-six positions. The new ordering
reduced full-depth scout retries from 339 to 323, while total
depth-six work grew from 3,176,761 to 3,248,527 nodes and median
elapsed time from 0.602 to 0.619 s. No weaker or stronger LMR
margin was added. The local annotation counts and the timed
decision explain why completing fewer retries alone did not
qualify the candidate.

The forced C++20 shift-and-mask fallback independently matched
the same 2,239,488-case reach oracle. The final exact-work timing
repeat and both independent-opponent replication results are in the
[handoff](HANDOFF.md) and [4C manifest](../benchmarks/session-4c-manifest.json).

## Session 5 preregistration · before candidate decisions

Use the immutable 4C binary and clock. Freeze 240 previously unscored
probe positions drawn from separate development game families (including
960), 20 per stratum per half, one position per family, equal moving
colors. Use archived play to sample real decisions, with material,
phase and source recorded. Sampling strata are indications from the game,
subject to independent verification. Independently analyse the top three
with the pinned full-strength Stockfish 19 at 200k nodes, one thread,
32 MiB cold hash. Primary opportunities have at least two lines within
10 referee cp, including one checking best reply and one nonchecking
reply. Confirm these at 1M nodes and seek Arasan 26.1 at 200k for
disagreements. An unlabelled choice remains unknown. Require complementary
verified choices for a positive transition. Baseline incidence is unknown.
Six favorable discordances with no reversals could exclude zero by an
exact paired test; with 12 eligible positions even two changes have
large uncertainty. Use the final half once. Report by source family.

Z1 uses one plausible previous-iteration alternative, an exact
same-depth verification and the specified 8 internal cp limit. Protect
tactical PVs, claims, unstable scores and low clocks. A credible checking
reply on the exact neutral PV is the initial exposure signal. Record
Neutral, identical search with objective selection, and Zen on identical
cold positions. At most one bounded verification per iteration, with
aggregate verifier nodes <=10% of ordinary work and original hard stop.
If development produces no preference activations, discontinue this
mechanism before spending independent match resources. Examine opportunity
frequency and report any architectural alternative for owner review.
If activated, require zero new mandatory failures before final matches.

T1 tests unchanged hard limits with a shorter soft budget for a stable
PV and modest extension after a best-move change. Compare four cells
at the same clock on probe positions, and check low-clock, stop and hit
paths. Retain Fixed absent evidence of a safe playing advantage.
Reserve 512 independent reversed pairs at 10+0.1 for the locked Zen
configuration against 4C. At pair SD .30, true even score has approx.
70% probability of clearing the one-sided -20 Elo threshold (score
.47125). Use stratified paired bootstrap fifth percentile, 20k draws.
Reserve 240 more starts per mode for both pandas, 96 for screening,
and headroom for pilots/clock and faults within 2400 starts, 40 CPU-h,
30 active host-h. Serial timed play. At 30 seconds per game the primary
lane costs ~8.5 hours. Skip final tournament expenditure for a candidate
that fails development gates. No release-reserve access.

### S5 development disposition and safety lanes

At 100,000 cold nodes, Z1 made zero substitutions in the 120
development decisions. All 15 additional searches exhausted their
local allowance before verification. Neutral, Verify and Zen returned
the same 120 moves. The primary labels contained only one verified
mixed opportunity per split. Stop Z1 development, lock the binary
and Fixed for the descriptive final replay. An additional development-only
oracle with uncapped full-window root lines will distinguish the
cost of verification from the rarity of close king-exposure choices.
Keep the initial implementation available for reproduction. No constants
will be fitted to final results.

Use the 12-family pilot at 5+0.05 for a descriptive direct comparison
of Zen/Fixed with frozen 4C, then the same families to screen Neutral/
Adaptive against 4C. A small pilot cannot independently qualify either
policy. Use 24 pairs per predecessor from the separate fresh panda block
at 5+0.05 for regression only. Run serially and audit all starts.
The 512-pair primary confirmation remains unspent under the preregistered
zero-activation rule. Keep Fixed and pondering off for these comparisons.

### Z1 and T1 measurements

Z1 consumed 21,511 additional verification nodes out of 12M total
development nodes and 23,788/12M validation nodes (0.18% and 0.20%).
Failed work was charged against the original cap. In validation two of
eight attempts completed. Neither qualified for substitution. Even
the extra-work control lost one completed iteration in aggregate in
validation, with no changed moves. Mean response times on the 120
validation positions were 15.70 ms Neutral, 15.75 ms Verify and
15.71 ms Zen. Timing differences of this size are unresolved. Release,
ASan/UBSan and TSan produced identical moves, scores/PVs and work
counters on all 360 development requests.

| Clock pilot, 30 positions | Mean ms | Completed depths, summed | Abandoned iterations | Nodes |
| --- | ---: | ---: | ---: | ---: |
| Neutral / Fixed | 159.16 | 275 | 1 | 30,429,735 |
| Neutral / Adaptive | 161.61 | 272 | 3 | 30,888,942 |
| Zen / Fixed | 158.33 | 275 | 1 | 30,430,852 |
| Zen / Adaptive | 162.62 | 272 | 3 | 30,813,003 |

Classifying stability from the separate 100k-node Neutral trace,
Adaptive saved a mean 14.5 ms on the 12 stable positions and spent
13.7 ms more on the 18 less stable positions in Neutral. In Zen
the differences were −11.3 and +14.7 ms. This supports the intended
direction of allocation. Three fewer completed plies in aggregate
and more abandoned iterations give no basis for claiming better search
quality. Retain Fixed pending independent strength evidence.

On 15 recorded standard-game continuations where the engine found
the played move and predicted a reply, eight predictions hit and
seven missed. Replaying with a 40 ms simulated opponent turn and
50 ms movetime after hit used 1.955 child CPU seconds for the full
on batch versus 1.200 off (+63%). The timer granularity on this host
made actual simulation intervals longer in some cases. On completed
iterations the next-move mean depth rose from 7.60 to 8.27, with
mean completed nodes increasing from 162,127 to 354,661. Maximum
miss cancellation was 0.472 ms and maximum post-turn response was
50.18 ms. These conditional observations measure real work reuse;
strength and Raspberry Pi service impact remain unresolved. No
opponent time was available to the match engines.

All four clock-pilot cells chose the same root move on each of the
30 positions. The completed-depth and allocation differences had no
measurable decision effect on that sample.

The direct 12-pair diagnostic ended 10/6/8 (+29.0 local Elo, paired
two-sided 95% interval −43.7 to +104.4). Median game duration was
16 seconds, p90 19 seconds. The result leaves substantial uncertainty.
The locked 512-pair noninferiority test was not entered.

### Session 5 match disposition

Retain 4C Neutral/Fixed. Neutral/Adaptive finished 7/5/12 against 4C
over the matched 12 pilot pairs, −73.5 local Elo [−154.1, +14.5].
Zen/Fixed scored 43/3/2 against Pandafish and 34/10/4 against
Pandatran (24 pairs each). All 144 starts replayed legally without
faults or forfeits. The direct style pilot's descriptive one-sided
95% lower bound was −29.0 Elo. The larger independent noninferiority
test was deferred by the development gate.

In the direct games, Zen/Fixed converted 6/9 referee advantages
and saved 4/9 inferior positions at the fixed 16-ply landmark.
The family bootstrap 95% intervals were 33–100% and 11–78%.
Median played lengths were 114 plies for wins, 126.5 for draws
and 112 for losses. Four of ten wins involved at least four plies
below the starting material balance. None finished within 60
played plies. None of six draws ended three material points ahead.
These descriptors and the published counts for all lanes have
limited precision. They cannot establish a shift in personality.

## Session 5B preregistration · supported activity

Frozen 4C at `02a206b81d8e11ca99d387a11b819de8dca05c04` is the
control. The owner authorized evaluation throughout the tree, conventional
search experiments, and separate ceilings of 2,400 starts, 40 CPU-hours
and 30 active host-hours. Use the M2, serial matches, one search thread,
32 MiB, Fixed, 75 ms overhead and Ponder=false. Preserve Session 5 options
and artifacts. Session 6 inputs stay sealed.

Test one symmetric middlegame hypothesis at two fixed intensities.
Reward joint control of central and forward squares free of opponent
pawn attack, and developed nonqueen pieces supported there by another
piece or pawn. Reuse the slider reach already computed for mobility.
Neutral mobility counts destinations per piece. This term distinguishes
shared access and occupied footholds. It carries no material, move-type,
draw or root-color preference. Score one or two times a maximum 20 cp
per side before standard phase tapering. Preserve legal search, rule and
mate handling, and isolate evaluator-specific TT entries. Search order
and bounds may change through ordinary static scores and cutoffs.
Risk includes overconcentration, ignoring multi-purpose flank play, and
a static supported square appearing useful when a pinned defender
cannot recapture. Test both intensities against the zero-term ablation
at equal fixed work. Do not fit constants to final observations.

**Corpus and primary endpoint.** Draw from played 4C development games,
excluding every Session 5 probe source family. Draw one position per
opening family by seeded selection, uniformly over live positions after
six played plies with at least five plies remaining in the archive.
Assign each family to development or validation by stable seeded order.
The first 120 of each split's shuffled positions form the natural
sample, subject to availability. Keep the two halves disjoint.
Enrich separately from the remaining families plus unused natural
families in that same split after the natural allocation, screening
with no candidate outputs. If available, include distinct 960 start
families in the sampling frame. Match/position inferences refer to
these archived game populations and tested node limits.

Use the pinned full-strength Stockfish 19, Hash=32, Threads=1, cold per
request, four PVs at 100k and then 400k total nodes for provisional
opportunities. Require exact unflagged scores, absolute best score at
most 150 cp, and both contrasting quiet moves within 25 referee cp of
best at both budgets. A quiet move is noncapture/nonpromotion and does
not give check. At plies 1, 3 and 5 of each independent PV, count up to
four empty or enemy-occupied squares beyond the center line reachable
by each nonking, nonpawn own piece which itself is backed by another
own piece. Exclude destinations covered by an enemy pawn and use
geometric piece attacks with occupied rays. Average the three
snapshots. High moves must exceed the same low move by at least two
destinations per snapshot on average at both budgets. Use a unique
high move (highest common qualifying mean at the deep budget, break
ties by UCI text). This measures persistent access by supported pieces,
including flank activity, and is separate from the candidate's static
joint-control score. It remains a PV proxy for one line of resistance.
Only enrich outside the natural sample. Freeze eligible families and
the high/low labels before candidate replay. Keep all prelisted
families and report outside-shortlist decisions separately.

The primary style measure is the absolute change in the proportion of
independent enriched positions selecting that high move. Report favorable
and reverse discordances, an exact two-sided sign/McNemar p-value at
5%, and a paired 95% family bootstrap (20,000 samples, seed 20261205).
Use a bounded-mean interval for degenerate bootstrap. Require at least
40 validation opportunities, +10 pp observed and the interval lower
endpoint above zero. For scale, at N=40 a 0.30 discordance probability
and true +0.15 effect yields only about 41% approximate two-sided power;
at N=100 about 82%. An inadequate pool cannot qualify; changes remain
descriptive. Natural recognition requires ≥15% different moves at
100k and ≥10% at 300k on untouched validation FENs. Report Wilson 95%
intervals, same-depth/phase breakdowns and the historical immediate
checking-reply proxy as exploratory. Label changed choices by cold
independent restricted single-PV analysis at 100k and 400k, with
unrestricted 400k context. Report score losses and outliers; investigate
persistent adverse differences greater than 50 cp. Require zero new
failures in the historical rule fixtures and additional forced
tactical/endgame checks. A loss of a confirmed mate, only defense, or
draw resource is disqualifying. No global claim of tactical equivalence
follows from the finite suite.

**Advancement and spend.** Compare both intensities on development at
100k/300k. Advance only with ≥15% and ≥10% disagreement respectively,
at least +5 pp on a development pool of ≥20 enriched opportunities,
zero new mandatory failures, and median fixed-node wall cost ≤15%.
Choose the lower intensity if both pass. Freeze one finalist before
validation outputs. Do not use validation to retune. If neither passes,
stop this mechanism. A new mechanism would require a different
testable hypothesis and independent validation families, with at most
three consecutive unsuccessful high-priority trials. Separate
root-policy and ordering work are deferred unless the diagnostics
show a specific need.

If the development and final style/safety gates pass, run a 32-pair
fresh 5+0.05 gross-harm screen, require ≥45% and zero faults, then
1,024 games on independently generated 512 pairs at 10+0.1.
Use a fixed-N one-sided 95% stratified bootstrap lower bound above
−20 local Elo, seed 20261202, 20,000 draws. Pair SD 0.30 gives about
70% power at true even; estimate again from the screen without revising
the floor. Allocate 1,024 starts and up to 13 host/16 CPU-hours to
this lane before starting secondary tournaments. If the style gate
fails with substantial activation and clean safety, permit one 32-pair
descriptive direct lane for the development-frontier candidate and
24 pairs per Panda as a regression diagnostic. No credentials, live
or production hardware use. Preserve exact match and probe inputs
locally with committed hashes. If confirmation qualifies, test 60
fresh 10+0.1 pairs per Panda, each ≥55% with paired 95% lower bound
above 50%, plus slower/960/fixed-node and independent transfer
as budget allows. No use of the Session 6 reserve.

### Pre-candidate enrichment expansion

The first referee-only pass found too few stable labels on development
for the registered gate. Before running any candidate replay, expand
referee screening within the existing enrichment families. Retain each
verified initial label. In families without a label, revisit the same
archived source game and screen up to 20 more live positions, one
randomized pass per family, after the first six played plies and with at
least five plies remaining. Screen only positions with at least four
total nonpawn, nonking pieces and an immediate geometric access spread
of at least two squares between legal quiet candidates. Use the same
two referee budgets and contrast rule. Keep the first verified position
per family, never sample a natural family, and stop after 60 eligible
families per split or exhaustion. Record the full original screen and
supplement separately. This expands the search for opportunities using
only independent evidence. The endpoint and advancement thresholds
remain as registered above.

### S5B-R2 · defend access to the king

The supported-activity candidate changed 6/120 and 13/120 natural
development moves at 100k nodes, below the registered 15% threshold
at either intensity. Its validation cannot qualify it. Preserve the
candidate and run its locked higher intensity once on validation for
descriptive evidence. Use an independent archived 4B sampling frame for
a second mechanism with a different chess hypothesis and endpoint.

R2 penalizes weak access lanes around the root mover's king only. A
forward two-rank gateway on the king's file or its neighbors is exposed
when uncovered by a friendly pawn and accessible by an opponent
nonpawn piece. The evaluator weights open pawn lanes and convergence
by multiple pieces or a heavy piece. It caps the penalty at 48 cp
before the existing phase taper. It leaves the opponent's king under
the 4C valuation, avoiding a direct incentive to chase king attacks.
A quiet preventive move or a blocking piece should help alongside
active counterplay that removes the relevant attacker. The risks are
overvaluing geometric exposure, disfavoring trades that make sense under
calculation, and suppressing necessary sacrifices near the king. Use no
extra attack generation in the search. The TT domain includes the root
mover for this mode. Keep all established tactical and rule gates.

Use 4B's history confirmation, mobility confirmation and selected
transfer games, in that order, with seed 202612054, excluding every
Session 5 and 5B-R1 family and variant endpoint if shared. Draw the
natural corpus and first enrichment position as in R1. For each spare
family screen up to 20 additional positions where legal quiet moves
produce a spread of at least two immediate risk units. The independent
primary label uses the R1 fixed referee settings and same-score band.
At plies 1, 3 and 5 on the referee PV, measure distinct reachable
destinations of *legal nonpawn opponent moves* within two squares of
the root mover's current king, excluding mover pawn-controlled squares.
This measures a larger legal access zone and varied reply types,
including quiet approaches. The favorable move has at least two fewer
access squares on average at both budgets. Retain the first verified
pair per family and at most 60 enriched families per split. Stop R2
or advance using the same sample sizes, magnitude, disagreement, safety,
cost and tournament gates as R1. Make a single fixed-intensity trial.

### Supplementary adversarial replay

Replay the 40 archived Session 5 tactical-stratum positions at 300k
nodes with all four scoring settings. The original sample contains
tactical indications, not 40 proven forced moves. Independently label
a mandatory move only when the referee identifies the same sole legal
root or the same unflagged leader over the next move by at least 100
referee cp, at both 100k and 400k MultiPV=3. Cross-check changed moves by
the same cold restricted single-PV procedure as natural play. Count a
mandatory regression when Neutral finds the labelled move and Zen
misses it. Preserve both positive and adverse cases as diagnostics.

Both candidates missed the 100k natural-frequency development
threshold. Resilience changed 11/120 decisions at 100k and 12/120 at
300k. Keep both profiles and report one descriptive validation replay
for each at its locked expressive setting. Spend no direct or transfer
match games. The independent 512-pair and Session 6 reserves remain
unused. The development rates are too low to justify a third
evaluation trial against the same scientific objective with another
nearby set of static weights. No candidate-specific validation
results may alter these decisions.

The referee's final UCI update can be a bound. For objective-quality
diagnostics only, additionally replay changed moves and capture the
last unflagged completed iteration within each of the same 100k and
400k budgets. Preserve final-bound outputs from the original run.
Report exact depths, and separately list matched-depth differences.
This supplementary quality replay does not change opportunity labels
or any advancement threshold.

### Session 5B disposition

Supported activity reached 52 enriched validation families after
expansion. Intensity 2 produced three favorable and two reverse
discordances, +1.9 pp [−5.8, +9.6]. Both intensities missed the same
mandatory tactical defense. King resilience reached 13 validation
families and produced zero directional discordances despite five
changed choices. Its natural validation rate was 8/120 at both node
caps. Neither evaluation passed the preregistered gates.

The 512-pair lane, Panda regressions and independent-opponent matches
remain unplayed. Preserve frozen Neutral and the opt-in experiments.
The [personality report](PERSONALITY.md#session-5b--in-tree-personality-experiments)
contains annotated cases and secondary measurements. The
[Session 5B manifest](../benchmarks/session-5b/manifest.json) records
identity, exact samples, intervals, artifact hashes and budget use.

## Session 5C · preregistered behavior and candidate development

Freeze competitive Neutral at `02a206b81d8e11ca99d387a11b819de8dca05c04`.
Use the M2, 1T, 32 MiB, Fixed, 75 ms, MultiPV=1 and Ponder=false. Start
from the verified historical opponent and referee identities. Budgets
are 2,400 tournament starts, 40 CPU-hours and 30 active host-hours.
Reserve 1,024 starts and 13 active/16 CPU-hours for direct confirmation;
reserve 240 starts and 3 active/4 CPU-hours for both Panda regressions.
One game at a time. Reserve separately up to 128 development starts,
240 for optional transfer and 4 active/6 CPU-hours for independent
referee work, builds, measurements and safety. Do not open the Session 6
reserve. The remaining headroom can absorb infrastructure incidents.

**Behavioral hypothesis.** When close alternatives exist, one may preserve
more useful access through two strong replies, either by improving own
coordination or restricting the opponent. Carry the board through three
to six plies and score both sides. Label progress from surviving
pawn-supported penetration, rook file access and freedom of the least
mobile surviving minor, and tag observable pawn weaknesses. An option
can qualify regardless of whether it starts with a check or capture.
A recognized move must have positive net effect and hold up at both
referee settings. A mandatory single defense or win belongs to safety.

**Independent frame.** Pull one seeded live position per archived opening
family. Keep both colors, broad phase and score bands, and available
Chess960 rows. Sessions 4 and 4C used disjoint generated family schedules
for the selected archive lanes. Use 4C and 4B sources for development and
untouched Session 4 sources for validation, with disjoint 960 starts.
Use a natural sample of up to 160 families per split. Separately screen
up to 440 further families per split for enriched opportunities. Natural
and enriched endpoints have separate denominators. Retain move stacks
when reconstructing the analysis board. Condition estimates on the
archive populations. Validate depth stability of alternatives before
using them as style evidence. Use full-strength pinned Stockfish with
cold hash and matched node budgets. Probe the top four roots at 60k and
240k nodes, retain alternatives within 35 referee cp at both budgets
when the leader is within ±200, and independently verify two top opposing
replies to each contrasted move at 120k and 360k total nodes. Require
each reply within 45 cp of best at each budget, and compare conservative
trait ranges on those reply trajectories. Require at least five PV
plies after the root across the two budgets. Record all thresholds in
the corpus script and use final complete, unbound MultiPV updates.

**Endpoint.** Credit a choice of the verified more sustainable move over
the verified comparator. Use two distinct positive-supported choice
sets when there is more than one clear contrast, retaining the selected
contrast across budgets. An unlabelled action receives zero credit and is
reported separately. The primary endpoint is the absolute increase in
the proportion choosing the more sustainable option on untouched
enriched families at 300k requested engine nodes. Require at least 80
verified independent families, +12 percentage points observed and a
paired two-sided 95% interval excluding zero. Report exact two-sided
McNemar p and a 20,000-draw within-source family bootstrap with seed
202612067, or a bounded-mean fallback when the sample degenerates.
At 80 families with a 0.30 discordance rate and approximately normal
sampling a true +0.17 shift gives about 83% power for a positive 95%
interval, before the effect-size floor. The natural sample estimates
frequency and objective quality with paired uncertainty, without a
disagreement quota. Report 1M-node persistence as corroboration. Require
zero new mandatory failures and independently examine any changed move
that loses more than 50 referee cp at both budgets. A recognizable
result needs identifiable moves, a corroborating depth and coverage
across several families and chess situations. A single geometric proxy
alone cannot certify recognizable Zen.

**Development sequence.** First inspect blinded referee pairs and their
reply paths, then score a cheap root-time predictor against development
labels. Limit mechanism work to two materially distinct candidates or
a justified redesign and one retest. Advance only with a positive
development effect (at least +8 pp at 300k on at least 30 independent
opportunities), zero new mandatory failures including the Session 5B
defense, no unresolved loss greater than 100 cp at both referee budgets
on development, and median fixed-work batch wall cost within 15%.
Use a corresponding zero-preference or equal-extra-work ablation.
A small game trajectory lane is optional for an advancing candidate:
up to 16 matched reversed-color pairs against each of two fixed
opponents at 5+0.05, counting both candidate and control games up to
128 total. Use the same starts/clocks, compare after 6, 12 and 24 plies
and resample the matched opening. That lane is diagnostic and excluded
from strength confirmation.

Before validation, freeze one binary/config and the corpus manifests.
Full strength confirmation uses the established 512 independent fresh
pairs at 10+0.1, five pair bins and the preregistered one-sided 95%
stratified bootstrap lower bound strictly above −20 Elo (seed 20261202,
20,000 draws). At pair SD .30 true even clears the boundary with about
70% power. Run both 60-pair, ≥55% and lower paired 95% bound above
50% development Panda regressions at 10+0.1 if the candidate reaches
qualification. A style-qualified candidate that misses noninferiority
stays experimental with its measured tradeoff. Apply the technical QA
independently. Record any early corpus or feasibility stop before
running candidate validation.

### S5C corpus design revision before candidate work

The ongoing original development screen had 1 strict contrast among
its first 113 natural draws. Seventeen positions had full trajectories
for multiple alternatives. In nine of those, at least one move beat
its comparator by one full trait unit in the worst sampled reply at
both budgets. The strict rule compared each move's worst reply with
the other's best. That distinguishes disjoint trajectories but misses
an improvement in resilience when their ranges overlap. Preserve the
strict label and raw responses. Freeze a second, main contrast before
running a candidate or inspecting validation: require both the
worst-to-worst and mean-to-mean differences to be at least one trait
unit at each budget, with the sign consistent across budgets. Means
weight the two replies equally as a stress summary. They assign no
predicted reply probabilities. Select the pair maximizing the
minimum of those four differences, tie by UCI move text. Retain the
same absolute +12 pp, 80-family, 300k-node validation requirement.

If the first pass yields fewer than 100 enriched families, screen up
to two further random positions per eligible enriched family, using
the same independent chess and trait checks. Preserve the original
natural denominator and every screen. Stop enrichment at 100 labels
per split or exhaustion. No engine output guides the corpus
selection. Candidate development may use earlier archived positions
for regression, including the exact 5B failure.

Register a reply-aware root trial after the development corpus
mechanism check. The intended portable intervention ranks plausible
opponent responses with shallow objective evaluations, measures
which side retains usable routes under a sampled reply, and uses an
objective PVS window for a bounded preference. Keep mate, draw
and rule domains objective. Test two stated intensity settings at
equal fixed work and verify the zero-preference variant. Retain the
usual root search as reference; compare exact restricted referee
scores for changed decisions. A second mechanism needs distinct
evidence from the first trial or from the feasibility data.

### S5C R1 and R2 · reply estimates and searched trajectories

R1 (`Zen Replies`) samples the two best opposing replies under the
Neutral static evaluation, requiring a difference of no more than 50
internal cp between them. It evaluates the smaller positional-access
edge over the two resulting boards. In the engine predictor, access is
the union of pawn-safe advanced destinations for minors and rooks,
with additional pawn-free rook entries and a penalty for cramped
minors on either side. Start after four complete iterative depths.
Test signed preference ±12 and ±24 internal cp per move at bias 1
and 2. The maximum difference between two preferences is twice the
per-move cap. Bias zero runs the reply predictor with objective
selection and objective scout windows. Widen objective scout windows
only when a move can beat its incumbent on the combined score.
Reject sign changes, mate-band preference, repetitions and draw
claims seen on either PV. Compare against frozen Neutral at 100k,
300k and 1M work, then run restricted referee quality at 200k and 800k.

The 160 natural development decisions gave 10 and 13 disagreements at
300k, and the high-move endpoint was unchanged on its 12 verified
natural opportunities at both biases. Frozen Neutral chose outside the
scored alternatives on six of those 12. All modes passed 15/15 on
the earlier mandatory suite, including the adverse Session 5B case.
The availability of plausible roots and the shallow response forecast
are different problems. The second test isolates the forecast from
the search work by making ordinary PVS prove the relevant
continuations and measuring the actual searched paths. Set a fixed
16 cp widening at depth five and above for all roots until the current
objective estimate leaves the ±200 band, and compare bias zero with
bias 1 and 2 on exactly that worked tree. Use a guard on the final
objective score, mate, sign and claim safety. The trajectory score
is the smaller positional-access edge after the second and third
own turn in each searched line. An alternative must retain at least
three more access units at both recorded landmarks and remain no more
than 16 objective cp behind the completed objective leader. Rank using
the same 1x/2x tradeoff, with zero choosing the objective line. This
uses a searched principal reply sequence. It does not verify a second
deep reply at runtime. The independent label still uses both replies
at both referee budgets. No final holdout input guided this design.

For a sparse endpoint (fewer than six discordant families) or an
equal-endpoint bootstrap interval, use the bounded-mean 95% interval.
A stratified bootstrap with only one or two informative families
can report a degenerate positive bound, as the natural development
replay demonstrated. Preserve the underlying transitions, recompute
with the conservative interval and retain the exact McNemar p-value.
This rule precedes candidate validation.

The second-referee node pilot exposed an infrastructure mismatch:
Arasan 26.1 returned 17 nodes at depth two for one restricted root
under both 200k and 600k requests. Preserve the pilot and repeat the
same 24 positions with fixed depths eight and ten, requiring actual
depth parity. The pinned Stockfish node analysis remains the primary
opportunity label. The first limited-root Pandamizu coverage script
also expected a MultiPV index when single-PV info omits it. Treat a
missing index as one, preserving the original aborted run. These are
harness findings. Neither was a game start or a playing-fault exclusion.

The natural development probe identified real strategic safety
regressions for Zen Lines despite its clean mandatory suite. At 100k
both exposed biases played 32.Kf1 instead of 32.Rb5 in 4C king-confirm
game 53, giving up 142 and 192 Stockfish cp relative to frozen Neutral
at 200k and 800k. The search-equivalent bias-zero profile selected
32.Rb5 at that cap. At 300k, `19.h3` instead of `19.Qe1` lost 113
and 148 cp across both budgets in a separate game, at both biases
and at bias zero. The wider search completed depth four, compared
with depth five from Neutral. Zen Lines fails the safety advancement
rule. Keep its ablation and future validation descriptive regardless
of the larger pool's directional outcome.

### Comparable-depth referee correction

The corpus audit found that Stockfish can flush a mixed-depth MultiPV
group when a node budget interrupts an iteration. A group with four
ranks and no bound flags is insufficient. For example, one archived
position returned depth 23 on its first line and depth 22 on the
next three. The proposed retain-last logic also allowed duplicate
root moves in this situation. The original labels and development
pilot are preserved as provisional. Before replaying any validation
candidate, require every rank at one depth with distinct PV heads.
Rerun affected rows on the same FEN, move history, referee and work
budgets. Recompute the candidate-blind enrichment selection from the
corrected rows. Preserve the existing search and label thresholds.
Reuse archived outputs only when all retained groups already meet the
complete-iteration condition. The independently restricted tactical
score probes use one line, and their adverse findings survive this
correction. The Session 6 reserve remains separate.

Report a descriptive sensitivity count restricted to actual transitions
between the labelled low and high moves. The primary high-choice endpoint
also captures moves from an unlabelled choice to the high option. Such a
transition changes measured selection propensity and leaves the trait
difference versus the unlabelled move unknown.

Both experimental binaries and bias settings were frozen before the
validation replay. Its raw output was kept separate while the corrected
development enrichment ran. The corrected validation screen exhausted
its registered expansion and supplied 76 enriched families. This is
below the 80-family qualification floor. These results can inform the
research record even if every observed effect has its intended sign.

### Session 5C disposition

At 300k nodes on the corrected 89-case development set, Zen Replies
bias 1 and 2 changed the high-choice rate by 0.0 and +1.1 pp. Zen Lines
changed it by +2.2 and 0.0 pp versus frozen Neutral, and by 0.0 and
−2.2 pp versus the same-work ablation. Both prototypes missed the
+8 pp advancement gate. Zen Lines also failed independent objective
quality. At 3.2M Stockfish nodes, the weaker rook-ending defense and the weaker 19.h3 choice persisted. Arasan
at depth 12 confirmed the same directions on standard boards.
The bias-2 Chess960 castle also remained inferior on deeper Stockfish
replay.

On the 76 corrected, independently drawn validation opportunities,
the 300k endpoint estimates were 0.0 and −1.3 pp for Zen Replies and
+2.6 and +1.3 pp for Zen Lines versus frozen Neutral. All intervals
included zero. Zen Lines trailed its own same-work ablation at both
biases. It changed 18 and 19 of 160 unchanged-FEN validation decisions
at 300k, while Zen Replies changed 9 and 12. Both candidates passed
all 15 mandatory tactical decisions. The cross-referee comparison
showed inconsistent objective proximity even after depth controls.

Retain both experimental modes for reproduction and frozen Session
4C Neutral/Fixed for competitive play. The study fired its advancement
stops with zero tournament starts. The −20 Elo noninferiority lane,
both Panda regressions, and match-based trajectory and transfer
evidence remain open. This closes the two Session 5C mechanisms
without a qualified candidate. Further architecture work needs
a stronger independently corroborated behavioral target and a
preflight showing that the affordable runtime signal identifies it.

## Session 6 · v1.0-rc1 preregistration

The owner deferred Zen and authorized a Neutral-only release candidate.
The RC uses the frozen 4C search and evaluation sources with an updated
UCI version string. The experimental sources remain at the merged 5C
commit. The M2 binary and two Linux cross-builds are frozen in the
[candidate manifest](../benchmarks/session-6/freeze.json). Both clean
M2 builds and both builds per cross-target match byte for byte. M2
reproduces the 32-position signature, and the five alternating depth-six
and 300k batches preserve every completed line and node count. There is
no further hot-path change to qualify. Run an equal-clock 4C identity
pilot on four archived development pairs at concurrency 1 and 2. Use
concurrency 2 only if the pilot has clean games and the measured host and
clock checks support it. Use a single primary lane at a time.

After this freeze verify the original 60-family Session 6 reserve and
recover its legal ancestry from the pinned source book. Exclude any
endpoint or family already used and any ambiguous cross-family book
transposition. Split the valid reserve among two disjoint 192-pair lanes
and supplement each to 64 e4, 64 d4 and 64 other four-ply families with
new legal eight-ply lines, using the frozen v0 depth-five ±85 cp filter.
Verify ancestry and disjointness across primary and standard transfer
lanes. Prime the schedule with seed `2026120608` and hash all inputs
before the first held-out game. No candidate play informs allocation.

Play 384 games per predecessor (768 starts), 10+0.1, 1T, Ponder=false,
75 ms candidate overhead, 32 MiB candidate hash, supported predecessor
defaults, GOMAXPROCS=1, fresh processes, strict with zero grace and no
score or length adjudication. Sample the 64 MiB resident envelope. Audit
each game's exact reason and independently replay the pairs. Score each
opponent independently. The gate is ≥55% with two-sided 97.5% lower
endpoint above 50% and zero unexplained faults. Report 95% and 98.75%
intervals too. Use the established 20,000 within-stratum pair bootstrap
draws with seed `20261202`. Do not promote an incomplete sample.

Transfer uses 24 pairs each against Stockfish 19 Skill 7 and Arasan 26.1
Elo 2200 at the established 5+0.05 anchor clock. Additional lanes are
18 pairs against Pandatran at 30+0.3, 24 fixed-work pairs against 4C
at 50k nodes with a nonbinding clock, and 24 new Chess960 start pairs
against Stockfish Skill 7 at 10+0.1. The 512 MiB external envelope
applies to the neural opponents. Real-clock safety uses a reversed
pair at each of the six project clocks, plus low-clock and contention
fixtures. Run a two-hour local soak. Start, CPU and host ceilings are
2,400, 64 hours and 50 hours. Keep safety and soak costs in the ledger
and favor complete primary pairs over optional additional comparisons.
