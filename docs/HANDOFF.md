# Session 4C handoff · handcrafted Neutral and efficiency

Session 4C used the owner-specified GPT-6.2-Sol at High reasoning
effort. The work branched from merged main
`6bc0af53bb1a7947d6b24eaea262df77a60263c3` as
`development/session-4c`.
[Exact starting prompt](../PROMPTS.md#session-4c--handcrafted-evaluation-search-efficiency-and-competitive-strength) ·
[Session 4B handoff](https://github.com/philyawj/Pandamizu/blob/6bc0af53bb1a7947d6b24eaea262df77a60263c3/docs/HANDOFF.md)

## Selected Neutral build

Source `02a206b` replaces the clipping kernel for sliding attacks with
file and diagonal arithmetic and a small rank table. The engine keeps
the strength-qualified 4B evaluation and search. The frozen M2
binary SHA-256 is
`7ce1498e11bb183277351e8deb41615a421c04129ca333c615d35e1ecb3119ca`.
The unchanged 32-position cold signature SHA-256 is
`01fd460943a607a8777a5ff2fb1425a8ecdf3869121320df1842b252851ce125`.
Use Neutral, Threads=1, Hash=32 MiB, Move Overhead=75 ms, MultiPV=1
and Ponder=false. The Chess960 lane changes the variant option only.

The immutable 4B control at `bdfa20cc862614a16f22e308dc7572585a7fb8a8`
rebuilt byte-for-byte, with SHA-256
`63207bccbc69e572733007390aea848c6ba3b18e253a6dcb8cf8ce746f01ee01`.
Its source, match manifest and signature remain separately archived.
[4B signature](../benchmarks/session-4b-signature.json) ·
[Architecture](ARCHITECTURE.md#session-4c-sliding-attacks)

## Trial decisions

| Change | Screen at 5+0.05 | Independent confirmation at 10+0.1 | Decision |
| --- | --- | --- | --- |
| Coordinated king pressure | 50.78%, 64 games | 50.00%, 510 games, +0.0 Elo [−24.6, +24.6] | Inconclusive, capped at LLR −1.25 |
| Bishop pair and stable outposts | 57.03%, 64 games | 52.06%, 510 games, +14.3 Elo [−10.2, +39.0] | Inconclusive, capped at LLR +0.55 |
| Compact continuation ordering | 57.81%, 64 games | 47.27%, 440 games, −19.0 Elo [−46.1, +7.9] | Lower SPRT boundary, LLR −3.00 |

The paired 95% intervals at sequential stopping points are
descriptive. All 1,652 ranked starts replayed without an engine
fault. The three-miss rule closed ranked play. The king term
behaved as intended on static coordination and symmetry fixtures,
cost some timed work and produced an even confirmation. The minor
package has unresolved small upside. The continuation result
favors even over the +20 Elo promotion hypothesis. The three
results support diminishing returns for these choices at the
available match power. The broader handcrafted ceiling remains
open. [Experiment decisions and artifact recipes](EXPERIMENTS.md#session-4c--handcrafted-evaluation-and-efficiency)

## Direct and transfer results

| Opponent | Condition | Games | W/D/L | Score | Paired 95% score interval |
| --- | --- | ---: | ---: | ---: | ---: |
| Frozen 4B | Standard 10+0.1 | 240 | 88/69/83 | 51.04% | 45.83%–56.25% |
| Frozen 4B | Standard 30+0.3 | 36 | 15/9/12 | 54.17% | 40.28%–68.06% |
| Frozen 4B | Standard 50,000 nodes | 48 | 19/10/19 | 50.00% | 22.28%–77.72% |
| Frozen 4B | Chess960 10+0.1 | 48 | 15/12/21 | 43.75% | 33.33%–54.17% |
| Pandafish v1.0 | Standard 10+0.1 | 120 | 113/4/3 | 95.83% | 92.50%–98.75% |
| Pandatran cp10 | Standard 10+0.1 | 120 | 83/18/19 | 76.67% | 69.58%–83.33% |

The 240-game direct result is **+7.2 local Elo [−29.0, +43.7]**.
The slower result is +29.0 [−68.4, +131.4] and the Chess960
result is −43.7 [−120.4, +29.0]. Those two smaller matches leave
the timed effects unresolved. Every fixed-node pair reproduced the
same move sequence when the engines switched colors. The raw trace
confirmed all 5,768 search requests carried the
50,000-node limit. Because the pair scores are identical, the
reported interval uses a bounded-mean Hoeffding calculation. The
Chess960 trace replayed 44 legal castles.
Both Panda scores cleared 55% and the paired lower bound cleared
even. These are development results.

## Competitive ladder

| Opponent at 5+0.05 | Pairs per build | Selected 4C | Frozen 4B | Matched difference, pp [paired 95%] |
| --- | ---: | ---: | ---: | ---: |
| Stockfish 19 Skill 7 · first | 24 | 31.25% | 51.04% | −19.79 [−31.25, −8.33] |
| Stockfish 19 Skill 7 · replication | 36 | 45.14% | 33.33% | +11.81 [−2.08, +25.69] |
| Arasan 26.1 configured Elo 2200 · first | 24 | 59.38% | 37.50% | +21.88 [+2.08, +41.67] |
| Arasan 26.1 configured Elo 2200 · replication | 36 | 45.14% | 43.75% | +1.39 [−11.11, +14.58] |

Neither initial matched difference reproduced on the fresh
families. The Skill 7 difference changed sign. The Arasan
difference moved close to zero. Both replication intervals
include zero. Skill 7 remains a useful close independent
target. The 2200 setting is more informative in this setup than
the historical 2250 score floor. Earlier 4B development samples
scored 53.13% at Stockfish Skill 5, 35.42% at Skill 7, 76.04% at
Arasan 2150 and 8.33% at 2250. Frozen S4 scored 78.12% against
Arasan 2050. Those samples used other families. The listed skill
and configured Elo values identify opponent settings. All
match-derived estimates are relative to the measured lane.

## Performance on Apple Silicon

The five alternating M2 batches reduced median elapsed time
from 0.687 to 0.601 s at depth six (12.6%) and from 1.852 to
1.670 s on 300k-node requests (9.8%). A repeat with pre-mobility
S4 on the same inputs recovered approximately 39% and 48% of
the elapsed-time gap between S4 and 4B at those limits. The
older S4 evaluator searches different trees, so this measures
overall search time. In the direct timed games 4C reported
6.11M median NPS against 5.39M for 4B (+13.2%), both at
median depth nine. The direct interval and mixed transfer
evidence leave the playing-strength effect uncertain.

The sentinel-ray alternative cleared the speed gate with smaller
gains. Specializing mobility by piece type missed the speed gate.
The instrumented continuation build reduced observed full-depth
scout retries from 339 to 323 while increasing cold depth-six
nodes from 3.177M to 3.249M. That tradeoff and its timed result
lower the priority of another incremental ordering variant.
[Measured experiment results](EXPERIMENTS.md#s4c-e1-timing-disposition)

## Correctness, protocol and reproducibility

The compact kernel matched 2,239,488 independent coordinate-walker
cases, including every relevant blocker subset for every rook and
bishop origin. A build forced onto the portable shift-and-mask
fallback matched the same 2,239,488 cases. Static scores
matched at 16,706 generated standard and Chess960 positions. The repeated 100k signature and all five
batches at fixed depth six and at 300k requested nodes matched 4B
on score, completed depth, nodes and PV.

Two clean AppleClang 21.0.0 Release builds at deployment target
26.6 with SDK 27.0 were byte-identical to the match binary. Release,
ASan/UBSan and TSan each passed core and 1,000 raw UCI sequences.
Differential tests checked 13,893 legal sets and 1,108 divides,
including all 960 starts. The python-chess fixture finished in mate
after 23 plies, and the pinned public wrapper passed offline
reconstruction, option management, ponder hit and miss, reconnect
and shutdown. All 144 simulated low-clock replies were legal and
on time across six controls with 20 ms injected transport. Native
GCC 14.1 passed core with the explicit SDK search path and produced
the identical cold signature. GCC emitted the preexisting warning
about an optional depth in the offline inspection entry point.
[UCI results](UCI.md#session-4c-requalification)

On M2 at Hash=32, native child resource usage reported 35,651,584
bytes peak RSS at one thread and 36,192,256 at two. Each is about
16 KiB above the corresponding historical 4B process measurement.
The shared attack data total 2 KiB. The compiled ARM64 byte-reversal
instruction is `rev`. Native Raspberry Pi speed, thermals, time
safety under service load and long-running integration remain
separate release checks.

Reproduce from the repository root in fresh output directories.

```sh
out="$PWD/.local/replay-session4c"
oracle="$PWD/../lichess-bot/venv/bin/python"
for build in release-a release-b; do
    cmake -S . -B "$out/$build" -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_DEPLOYMENT_TARGET=26.6
    cmake --build "$out/$build" --parallel 2
done
candidate="$out/release-a/pandamizu"
cmp "$candidate" "$out/release-b/pandamizu"
ctest --test-dir "$out/release-a" --output-on-failure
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

The [manifest](../benchmarks/session-4c-manifest.json) ties the
selected configuration to the qualification artifacts and exact
runner arguments. The raw data and exact unsuccessful candidate
trees are under `.local/session4c`. The committed opening replay
script, compact patches and oracle harnesses are in
[benchmarks/session-4c](../benchmarks/session-4c).

## Resource ledger

All 20 lanes completed 2,744 tournament starts and 336,366
legal plies with zero engine faults. The matches consumed 21.3924
CPU-hours and 21.6726 active match host-hours. Charge 22 CPU-hours
and 23 active host-hours including opening generation, diagnosis,
exact performance tests and qualification. Remaining capacity is
456 starts, 26 CPU-hours and 9 active host-hours. The consecutive-miss count is three. The Session 6
reserve files stayed sealed. Both sets of new opening families
reproduced byte-for-byte.

## Next decision

**Recommend Session 5, Zen personality and time management.**
Both predecessor leads remain established in development, the
Neutral engine has a stable fixed-work reference, and the latest
ranked queue produced no new strength promotion. Session 5 can
advance the engine's defining objective using matched style probes,
a neutral control for the extra root-search cost, and timed
noninferiority with the existing −20 Elo floor. The main risk is
that looking for an equally strong quieter alternative burns
enough clock to lower strength or conceal a sole defensive move.
Budget the independent games and clock safety work as already
approved for that stage. This is readiness to begin the experiment.
The style and release gates remain open.

If competitive strength takes priority at a later checkpoint, the
highest-value remaining lines of work are:

1. **Search efficiency and TT diagnostics.** Separate reusable
   position-only work from path-dependent score bounds. Measure
   table activity across normal and reduced searches and prototype
   only a rule-safe mechanism. Favor measured savings in quiescence,
   history updates and legality. These touch hot paths and demand
   full rule and equal-work checks.
2. **Calibrated positional information.** Test passer blockade and
   support or a coherent threat term only after a stable diagnostic
   or score-fitting signal from independent positions. Small,
   manually weighted terms were expensive to resolve in 4C. The
   confirmed 4B mobility result leaves substantial possibilities
   open, including interactions with the new faster attack kernel.
3. **Separately authorized neural feasibility.** If the outside
   strength gap is the priority, an offline, tightly bounded
   comparison could estimate whether either a clearly redistributable
   network or an attainable original evaluator beats the best HCE
   under the same Pi memory and clock envelope. The practical return
   of neural evaluation is uncertain. Rights, feature parity, runtime
   on both Pi models and training/inference
   cost remain decisions for a separate checkpoint.

The strongest evidence for near-term diminishing returns is the
set of capped or rejected trials at this hardware and match power.
The stronger outside ladder and the limits of history-qualified
cutoffs still leave room to improve. The selected 4C binary is the
Neutral control proposed for Session 5 after owner review. The
Session 6 reserve and final release decisions stay separate.
