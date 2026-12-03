# Session 2 handoff · 2 December 2026

Session 2 used GPT-6.2-Sol at High reasoning effort, as specified at the start
of the fresh session. Session 1 used GPT-6.2-Astra at High and was approved
and merged at `b014c97a64b1c928a9585a2454a78d8ba97a7960`. The dedicated
development branch is `development/session-2`. The prompt is recorded
verbatim in [PROMPTS.md](../PROMPTS.md). Original engine code uses the
approved MIT license. The [Session 1 handoff at the merged checkpoint](https://github.com/philyawj/Pandamizu/blob/b014c97a64b1c928a9585a2454a78d8ba97a7960/docs/HANDOFF.md)
preserves the prior decisions, source pins and replay commands.

## Frozen reference

| Item | Verified identity or setting |
| --- | --- |
| Neutral v0 engine source | `60db7c72ab0b7e6e4fbed488d9d8309493f47d92` |
| Native Apple Silicon executable | `58e4e3da1f15868923a9b45160a33a05d9ee52b1bb14ff8f031078e118d31c41` SHA-256, `.local/session2/pandamizu-neutral-v0-stack-safe` |
| Cold 32-position search signature | `8e4ad5978a87740264a6a8570781832c9b98cedae3819a47daaadcd3f28bda52` SHA-256, [committed signature](../benchmarks/neutral-v0-signature.json) |
| Development host | MacBook Air Mac14,2, Apple M2, 4 performance and 4 efficiency cores, 16 GiB, macOS 26.6.2 build 25G83, arm64 |
| Reproduction toolchain | CMake 3.30.2, AppleClang 21.0.0 `clang-2100.3.34.2`, CLT macOS SDK 27.0, deployment target 26.6, Release `-O3 -DNDEBUG -std=c++20`, no native ISA override |
| Defaults | 1 thread, 32 MiB hash, 20 ms Move Overhead, Ponder false, standard chess and Neutral style |

The source provides standard/960 FEN and move generation, packed moves,
make/unmake, repetition history, incremental Zobrist and tapered evaluation,
iterative fail-soft PVS, tactical quiescence, clustered TT, monotonic limits
and an asynchronous UCI controller. It preserves the active search on
ponderhit. [Architecture](ARCHITECTURE.md) and [protocol](UCI.md) record the
interfaces, rule handling and supported options.

## Qualification commands and results

From repository root, with the pinned oracle environment:

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_DEPLOYMENT_TARGET=26.6
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
../lichess-bot/venv/bin/python tests/differential.py build/pandamizu
../lichess-bot/venv/bin/python tests/protocol.py build/pandamizu .local/session2/protocol-stack
../lichess-bot/venv/bin/python tests/bench.py build/pandamizu .local/session2/bench-stack
cmp benchmarks/neutral-v0-signature.json .local/session2/bench-stack/signature.json

cmake -S . -B build-asan -DCMAKE_BUILD_TYPE=Debug -DPANDAMIZU_SANITIZER=address,undefined
cmake --build build-asan --parallel 2
ctest --test-dir build-asan --output-on-failure
../lichess-bot/venv/bin/python tests/protocol.py build-asan/pandamizu .local/session2/asan-stack --skip-game

cmake -S . -B build-tsan -DCMAKE_BUILD_TYPE=RelWithDebInfo -DPANDAMIZU_SANITIZER=thread
cmake --build build-tsan --parallel 2
ctest --test-dir build-tsan --output-on-failure
../lichess-bot/venv/bin/python tests/protocol.py build-tsan/pandamizu .local/session2/tsan-stack --skip-game
```

- Start position depth 5 was 4,865,609 and Kiwipete depth 4 was 4,085,603.
  Both divides matched. python-chess 1.11.2 independently verified 13,893
  legal sets, all 960 start divides at depth 2 and 148 special divides at
  depth 3. The C++ suite exercised seeded playout/rewind with state rebuilds,
  EP/castling keys, checkmate precedence, claim floors, shallow alpha-beta
  equality, exact node cancellation and a simulated ponder clock.
- Two clean Release builds from a separate `git archive` source directory
  matched each other byte for byte and matched the frozen executable. The repeated cold 100k-node suite agreed on all 32
  bestmoves, completed depths, scores, node totals and PVs. Summed
  completed-iteration nodes were 1,672,587 across the suite. Search wall
  totals were 0.463 and 0.457 s. Median per-position completed-nodes per wall
  second measured 3.62 and 3.75 million, including pipe and unfinished
  iteration time.
- Raw UCI passed 1,000 randomized sequences with 507 explicit stops,
  including overlapping go commands, EOF and closed output. Release ping
  p99/max was 1.76/16.29 ms and stop p99/max 0.85/6.15 ms with the
  other local checks active. A live
  ponderhit kept increasing cumulative depth and nodes. The separate
  [python-chess game](../benchmarks/neutral-v0-local.pgn) ended in checkmate
  after 23 legal plies. ASan/UBSan and TSan both passed CTest and the
  1,000-sequence protocol smoke. Idle and finite parked pondering each used
  less than 0.02 cumulative CPU seconds by the macOS time tool's precision
  during 10 seconds of wall.
- Native peak RSS was 35,667,968 bytes (34.02 MiB) on a default-hash timed
  search. The 32-to-128 MiB resize case reached 169,902,080 bytes (162.03 MiB)
  peak RSS despite freeing the original TT first. The 64 MiB HCE match
  envelope applies to the 32 MiB profile. Larger hash needs more headroom.

## Equal-clock panda pilots

The final candidate ran at 5+0.05, 1T, 32 MiB, ponder off and a 75 ms engine
reserve. Both opponents used their frozen engines and default fixed memory
profiles. The referee used zero grace, reversed colors on each paired start,
fresh processes, one concurrent game and no score/move-count adjudication.
The M2 was sampled on battery during the matches, with no thermal warning
reported. The initial 20 ms reserve incurred a time loss, so keep that run
separate from the completed 75 ms profile.

| Opponent | Pairs | W/D/L | Score | Paired 95% interval | Verified plies | Game p50/p90 |
| --- | ---: | --- | ---: | --- | ---: | --- |
| Pandafish v1.0 | 16 | 20/8/4 | 75.00% | 64.06–84.38% | 3,972 | 15/22 s |
| Pandatran cp10 | 16 | 9/6/17 | 37.50% | 23.44–50.00% | 4,076 | 14.5/21 s |

All 64 final games replayed independently with zero forfeits, illegal moves
or crashes. Pandamizu had median reported depth 7 in both lanes and median
reported NPS of 7.07 and 7.03 million respectively. Both predecessor lanes
reported median depth 6. Search definitions differ between engines.
Pandamizu led the Pandafish pilot and Pandatran led its pilot. The same
development starts were used across both correctness revisions. The
held-out strength gate remains open. The [manifest](../benchmarks/neutral-v0-manifest.json)
identifies the binaries, schedules and saved artifacts. See the
[benchmark commands](BENCHMARKING.md#session-2-frozen-pilot-reproduction)
and [experiment register](EXPERIMENTS.md#s2-freeze--neutral-v0-2-december-2026).

## Independent anchors and budget

The fixed-nodes signature stayed identical through the worker stack correction.
The Stockfish calibration on the earlier search-equivalent build remains the
selected Stockfish profile. The adjusted Arasan calibration used the final
binary.

| Anchor profile | Pairs | W/D/L | Score | Paired 95% interval | Decision |
| --- | ---: | --- | ---: | --- | --- |
| Sacrifice v0.2.0 with Tal evaluation | 12 | 17/5/2 | 81.25% | 72.92–89.58% | Weak for the calibration band |
| Stockfish 19 Skill 5 | 12 | 5/10/9 | 41.67% | 31.25–54.17% | Selected |
| Arasan v26.1 Elo 2250 | 12 | 1/1/22 | 6.25% | 0.00–14.58% | Strong for the calibration band |
| Arasan v26.1 Elo 2050 | 12 | 13/1/10 | 56.25% | 45.83–66.67% | Selected |

The 96 anchor games replayed legally with zero forfeits or crashes. Stockfish
and the selected Arasan profile peaked at 394.3 and 65.5 MiB respectively
in the external memory lane. The combined benchmark runners consumed
0.843 CPU-hours and 0.936 wall-hours. The elapsed development and test
window was about 1 hour 11 minutes, including builds and checks outside
runner accounting. The game ceiling charged 241 starts, including four
python-chess games, the preflight interruptions and both full panda runs.
Fifteen game slots were unused. One match ran at a time. No promotion or
final-reserve families were played. See the [match manifest](../benchmarks/neutral-v0-manifest.json).

## Open work after review

Begin Session 3 only in a fresh context after review, merge and explicit
owner approval. Rebuild and verify Neutral v0 before staged search trials.
Keep each candidate independently testable. Track new protocol and timed
failure modes alongside Elo. The first Session 3 priorities are SEE and
history-based ordering, aspiration windows and guarded reductions. Confirm
the external anchor choices before promotion trials and preserve unused
opening reserves. Genuine MultiPV, helper threads and the actual pinned
lichess-bot wrapper fixture remain Session 3 work. Zen and production
qualification follow their separate stages.

Apple Clang was tested natively. The installed Homebrew GCC 14.1 initially
failed in its own fixed system headers, including for a standalone
`#include <string>` probe. A separate GCC build bypassed those fixed headers
with `-nostdinc` and explicit GCC/libstdc++/SDK include paths. CTest passed
and its 32-position signature matched Apple Clang. GCC emitted an
optional-value warning in the offline oracle entry point. The depth value
is guarded by successful parse before use. The local build output and flags are in
`.local/session2/gcc-stack.txt` and `.local/session2/gcc-flags.txt`.

Linux/Pi native execution and production wrapper/deployment have no local
qualification evidence here. The workflow adds Linux and macOS CI for the
committed suites.

## Session 3 working record · December 3

Session 3 runs on development/session-3 from merged main 691b471, under
the requested GPT-6.2-Astra High configuration. A fresh Release build
reproduced both v0 hashes shown above. The repeated 32-position benchmark
reported 1,672,587 completed nodes in each pass. Both predecessor binaries,
fastchess, all S2 opening schedules and the recorded panda/anchor PGNs
matched their manifest digests. External Arasan's executable, weights and
config and the Stockfish 19 executable matched their calibrated pins.

The experiment register contains the H1 sleep incident and recovery.
The complete screening PGN is .local/session3/h1-combined.pgn, and the
audited result is .local/session3/h1-audit.json. Recover any interrupted
later lane from its events, completed opening pairs and exact argv before
starting replacements. The reserved final families have no match games.
Candidate commits preserve isolated history, static exchange ordering,
aspiration, guarded LMR, null move and passed-pawn prototypes. Candidate
implementation is separate from the decision to promote it. Inspect the
closing disposition before selecting a default binary.

At faeca7e the differential suite passed 13,893 legal positions, 960 start
divides and 148 special divides. Release, ASan/UBSan and TSan passed the
core and pipe tests including MultiPV and parallel stop. The pinned wrapper
ran both variants offline. Expanded protocol tests also exercised a forced
knight underpromotion, exact shared node budgets and transport recovery.
