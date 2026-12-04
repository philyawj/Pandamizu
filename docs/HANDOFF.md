# Session 3 handoff · advanced search, evaluation and UCI

Session 3 used the owner-specified GPT-6.2-Astra at High reasoning effort
on `development/session-3`, branched from merged main `691b471`. The
[original prompt](../PROMPTS.md), [Session 2 handoff](https://github.com/philyawj/Pandamizu/blob/691b471/docs/HANDOFF.md)
and [Session 2 manifest](../benchmarks/neutral-v0-manifest.json) preserve
the approved starting state.

## Frozen control and measurement conditions

Neutral v0 source `60db7c72ab0b7e6e4fbed488d9d8309493f47d92` rebuilt
byte-for-byte on the Mac14,2 M2 using AppleClang 21.0.0, CMake 3.30.2,
Release C++20, macOS SDK 27.0 and deployment target 26.6. Its executable
SHA-256 is `58e4e3da1f15868923a9b45160a33a05d9ee52b1bb14ff8f031078e118d31c41`.
Both cold 32-position benchmarks reproduced the committed signature
`8e4ad5978a87740264a6a8570781832c9b98cedae3819a47daaadcd3f28bda52`
and 1,672,587 completed-iteration nodes. The historical panda, anchor and
runner binaries, opening schedules and baseline PGNs matched their pins.

Single-thread strength lanes ran serially with equal clocks, 32 MiB where
supported, pondering off, a 75 ms Pandamizu reserve and zero referee
grace. Screens used 32 pairs at 5+0.05 and confirmations used 60 fresh
pairs at 10+0.1. Both clocks are seconds plus increment in seconds.
The predeclared promotion criterion required the lower paired 95% limit
to exceed 50%. The [experiment register](EXPERIMENTS.md#s3-h1--quiet-cutoff-history)
records the controls, interrupted games and independent replays.

## Source and protocol work

The branch history preserves quiet history (`f3cbccf`), legal SEE and
capture staging (`faeca7e`), aspiration (`864d7c0`), guarded LMR
(`366f3fb`), guarded null probes (`26deaa0`) and tapered passed pawns
(`49ec3e4`). All are original C++ implementations. The NNUE investigation
ended at the research and licensing assessment. Zen remains a later
owner-gated experiment.

MultiPV returns up to 32 distinct legal root lines ranked at the same
completed depth. Threads supports 1 or 2, default 1. Two search workers
share a total node budget, a cancellation/ponder clock and disjoint
ranges of one hash allocation. At Hash=32 the tested 1T/2T peak RSS
was 35,684,352/36,241,408 bytes. In five alternating batches, two threads
sped up four-line depth-five analysis across eight standard/960 positions
by 1.67×, with matching ranked scores. One second of single-PV startpos
search reached depth eight at 1T and seven at 2T. Two-thread match strength
and Raspberry Pi throughput remain unmeasured.

The wrapper fixture calls the pinned production `create_engine` and
`play_move` paths with synthetic games and a local submission stub.
It exercises standard/960, first-move handling, actual ponderhit and miss,
transport failure, reconnection and shutdown. Configuration and dependency
pins are in [UCI](UCI.md#session-3-analysis-and-wrapper-tests).

## Selection and remaining strength gate

The third unsuccessful confirmation triggered the approved stopping rule.
The selected engine source is `618291c696e5ff5aebcce30db2c8bdcabf851072`.
Its M2 executable at `.local/session3/neutral-protocol` has SHA-256
`26515a99c2d7100ae7309e12661dbed121b3fece112c50bb43885047a0655396`.
The main checkout's cleanly linked Release binary matched the qualified
copy. Cold 1T search reproduces v0. The best direct timed candidate, quiet
history, scored 56/25/39 against v0, +49.6 Elo with a paired interval of
−2.9 to +104.4. The exit requirement for a confirmed timed gain remains open.
Guarded reductions and the passed-pawn prototype have no match-strength
estimate. Further strength trials require the owner's next-session decision.

The portable source is `b0887fe765592f0a1880786349ac28ca24ace44b`.
The first hosted macOS build found that its libc++ lacked `std::jthread`.
A scoped join using `std::thread` on those libraries fixed the dependency.
The M2 Release build from this source still matches the match binary
byte-for-byte. The source freeze above identifies the original match build.

## Selected engine comparisons

| Opponent and condition | Games | W/D/L | Score | Paired 95% interval |
| --- | ---: | ---: | ---: | --- |
| Frozen v0, 50,000 nodes per move | 24 | 10/4/10 | 50.00% | 10.79–89.21% |
| Frozen v0, 30+0.3 | 8 | 3/0/5 | 37.50% | 12.50–50.00% |
| Pandafish v1.0, 5+0.05 | 32 | 19/5/8 | 67.19% | 57.81–76.56% |
| Pandatran cp10, 5+0.05 | 32 | 9/2/21 | 31.25% | 18.75–42.19% |
| Stockfish 19 Skill 5, 5+0.05 | 24 | 4/7/13 | 31.25% | 22.92–39.58% |
| Arasan 26.1 Elo 2050, 5+0.05 | 24 | 18/3/3 | 81.25% | 70.83–91.67% |

At fixed nodes all 12 families split the points evenly. All 2,274
requests carried the cap. The distribution-free interval is wide with
12 pairs. The slower-clock check has only four pairs. The four external
pilots used frozen development openings. Pandamizu led Pandafish and
trailed Pandatran there. The held-out two-panda criterion remains open.
The [Session 3 manifest](../benchmarks/session-3-manifest.json) records
pair bins, relative Elo, within-family intervals, NPS, replay digests and
runner paths. All 144 secondary games replayed without engine faults.

## Reproduce the checkpoint

From the repository root, use an empty output directory and the frozen
wrapper checkout specified in [UCI](UCI.md#session-3-analysis-and-wrapper-tests).

```sh
candidate="$PWD/build/pandamizu"
oracle="$PWD/../lichess-bot/venv/bin/python"
out="$PWD/.local/replay-session3"
mkdir -p "$out"
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_DEPLOYMENT_TARGET=26.6
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
"$oracle" tests/differential.py "$candidate"
"$oracle" tests/bench.py "$candidate" "$out/bench"
cmp benchmarks/neutral-v0-signature.json "$out/bench/signature.json"
"$oracle" tests/protocol.py "$candidate" "$out/protocol"
"$oracle" tests/wrapper.py "$candidate" .local/session3/wrapper "$out/wrapper.log"
"$oracle" tests/clock_samples.py "$candidate" "$out/clock-sample"
for sanitizer in address,undefined thread; do
    dir="$out/build-$sanitizer"
    cmake -S . -B "$dir" -DCMAKE_BUILD_TYPE=RelWithDebInfo -DPANDAMIZU_SANITIZER="$sanitizer"
    cmake --build "$dir" --parallel 2
    ctest --test-dir "$dir" --output-on-failure
    "$oracle" tests/protocol.py "$dir/pandamizu" "$out/protocol-$sanitizer" --skip-game
done
```

The native release checked 13,893 legal move sets, all 960 start divides and
148 special divides. Standard startpos depth five and Kiwipete depth four
returned 4,865,609 and 4,085,603. Release, ASan/UBSan and TSan passed core
and 1,000-sequence pipe checks each. The forced knight promotion, shared
node limits, changing Hash/Threads, legal ranked MultiPV, and retained
ponder work at 1T and 2T are regression tests. The local python-chess game
ended in checkmate after 23 plies. The pinned wrapper transcript is
`.local/session3/selected-qa/wrapper.log`. The clock stress samples passed
all 144 requests across six clocks with 20 ms simulated transport. Minimum
observed time left was 44.7 ms. Active-search ping/stop p99 rounded to
0.06 ms both idle and with one CPU competitor. Full-length bot games at
those clocks and native Pi qualification remain later work.

## Resource ledger and owner decision

The match runners measured 4.7005 CPU-hours and 5.1558 wall-hours for 699
starts. Of these, 696 games counted in the analyses. The two host sleeps
account for the quarantined starts, including the unpaired draw. Add three
completed local protocol games and 22 synthetic wrapper fixture starts
(counting reconnections separately), for 724 local starts. The ledger
reserves a further 16 starts for hosted smoke runs and reruns, charging
740 of the approved 2,400. No final-reserve opening appeared in a match.

Builds, replay and earlier probes did not all have CPU timers. Budget
accounting charges 8 CPU-hours total, including a 3.2995-hour allowance
above the measured runners, and 7 active host-hours for the four working
windows, final checks and handoff. Those two charges are rounded allowances.
Idle gaps between resumptions are excluded. The ceilings were 36 CPU-hours
and 26 active host-hours. Two clamshell sleeps and the post-run shell error
are documented in the [experiment register](EXPERIMENTS.md).

Session 3 stops at [PR #3](https://github.com/philyawj/Pandamizu/pull/3).
The decision for the owner is whether to approve the protocol checkpoint
with the strength exit criterion open. If authorized after merge, Session 4
starts from the selected neutral engine. Quiet history has the strongest
direct estimate but would need an independently budgeted confirmation.
Guarded LMR reduced fixed-depth work and still lacks equal-time evidence.
The sealed reserve remains available for its intended final comparison.

Hosted Ubuntu 24.04 and macOS 15 Release checks and both macOS sanitizer
jobs passed on portable source `b0887fe`. The pinned wrapper ran on the
native M2. GitHub required workflow-write scope for the optional dedicated
wrapper job, so the checkpoint uses the existing hosted workflow. [CI run](https://github.com/philyawj/Pandamizu/actions/runs/47244785590)
