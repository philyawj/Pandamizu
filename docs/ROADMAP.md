# Staged implementation and approval gates

**Current checkpoint · Session 6 Neutral release qualification.** The owner controls fresh contexts, model choice, approval, PR publication and merge. For every later session begin from the previous reviewed and merged work, read AGENTS.md, these documents and the latest handoff, record actual model/effort and consumed budget, and end with one PR-ready review and an explicit stop. Major scope or budget changes go to the owner. The owner approved this roadmap as the initial development direction. Qualification requires measured results.

| Session | Dependency | Deliverable and decision |
| --- | --- | --- |
| 1 · Astra High | Charter and repository | Inspect both pandas, nine named reference engines and exactly three additions. Pin sources, distinguish reproduced records from upstream reports, define architecture, bot contract, testing, budgets and stop conditions. Owner approved the direction and reserved Session 2 for a fresh context after PR review and merge. |
| 2 · Sol High | Approved plan and merged S1 | Runnable original portable neutral baseline, rule oracle and harness. Freeze version 0 with binary/position signatures. |
| 3 · Astra High | Frozen baseline and reliable paired runner | Verify search improvements, evaluation and full protocol incl. 960, real ponder and MultiPV. Freeze measured improvement or report missed gate. |
| 4 · Sol High | Qualified single-thread neutral candidate | Bounded optimization and profiling. Freeze strongest validated neutral release candidate and publish a local benchmark report. |
| 4B · Sol High | Merged Session 4 and separate owner approval | Bounded conventional search and handcrafted evaluation, direct comparisons with frozen Session 4 and both pandas, calibrated independent-opponent ladder, qualification and a new Neutral freeze. |
| 4C · Sol High | Merged Session 4B and separate owner approval | Test handcrafted evaluation and exact-work efficiency, requalify Neutral against 4B, both pandas and independent opponents, and end at a separate decision checkpoint. |
| 5 · Astra High | Frozen neutral, reserved style probes and match budget | Select or defer Zen and adaptive clock policy. Compare nondominated choices if evidence is mixed. |
| 5B · Sol High | Merged Session 5 and separate owner approval | Test original handcrafted positional preferences with independent natural and enriched probes, then qualify strength only for surviving candidates. |
| 5C · Sol High | Merged Session 5B and separate owner approval | Establish independent multi-reply position evidence, test original root policies, and qualify only a candidate with directional behavior and tactical safety. |
| 6 · Sol High | Frozen candidates, qualification hosts and owner decisions | Held-out tournament report, reproducible builds, safe bot dry run, deployment/rollback material and release decision. |
| 6B · Sol High | Merged Session 6 and publication authorization | Version-only rebuild, verification, packaging, hosted CI and GitHub publication. |

## 2 · Build the reference engine

1. Pin build/toolchain and test inputs. Establish CMake Debug/Release and sanitizer configurations, 1T CLI smoke and an offline fastchess manifest. Verify both historical opponent hashes, freeze external opponents after calibration and reserve test families **before** optimizing.
2. Implement square/piece/move types, bitboards, attack oracle, FEN, apply/undo, hashes, irreversible state and standard/960 castling. Cross-check startpos depth 5 = 4,865,609 and canonical Kiwipete depth 4 = 4,085,603, plus individual divides; store exact FEN and first failing branch. Differential legal sets on ≥10,000 seeded legal positions including all 960 starts. For each 960 start compare perft depth 2 with independent oracle, plus deeper specially cleared castling fixtures. Round-trip board, rights, counters, keys, evaluation and history after all undos. Cover intended-move draw claims, mate at halfmove 150 and pinned EP keys.
3. Build asynchronous controller, generation-scoped search, stop/join, ponder-hit transition and serialized output. Test held terminal search and repeated start/stop now. Implement iterative PVS, qsearch, TT, staged move access, basic ordering and tapered material/PSQT. Implement bounds and monotonic time limits with deterministic fallback. Validate PVS/TT vs plain shallow minimax/alpha-beta on a small nonselective corpus, including forced mates and repetition contexts. Reject cancellation as a completed score.
4. **Exit evidence.** All correctness checks pass, clean ASan/UBSan and supported TSan smoke, no malformed output or illegal move, two reproducible clean builds, cold fixed-node suite repeats exactly. Play ≥16 color pairs vs each panda, independent pilot anchors and at least one local python-chess game. Publish baseline manifest, perft counts, PGNs and timings. A weak result is acceptable here. Budget in [Benchmarking](BENCHMARKING.md).

Reference Kiwipete FEN is `r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1`. Perft counts leaf paths and deliberately bypasses draw adjudication. [Perft reference positions](https://chessprogramming.org/Perft_Results)

## 3 · Advance search and evaluation

1. Tune move ordering before reducing moves. Establish SEE oracle on defended, pinned and promotion exchanges. Trial capture/quiet history and staged qsearch before adding bounded continuation history or killers. Add aspiration with safe widening and counters for re-search rate.
2. Trial LMR alone with verification, then null move with endgame protections, then individually justified futility/extension changes. Register each hypothesis and antagonist positions (zugzwang, quiet defenses, sacrifices, perpetual, underpromotion). Monitor effective branching, cutoffs by move index, failed reductions and tactical misses.
3. Add neutral pawn structure, mobility, phase-aware king safety/activity in isolated trials. Keep the rebuild evaluator. NNUE needs a separately approved experiment with matching format, offline rights/provenance, score parity and a realistic CPU budget. Stop tuning an unresponsive term.
4. Complete required UCI functions and options, genuine MultiPV, Chess960 and ponder on real pipes. Qualify working optional Threads with actual cooperative work, board/TT isolation and cancellation tests before advertising; S6 requalifies scaling and contention. Exercise local wrapper at this stage, retain exact transcript.
5. **Exit evidence.** Pass [protocol matrix](UCI.md), differential/sanitizer and forced-line suites with zero new correctness failures. Confirm a timed gain versus frozen S2 (predeclared SPRT or lower fixed-N interval above even), separate fixed-node and slower-clock checks. Report both pandas individually. If inconclusive, retain prior validated state and identify the failing gate at review.

**Session 3 checkpoint, 3 December 2026.** Protocol implementation and
local wrapper qualification reached the checkpoint. The three consecutive
timed confirmations missed promotion. The selected engine at `618291c`
keeps v0 search and evaluation. The confirmed-strength exit criterion
remains open. Session 4 requires owner review, merge and explicit
authorization in a fresh context. See the [handoff](HANDOFF.md) and
[trial results](EXPERIMENTS.md#session-3-promotion-decision).

## 4 · Maximize neutral strength under a cap

1. Profile fixed-depth and timed workloads on M2 with CPU sampling and allocation/peak RSS, include qsearch, legality, attack computation, TT behavior and search time consumed by evaluation. Queue at most five opportunities, each with measured hotspot or observed error, expected activation, complexity and estimated test cost. Prioritize tactical generation and search ordering before micro-tuning margins.
2. For each trial freeze parent, apply one change, run cheap correctness and deterministic gates, complete screen then independent promotion test. Exact work-preserving speed changes must maintain legal order, scores and node signatures and improve representative timings; test equal-clock games before claiming strength. Register reverted and inconclusive candidates. Cross-check slower control and external opponents for retained changes.
3. **Exit evidence.** Enforce budgets/three-trial plateau, freeze best validated Neutral binary/config and produce benchmark report with full attempt count, intervals and resource ledger. Quantify whether the leads over **both** predecessors are established. Report transfer to Pi only if measured there.

**Session 4 checkpoint, 4 December 2026.** Quiet history, guarded LMR,
tapered pawn structure and guarded null move each passed promotion.
The final freeze also includes the work-preserving quiescence change.
Direct timed results favor the selected engine over both frozen controls
and both pandas, including a slower Pandatran check. King shelter
reached its sequential cap without promotion. The three-miss trigger
did not fire. The planned ranked queue is complete. Preserve the Session
6 holdout and wait for owner approval before Session 5.
[Session 4 handoff](https://github.com/philyawj/Pandamizu/blob/1fa8a63aed6faf4693d46d84d4612bb4f48fb925/docs/HANDOFF.md) · [Match manifest](../benchmarks/session-4-manifest.json)

## 4B · Extend competitive neutral strength

Use Session 4 as the immutable primary control and preserve the panda lead
as a regression criterion. Continue staged, independently confirmed
handcrafted development within 3,200 game starts, 48 CPU-hours and 32
active host-hours. Preserve the separate Session 6 opening reserve.
Calibrate stronger external rungs and report equal-clock, slower-clock,
fixed-node and Chess960 transfer separately. Use original code and end at
the 4B PR review. See [Benchmarking](BENCHMARKING.md#session-4b-competitive-development).

A further neutral strength session is optional and needs separate owner
authorization after review. The owner may choose additional handcrafted
development, a separately scoped neural-evaluation study, or Session 5.
The existing Zen strength, style and clock gates and the Session 6
qualification requirements continue to apply.

## 4C · Improve handcrafted evaluation and reduce search cost

Use frozen Session 4B as the primary control. Test attack-weighted
king pressure, reduce the cost of mobility, and evaluate a short
queue of other justified positional and search changes. Require exact
scores and fixed search work for speed-only changes. Retain the prior
screen and independent timed promotion gates for playing changes.
Cap the session at 3,200 starts, 48 CPU-hours and 32 active host-hours.
Preserve the Session 6 reserve. Freeze a Neutral candidate for review
with direct, Panda, external, fixed-work, slower-clock and Chess960
evidence. Any 4D work or the start of Session 5 requires a separate
owner decision. [Session 4C benchmark design](BENCHMARKING.md#session-4c-competitive-development)

**Session 4C checkpoint, 6 December 2026.** The comparable Neutral
build keeps 4B search and evaluation and retains a verified
sliding-attack speed improvement. King pressure and the minor-piece
package reached their caps. Continuation ordering reached the lower
boundary, ending ranked trials at three misses. Both Panda regression
lanes passed. The direct 4B playing-strength interval includes even,
and matched external differences failed to replicate. This freeze is
ready to serve as the Neutral control for Session 5 after review.
[Handoff](HANDOFF.md) · [Match manifest](../benchmarks/session-4c-manifest.json)

## 5 · Select personality and clock policy

1. Use the latest approved Neutral freeze as control, then freeze the referee, matched game schedule and probe labels. Run opportunity/activation analysis, then compare neutral, neutral with extra root work, and Zen shortlist selection. Preserve a deterministic mode selector. Report paired tactical and endgame regressions immediately.
2. Compare simple clock to instability-aware soft stops at identical hard limits. Inspect saved/lost iteration completions, forced-move time, time usage under unstable PV, critical-position outcomes, low-clock excursions and forfeits. Trial ponder on/off separately at equal wall clocks; report extra CPU and hit rates. Never spend the opponent’s clock in the non-ponder strength lane.
3. **Exit evidence.** Meet the primary style and noninferiority criteria in [Personality](PERSONALITY.md), quantify conversion, defense and draw behavior, show no new mandatory tactical failures. Pass zero flags/crashes in clock safety sample, report sample size and p99/max latency. Include both predecessors. Otherwise present the measured frontier and keep the decision open.

## 6 · Qualify hardware, client and release candidate

1. Profile real M2, Pi 4 and Pi 5 when available, plus portable x86-64 build/smoke. Compare portable vs optimized attacks/eval with identical inputs, 1T vs 2T, default hash vs small and larger tested settings. Check idle vs loaded, warm vs sustained clocks, throttling, peak RSS and p99 stop latency. Cross-build evidence and hardware execution occupy separate rows. If only one Pi is available, identify exactly which production configuration qualified.
2. Run full [UCI and wrapper matrix](UCI.md) through the actual pinned client offline, including long games, ponder hit/miss, both variants, repeated restarts and persistent processes. Minimum 2 h sustained local soak on intended deployment host with search/idle transitions; sample RSS once per minute after warmup, require no continuing growth (>5 MiB final vs first comparable idle sample triggers investigation), no orphan processes, illegal moves, hangs or protocol errors. Test all six specified real clocks with at least one color pair per clock; fill coverage of on/off and load using replay and accelerated clock tests too. Document any budget-limited cells.
3. Run four frozen held-out panda match cells, independent controls and slower-clock transfer within budget. Freeze results even if a superiority or style gate fails. Report uncertainty separately by mode, opponent and hardware. Do not retune on these openings.
4. Deliver binaries/checksums and rebuild instructions on the available toolchains, README, attribution and the MIT license for original code, changelog, compatibility matrix, token-free config, deployment and rollback guide. Offline rollback rehearsal replaces candidate with known-good binary/config and replays a game. Shared profile 1T/32 MiB/ponder off, dedicated profile still opt-in. Owner authorizes any eventual publication/deployment.
5. **Exit decision.** Verified legal/protocol/sanitizer performance, explicit qualification or limitation for each platform, no unexplained flags, complete game and style report, matching artifact identities. Unmet strength, native hardware or safety criteria appear as unresolved items; no release or deployment claim is implied by producing a build.

**Owner revision for v1.0.** Items 3 and 5 originally required a qualified
style and four primary cells. The owner deferred Zen after the Session
5–5C development results and authorized two Neutral cells against the
same frozen predecessors. Each cell uses 192 independently selected
color-reversed pairs at 10+0.1. The family level is 95%, using two-sided
97.5% intervals per cell. Each cell still needs ≥55% score, a lower
endpoint above 50% and zero unexplained engine faults. Report 98.75%
and descriptive 95% intervals as well. The style and noninferiority
gates remain historical criteria for any future experimental profile.
[Owner decision](../PROMPTS.md#session-6--final-optimization-qualification-and-v10)

## Session 5 checkpoint

Zen's first root verifier and the four-cell clock pilot are implemented
and measured. The zero-activation development stop fired. The final
probe contained a single verified opportunity and zero substitutions.
The strongest qualified engine remains the 4C Neutral freeze with
Fixed time management. Adaptive redistributed clock time as intended
on the fixed-position pilot; its playing-strength case remains open.
The personality and direct noninferiority gates remain open. Owner
review determines whether to authorize a new independent personality
experiment, change the acceptance target, or qualify Neutral alone.

## Session 5B checkpoint

The owner authorized original in-tree handcrafted personality
evaluation and separate development resources. Neutral remains the
competitive control. The Session 5 narrow verifier and Adaptive
experiment remain reproducible. The Session 5B criteria distinguish
activation, direction on independently verified alternatives, safety and
direct strength. Review the [handoff](HANDOFF.md) before deciding
whether to pursue further personality development or to qualify Neutral
in Session 6. The Session 6 holdout remains reserved.

## Session 5C checkpoint

The two original root experiments changed decisions, while
independent direction and playing safety stayed below the promotion
criteria. Keep both opt-in configurations and the repaired reference
corpus for research. Neither experiment entered match qualification.
Frozen Session 4C Neutral/Fixed is the competitive profile ready
for a separately approved Session 6. If Zen remains a release
requirement, the next evidence priority is a multi-referee,
chess-annotated trajectory study with a staged baseline and an
independent prospective sample. See the [Session 5C handoff](HANDOFF.md).

## Session 6B · finalize and publish v1.0

The initial engine-development project has concluded. The release uses
frozen Session 4C Neutral and Fixed time management. Session 6 qualified
RC1 on the M2 and established held-out superiority over both predecessor
engines under the registered conditions. Session 6B gates publication on
matching source and fixed work, focused functional and sanitizer checks,
reproducible packages, hosted CI and asset verification. Zen, Adaptive,
NNUE and further competitive development are deferred.
[Session 6B authorization](../PROMPTS.md#session-6b--final-release-and-publication) ·
[Release verification](RELEASE.md)

Native Pi 4 and Pi 5 qualification and live OneZenPanda deployment
are separate, owner-authorized milestones. Qualify the exact artifact
and intended configuration before deployment. Rehearse rollback and
validate the pinned client offline before an approved live test.
[Deployment guide](DEPLOYMENT.md)
