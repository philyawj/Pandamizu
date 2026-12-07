# Session 6B handoff · Pandamizu v1.0

Session 6B used GPT-6.2-Sol at High on `development/session-6b`
from merged main `930e2c2140688f06308827c67b48808e9efdecc9`.
The owner authorized merging and publishing after the release gates
passed. The build input commit is
`7ac60735ae320a366b48d4ee8f89bdd44b56d3b6`. The final Git tag identifies
the approved release source, and GitHub preserves the checks for the
PR and merged source.
[Exact owner prompt](../PROMPTS.md#session-6b--final-release-and-publication) ·
[Release source and assets](https://github.com/philyawj/Pandamizu/releases/tag/v1.0) ·
[Final checks and manifest](RELEASE.md#artifact-manifest)

## Source and artifact verification

Verified the RC1 Git tree, three executable digests, 4C executable,
32-position reference signatures, frozen schedule, recovered Pandafish
PGN, match logs and qualification-file hashes against the Session 6
ledger. All figures in the release notes are from that ledger. The
original RC1 qualified source is `49546cfe8dd2a27d693b3b059c94afd940f39202`
and frozen 4C is `02a206b81d8e11ca99d387a11b819de8dca05c04`.

The executable build changes only the CMake version definition passed
to the UCI translation unit. The whole `src` tree matches RC1, the
position/search sources and native core objects match both RC1 and 4C,
and the handshake matches RC1 after removing its suffix. Two clean
AppleClang builds and two independent Zig builds per Linux target
reproduced. Both Linux files are static baseline ELFs, with the final
UCI name present in each. The native packaged executable also passed the
local handshake. The two packaging passes reproduced each archive.
All archive members, modes and bytes were checked against the inputs.
`gzip -t` and `shasum -a 256 -c SHA256SUMS` passed.
[Build and package digests](RELEASE.md#artifact-manifest)

## Focused native checks

Run from the repository root with the pinned test dependencies and
wrapper checkout. These are the commands used for the final M2 suite.

```sh
out=.local/session6b
py=../lichess-bot/venv/bin/python
bin="$out/macos-a/pandamizu"
rc=.local/session6/artifacts/pandamizu-v1.0-rc1-macos-arm64
control=.local/session6/control-build/pandamizu
ctest --test-dir "$out/macos-a" --output-on-failure
"$py" tests/differential.py "$bin"
"$py" tests/protocol.py "$bin" "$out/protocol"
"$py" tests/bench.py "$bin" "$out/bench-final"
"$py" tests/bench.py "$rc" "$out/bench-rc1"
"$py" tests/bench.py "$control" "$out/bench-frozen-4c"
"$py" benchmarks/session-6/regressions.py "$control" "$bin"
"$py" tests/wrapper.py "$bin" .local/session3/wrapper "$out/wrapper-wire.log"
"$py" benchmarks/session-6/wrapper_games.py "$bin" .local/session3/wrapper   examples/lichess-bot.yml "$out/wrapper-games" --cycles 1
```

Core tests passed. Differential legality covered 13,893 legal sets,
all 960 Chess960 start divides and 148 special divides. Startpos at
depth five and Kiwipete at depth four returned 4,865,609 and 4,085,603.
The raw suite passed 1,000 randomized command sequences and 507
explicit stops, including genuine pondering and clean shutdown. The
regression suite reproduced 240 historical position decisions, all
15 mandatory tactical decisions, adverse and draw-rule fixtures and
16 MultiPV checks at one or two threads and Hash 1/32/64/128.

The final, RC1 and 4C each reproduced the 32-position cold signature
twice. A direct three-way replay also matched completed depth,
selective depth, nodes, score and PV in all 32 positions at depth six
and at a 300,000-node cap. Completed-node sums were 3,176,761 and
5,719,282. This supports applying RC1 qualification to the final
version-only rebuild. The original held-out matches used RC1.

The pinned lichess-bot fixture passed standard and Chess960
reconstruction, ponder hit and miss, reconnect and clean shutdown.
Two local full wrapper games replayed 211 legal plies. RelWithDebInfo
builds with `-DPANDAMIZU_SANITIZER=address,undefined` and
`-DPANDAMIZU_SANITIZER=thread` both passed `ctest` and
`tests/protocol.py --skip-game` with 1,000 sequences each. The
existing hosted workflow exercises portable source builds, correctness,
protocol, signature and both sanitizer jobs. The final UCI identity
was checked directly on the packaged native binary.

Session 6B ran zero competitive tournament starts and no strength
experiments. Computation was limited to clean builds, targeted replays,
three local test games, sanitizer runs and package checks. Build CPU
time was not separately metered. Local logs and final packages are in
`.local/session6b` and `.local/session6b/release-v1.0`. Historical
qualification artifacts remain at their Session 6 paths.

## Future milestones

Use Neutral, built-in Fixed, one thread, 32 MiB hash, 75 ms move overhead,
MultiPV=1, pondering off and one concurrent wrapper game. The macOS
release retains the qualified 26.6 deployment target. Linux architecture
claims are limited to the cross-build and ELF evidence, with hosted
x86-64 source-build coverage reported separately.

Native Raspberry Pi execution, clock and contention checks, RSS,
thermals and sustained reliability remain a separate qualification
milestone. OneZenPanda deployment and live games need separate owner
authorization after that qualification and a rollback rehearsal.
Further strength, Zen, Adaptive and NNUE work are deferred.
[Deployment and rollback](DEPLOYMENT.md)

# Session 6 handoff · Pandamizu v1.0-rc1

Pandamizu v1.0-rc1 cleared both independent predecessor strength gates.
Release and deployment readiness also depend on the technical and
platform results below. The candidate is Neutral with Fixed time
management. The owner deferred Zen for v1.0 after Sessions 5–5C.
[Exact owner prompt](../PROMPTS.md#session-6--final-optimization-qualification-and-v10) ·
[Session 5C handoff](https://github.com/philyawj/Pandamizu/blob/bccdb9277d0ffe5357f9d4a6d4186d414de27e57/docs/HANDOFF.md)

Session 6 used GPT-6.2-Sol at High on `development/session-6` from
merged main `bccdb9277d0ffe5357f9d4a6d4186d414de27e57`. The release
candidate source is `49546cfe8dd2a27d693b3b059c94afd940f39202`.
The native match binary SHA-256 is
`523b82a07a3028ca4d356e2f0e7d140223cf2c391cfc37e0a098c3b9732ae070`.
The macOS and two Linux artifacts, exact toolchains and checksums are
recorded in the [historical artifact manifest](RELEASE.md#historical-rc1-artifact-manifest) and
[`freeze.json`](../benchmarks/session-6/freeze.json).

## Competitive foundation and engineering

A fresh archive build of immutable Session 4C source
`02a206b81d8e11ca99d387a11b819de8dca05c04` reproduced the historical
M2 binary SHA-256 `7ce1498e11bb183277351e8deb41615a421c04129ca333c615d35e1ecb3119ca`.
The four position and search source files and the compiled M2 position
and search object files match the control. The candidate executable's
UCI name includes `v1.0-rc1`, and CMake identifies version 1.0.
The original Session 5–5C experiments remain at the historical source
pins. The production UCI options expose Neutral and the built-in Fixed
clock. [Architecture](ARCHITECTURE.md#v10-release-candidate)

The M2 100k-node cold signature still hashes to
`01fd460943a607a8777a5ff2fb1425a8ecdf3869121320df1842b252851ce125`.
All 32 positions also matched 4C in depth, complete work, score and PV
in five alternating batches at depth six and 300k requested nodes.
Completed-node sums were 3,176,761 and 5,719,282 respectively. The
respective native batch medians were 0.601 s and 1.676 s for RC1 against
0.598 s and 1.678 s for 4C. The small differences varied across batches.
The compact 4C sliding attacks were retained. Arm64 disassembly uses
`rev` and the baseline Linux x86-64 artifact uses `bswapq`.
The 48-game, 50k-node direct check against 4C reproduced all 24
color-reversed move sequences. It scored 19/10/19 at nonbinding 300+5
clocks. [Reproduction](BENCHMARKING.md#session-6--v10-release-qualification)

The two historical 4C development lanes scored 95.83% against Pandafish
v1.0 and 76.67% against Pandatran cp10. The Session 4, 4B and 4C ledgers
account for 6,932 completed tournament games without recorded engine
faults. The final holdout was sealed during those experiments.
[4C manifest](../benchmarks/session-4c-manifest.json)

## Held-out strength

Apple M2, frozen macOS artifact, 10+0.1, 1T, Hash=32 for Pandamizu,
75 ms engine overhead, Fixed, MultiPV=1, pondering off. Both predecessor
binaries use fixed hash settings. Pandatran is checkpoint 10 at
`be79ccd44fe89756647182ce1f85f72c1d5f5420`. Two simultaneous game slots
were qualified in a separate 4C identity pilot. Each lane had its own
192 four-ply families, reversed colors, zero grace, fresh engine
processes and no score or length adjudication.

| Opponent | W/D/L | Score | Paired 95% | Paired 97.5% | Paired 98.75% | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Pandafish v1.0 | 348/18/18 | 92.97% | 90.63–95.18% | 90.36–95.44% | 89.97–95.70% | Pass |
| Pandatran cp10 | 274/52/58 | 78.13% | 74.48–81.64% | 73.96–82.16% | 73.44–82.55% | Pass |

The simultaneous coverage target is 95% across the two comparisons.
Both 97.5% intervals clear 50%. Pair bins were `0/1/17/17/157` against
Pandafish and `4/6/45/44/93` against Pandatran. All 83,491 counted plies
replayed independently, with zero unexplained engine faults. The
candidate's smallest pre-increment margins in the audited games were
56 ms and 53 ms respectively. Peak sampled engine RSS across these
lanes was 35.33 MiB. The score estimates describe this schedule and
these execution conditions. [Frozen opening schedule](../benchmarks/session-6/schedule.json)

The first Pandafish run ended during a verified 917-second clamshell
sleep. The two timeout reports exceeded both active clocks by more than
906 seconds. All 73 complete pairs were retained. Both colors of the
partly finished pair and all untouched pairs were run on the original
schedule and conditions. The first 149 starts, including two aborted
games and one replaced finished game, are charged to Session 6.
[Recovery procedure](BENCHMARKING.md#session-6--v10-release-qualification)

## Transfer matches

| Opponent and condition | Games | W/D/L | Score | Paired 95% |
| --- | ---: | ---: | ---: | ---: |
| Pandatran cp10, standard 30+0.3 | 36 | 24/6/6 | 75.00% | 63.89–84.72% |
| Stockfish 19 Skill 7, standard 5+0.05 | 48 | 12/14/22 | 39.58% | 30.21–48.96% |
| Arasan 26.1, configured Elo 2200, standard 5+0.05 | 48 | 24/5/19 | 55.21% | 42.71–67.71% |
| Frozen 4C, standard 50,000 nodes | 48 | 19/10/19 | 50.00% | 22.28–77.72% |
| Stockfish 19 Skill 7, Chess960 10+0.1 | 48 | 10/16/22 | 37.50% | 26.04–48.96% |

Each lane had separate fresh starts and clean independent replay. The
50k comparison had identical pair scores and uses the conservative
bounded-mean interval. All 6,120 requests carried the node cap. The
two anchors use their historical serial python-chess time accounting.
Peak child RSS was 394.31 MiB for the Stockfish lane and 64.84 MiB for
the Arasan lane, within their declared 512 MiB envelope. These are
local head-to-head estimates at the pinned opponent settings.

The final Chess960 lane replayed 6,132 plies and 45 legal castles.
Stockfish Skill 7 may choose a legal move outside its displayed first
PV. The strict fastchess preflight interrupted both starts when this
occurred, before any result. Preserve that transcript and charge both
starts. The pinned Python referee completed the same frozen schedule
and validated the actual moves, clocks and terminal results. This lane
used the same clock for both sides with increment credited after moves.

## Correctness and client integration

The frozen M2 candidate passed Release and Debug core tests, combined
ASan/UBSan and TSan. The raw protocol suite passed 1,000 randomized
sequences per build. Differential replay covered 13,893 legal move
sets, every Chess960 start divide and 148 special divides. Startpos
depth five and Kiwipete depth four produced 4,865,609 and 4,085,603.
The 240 historical position decisions and all 15 mandatory tactical
decisions reproduced. The adverse fixture replay matched 4C at each
registered cap, including the better king defense in Chess960 and the
rook-ending defense. The rule suite covered perpetual and historical
repetition and draw resources, stalemate, the move-count rules,
last-move mate, underpromotions and an only legal defense. Sixteen
MultiPV checks matched at both thread counts and Hash 1/32/64/128,
spanning standard chess and Chess960.

With lichess-bot 2026.11.22.1 at
`a31b965a8eda79f3a8ec76b49ef9349fbf6c63bd`, the offline fixture verified
variant reconstruction, first-move allowance, ponder hits and misses,
transport loss, reconnect and clean shutdown. Four additional complete
standard and Chess960 wrapper games replayed 494 legal plies with four
clean process exits. Their wire logs recorded 185 hits and 57 ponder
cancellations. They exercised both thread counts and small/default hash.
[Protocol matrix](UCI.md) · [Token-free deployment example](../examples/lichess-bot.yml)

## Clock safety

One color-reversed pair per control against frozen 4C, with both
players using the full real clocks, 1T and Fixed management. The minimum
candidate margin is the referee's clock after charging the move and
before adding the increment. All 1,367 plies, including 684 by the
candidate, were legal and on time. There were zero flags or forfeits.

| Clock in seconds | Games | Candidate moves | Minimum candidate margin |
| --- | ---: | ---: | ---: |
| 60+0 | 2 | 61 | 7,412 ms |
| 60+1 | 2 | 163 | 75 ms |
| 180+0 | 2 | 61 | 31,837 ms |
| 180+2 | 2 | 115 | 75 ms |
| 600+5 | 2 | 203 | 75 ms |
| 1800+10 | 2 | 81 | 76 ms |

The isolated accelerated run returned 84/84 legal on-time moves per
condition at 10–500 ms remaining, with 4 or 20 ms injected transport.
This included an only-move fixture, ordinary searches and ponder hits.
Minimum charged margins were 3.15 ms nominal and 3.35 ms with one
runnable CPU competitor. Stop median/p99/max was 0.041/0.063/0.065 ms
nominal and 0.026/0.058/0.076 ms under contention. Each condition
tested 200 stops, including 100 active ponder cancellations. Among
timed requests with at least two reported PVs, 63 retained their root
move and 69 changed it. The UCI trace shows completed iterations and
leaves exact abandoned iteration counts unavailable.

## Native performance and release artifacts

The host was an Apple M2 MacBook Air with 16 GiB RAM, four performance
and four efficiency cores, and macOS 26.6.2. The clocks and profiling
ran under normal host load. The primary games used up to two active
searches. The isolated contention condition added one runnable CPU
competitor. The OS power tool recorded no thermal or performance warning
around profiling. Temperature and frequency telemetry required an
administrative sampler and remained unavailable.

At Hash=32 on native startpos, median reported throughput in the timed
probe was 4.66M NPS with one thread and 8.82M with two. One versus two
threads took 0.167 s versus 0.496 s at depth eight and 0.217 s versus
0.120 s for a million requested nodes. The searches use different work
when roots are split. Timed CPU utilization was approximately 100% and
197% of one core respectively. Idle and capped parked-ponder CPU stayed
below the 10 ms sampling resolution over ten seconds. The isolated
evaluator ran at a median 31.7 ns per evaluation on the mixed suite.
Both sliding-attack implementations matched the independent geometric
walk in 2,239,488 cases each, including the forced C++20 fallback.

| Threads | Hash | Initial / final idle RSS | Peak RSS through startup, resize and search |
| ---: | ---: | ---: | ---: |
| 1 | 8 MiB | 41.44 / 10.19 MiB | 42.02 MiB |
| 1 | 32 MiB | 33.42 / 34.19 MiB | 34.00 MiB |
| 1 | 64 MiB | 97.44 / 98.20 MiB | 98.02 MiB |
| 2 | 8 MiB | 41.44 / 42.66 MiB | 42.53 MiB |
| 2 | 32 MiB | 33.42 / 34.64 MiB | 34.52 MiB |
| 2 | 64 MiB | 97.44 / 98.70 MiB | 98.53 MiB |

The idle readings and single-child peak measurements come from separate
process runs. The initial composite profiler returned the helper `ps`
process's resource figure for some profiles. The peak column uses new
direct, single-child measurements. Runtime resizing starts from a 32 MiB
default table. The 64 MiB trial exceeded the shared 64 MiB RSS envelope.
Use Hash=32 for the shared profile.

The two native AppleClang builds reproduced, and the two Linux artifacts
matched new rebuilds with fresh Zig caches. ELF inspection found baseline
AArch64 and x86-64 files without a dynamic loader. The checked Linux
artifacts were cross-compiled. The PR's hosted Ubuntu x86-64 and macOS
source builds passed core, differential, protocol and signature checks.
Both hosted sanitizer jobs passed. Native Pi 4, Pi 5 and deployment-host
thermal and sustained qualification require an authorized machine.
[Platform compatibility and runtime notices](RELEASE.md#platform-compatibility) ·
[Hosted checks](https://github.com/philyawj/Pandamizu/actions/runs/47873019777)

The offline rollback restored the byte-reproduced 4C binary and a saved
configuration in a scratch directory. The restored UCI identity and
checksum matched. Standard and Chess960 games completed through the
pinned wrapper, with 211 legally replayed plies. The test used local
transport fixtures and the artifact handoff includes deployment and
rollback commands. [Deployment and rollback](DEPLOYMENT.md)

## Sustained reliability and budget

The M2 soak ran for 7,200.03 active seconds after warmup with 120
roughly minute-spaced RSS samples. It completed 26 games, 13 of them
Chess960, 2,639 independently replayed legal plies, 387 search
cancellations and 130 process starts with clean exits. The minimum
game clock margin was 48.86 ms. Median/p99/maximum cancellation plus
ready-barrier latency was 0.54/1.15/1.84 ms. The sustained process
went from 33.91 to 35.06 MiB at comparable idle points, a 1.16 MiB
increase. Peak sampled engine RSS was 42.63 MiB. There were no
orphan processes, crashes, hangs, protocol errors, flags or continuing
RSS growth above the threshold.

Total charged resources are **1,062 starts, 14.35 CPU-hours and 8.87
active host-hours**. The remaining budget is 1,338 starts, 49.65
CPU-hours and 41.13 active host-hours. The ledger includes referee and
opponent CPU, the two infrastructure-aborted Chess960 starts, all
Pandafish recovery starts, full integration fixtures, native QA and
the soak. The early builds and shorter checks use a conservative
0.50 CPU-hour and 0.30 host-hour estimate. The accounting separates
system sleep from active test time. [Machine-readable results](../benchmarks/session-6/results.json)

Run the source, protocol, wrapper and lane commands from [release
reproduction](https://github.com/philyawj/Pandamizu/blob/930e2c2140688f06308827c67b48808e9efdecc9/docs/RELEASE.md#rebuild-from-frozen-source), the [UCI test
matrix](UCI.md), and the [Session 6 benchmark procedure](BENCHMARKING.md#session-6--v10-release-qualification).
Bulk evidence is under `.local/session6`, with RC payloads and notices
under `artifacts`, strict referee traces in their lane directories and
the initial closed-lid event preserved under `recovery-fish`. The
original 4C artifacts remain in `.local/session4c`.

## Release checkpoint

1. **Competitive strength against both predecessors.** Established on
   both independent 192-pair 10+0.1 standard-chess schedules.
2. **Session 4C playing behavior.** Preserved in source and compiled
   core objects, fixed-work replays and the 24 direct fixed-node pairs.
3. **Technical stability.** Passed the M2 rule, protocol, sanitizer,
   wrapper, clock and local soak gates. The two observed referee
   interruptions have documented infrastructure explanations.
4. **Hardware coverage.** Apple M2 is natively qualified under the
   documented tests. Hosted Linux x86-64 passed the source-build
   functional checks. The Linux ARM64 and x86-64 static binaries have
   reproducible cross-build and ELF inspection evidence.
5. **Raspberry Pi deployment.** Outstanding. The intended Pi needs
   native artifact execution, thermals, contention and clock checks,
   and its own two-hour soak in an authorized test slot.
6. **v1.0 release.** RC1 is ready for owner review and release approval
   within the measured M2 scope. Label the Linux artifacts with their
   actual qualification coverage.
7. **Before publication or deployment.** Review and approve the PR.
   After separate owner approval, rebuild the final UCI identity and
   checksum, repeat the fixed-work and protocol checks, and approve
   the release publication. Complete the native Pi checkpoint and
   obtain separate deployment approval before starting OneZenPanda.

Recommended production configuration is Neutral, Fixed, one thread,
32 MiB hash, 75 ms overhead, MultiPV=1, pondering off and one concurrent
wrapper game. Native Pi resource profiling is the next practical
engineering checkpoint. Future strength or personality work can use
the preserved evidence and a separately approved development schedule.
