# Session 4 handoff · neutral strength

Session 4 used owner-specified GPT-6.2-Sol at High reasoning effort.
The dedicated branch `development/session-4` began at `1b65d59` after
the owner approved the Session 3 protocol checkpoint. The
[exact starting prompt](../PROMPTS.md#session-4--neutral-strength-maximization)
and [Session 3 handoff](https://github.com/philyawj/Pandamizu/blob/1b65d59/docs/HANDOFF.md)
record that approval boundary.

## Selected Neutral engine

Frozen source `380a1c3380fc58bbe4ed9ca0a5ebe5ce1ddb2591`.
M2 binary `.local/session4/selected/build/pandamizu`, SHA-256
`0fef6d25f14208adaa8919aca6d06589943d62a2088f37ceac62cd5871e1fc23`.
AppleClang 21.0.0, CMake 3.30.2, SDK 27.0, Release C++20 and deployment
target 26.6. Two separate builds matched byte-for-byte. Strength
configuration uses Neutral, Threads=1, Hash=32, Move Overhead=75,
Ponder=false, MultiPV=1, UCI_Chess960=false and no book. The engine
still supports the previously qualified Chess960, MultiPV and 2T
paths and opt-in real pondering.

Both controls rebuilt byte-for-byte against their archived binaries,
and their cold 100k signatures matched. [Neutral v0 manifest](../benchmarks/neutral-v0-manifest.json) ·
[Session 3 manifest](../benchmarks/session-3-manifest.json)

## Promotion evidence

| Change over its immediately preceding validated control | Games | Score | Elo estimate and paired interval | Decision |
| --- | ---: | ---: | --- | --- |
| Quiet cutoff history | 480 | 56.35% | +44.4 [+18.8, +69.7] | Fixed-size promotion |
| Guarded late quiet reductions | 134 | 65.30% | +109.8 [+65.6, +157.8] | SPRT upper crossing |
| Tapered pawn structure | 242 | 60.12% | +71.3 [+33.1, +111.3] | SPRT upper crossing |
| Guarded null move | 342 | 57.75% | +54.3 [+21.4, +88.2] | SPRT upper crossing |
| Tapered king shelter | 384 | 54.30% | +29.9 [+0.9, +60.3] | Capped SPRT, inconclusive |

All primary confirmations used 10+0.1 on disjoint development
families. For sequential lanes, the interval at stop is descriptive.
The preregistered sequential boundary decides promotion. These
incremental estimates have different controls and opening blocks.
The direct transfer results measure the combined engine separately.
See the [experiment register](EXPERIMENTS.md#s4-h1--confirm-quiet-cutoff-history-at-higher-power).

The quiescence optimization reduced fixed-depth search wall time by
10.5% and the 300k-node test by 7.3% on the S3 profile while preserving
per-position search output. The final selected build and its
pre-optimization parent have the same cold signature, including
2,041,748 completed nodes. The timing measurements are throughput
evidence for the exact-work change. Direct match results characterize
the full selected stack.

The ray, pin-mask, incremental-key and board-only undo experiments
were set aside after mixed or smaller exact-work results. Aspiration
and SEE were deferred based on the Session 3 evidence and absent a
new powered hypothesis. King shelter remains in the local experiment
archive. The consecutive-miss counter ends at one. Four promotions
from five ranked trials show further opportunity, with no established
diminishing-returns plateau.

## Native correctness and protocol reproduction

```sh
out="$PWD/.local/replay-session4"
oracle="$PWD/../lichess-bot/venv/bin/python"
mkdir -p "$out"
cmake -S . -B "$out/build" -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_DEPLOYMENT_TARGET=26.6
cmake --build "$out/build" --parallel 2
candidate="$out/build/pandamizu"
ctest --test-dir "$out/build" --output-on-failure
"$oracle" tests/bench.py "$candidate" "$out/bench"
cmp benchmarks/neutral-selected-signature.json "$out/bench/signature.json"
"$oracle" tests/differential.py "$candidate"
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

Release, ASan/UBSan and TSan passed core and 1,000-sequence protocol
checks. The 32-position signature SHA-256 is
`f8566ecd91be41c4279df743928ffb9af8f07e527b7415d9dda5aa8fecb5d5eb`.
All 13,893 move-set and 1,108 divide checks passed. The pinned
lichess-bot fixture passed offline. All 144 clock responses were legal
and timely with the defined transport and contention settings. At
32 MiB Hash, 1T/2T peak RSS was 35,635,200/36,159,488 bytes in the
750 ms probe. [Full protocol results](UCI.md#session-4-requalification)

## Direct transfer

| Opponent | Condition | Games | W/D/L | Score | Paired 95% interval |
| --- | --- | ---: | ---: | ---: | --- |
| Session 3 | 10+0.1 | 72 | 56/8/8 | 83.33% | 75.00%–90.28% |
| Neutral v0 | 10+0.1 | 72 | 52/7/13 | 77.08% | 68.75%–84.72% |
| Pandafish v1.0 | 10+0.1 | 120 | 100/10/10 | 87.50% | 82.50%–92.08% |
| Pandatran cp10 | 10+0.1 | 120 | 76/15/29 | 69.58% | 62.50%–76.67% |
| Session 3 | 30+0.3 | 24 | 21/1/2 | 89.58% | 79.17%–97.92% |
| Pandatran cp10 | 30+0.3 | 24 | 12/6/6 | 62.50% | 54.17%–70.83% |
| Neutral v0 | 50k nodes | 24 | 14/4/6 | 66.67% | 52.08%–81.25% |
| Stockfish 19 Skill 5 | 5+0.05 | 48 | 16/15/17 | 48.96% | 40.62%–57.29% |
| Arasan 26.1 Elo 2050 | 5+0.05 | 48 | 35/5/8 | 78.12% | 69.79%–86.46% |
| Arasan 26.1 Elo 2150 | 5+0.05 | 48 | 22/7/19 | 53.12% | 40.62%–65.62% |

The M2 games used one search thread, one game at a time, pondering
off, matched actual clocks, and 32 MiB hash where supported.
Clock notation is seconds plus seconds of increment. The 10+0.1
panda matches used identical starts and both colors. At this
profile the selected engine clears both development superiority
thresholds, including against Pandatran. The 30+0.3 comparison
also favors it on 12 fresh pairs, with correspondingly wider
uncertainty. Session 6 still owns the sealed held-out qualification.
Both controls were also beaten directly on separate opening blocks.
Those blocks cannot compare their strength against each other.

The fixed-work match sent the 50,000-node cap on all 2,439
requests. The external checks used their historical python-chess
clock shape. Arasan Elo 2050 exceeded the calibration band, so
the separately preregistered 2150 lane ran on fresh families.
Both calibrated external comparisons have intervals covering
even. Scoped peak transfer RSS was 37,175,296 bytes for Pandamizu
and 413,581,312 for Stockfish. The HCE and external lanes stayed
within their 64 MiB and 512 MiB envelopes.

See [benchmark commands and allocation](BENCHMARKING.md#session-4-promotion-and-reserve-handling)
and the [machine-readable evidence](../benchmarks/session-4-manifest.json).
The latter has per-lane argv, timer, replay and artifact digests.
Use an empty output directory to reproduce a lane. The local
`.local/session4/transfer` directory holds the exact EPD and TSV slices.

## Resource ledger and next decision

The 19 lanes completed 2,438 tournament starts and all 287,148
plies replayed legally. Zero flags, crashes, illegal moves, or
aborted starts. The measured sample consumed 19.9486 CPU-hours
and 20.1130 match wall-hours. Charge 21 CPU-hours and 21 active
host-hours, including rounded allowances for builds, profiling,
replay and handoff. Remaining approved capacity is 762 tournament
starts, 27 CPU-hours and 11 active host-hours. The offline wrapper
and local protocol fixtures are tracked separately from tournaments.
The 60 original Session 6 reserve starts retain their prior hash.
Their endpoints and four-ply families are disjoint from all S4
schedules, including the external adjustment block.

The selected engine is ready to serve as the fixed Neutral control
in Session 5 after this PR is reviewed and merged and the owner
explicitly starts the next context. Possible later neutral work
includes cheaper threshold SEE for capture ordering, richer
activity terms and a separately authorized compatible NNUE
inference trial. The demonstrated handcrafted gains support
keeping HCE as the reference. No NNUE training or integration
was needed for the two-panda development result. Native Pi
performance, real-clock soak testing, and formal held-out
qualification remain open for Session 6.

The hosted workflow's legacy signature path is a compatibility
symlink to the selected signature. GitHub denied the direct
workflow edit. The byte-identical original is at
[the frozen v0 signature](../benchmarks/frozen-neutral-v0-signature.json).
