# Session 4B handoff · competitive Neutral

Session 4B used the owner-specified GPT-6.2-Sol at High reasoning
effort and began on `development/session-4b` from merged main
`1fa8a63aed6faf4693d46d84d4612bb4f48fb925`. The
[exact starting prompt](../PROMPTS.md#session-4b--competitive-handcrafted-strength-development)
authorizes this checkpoint. [Session 4 handoff](https://github.com/philyawj/Pandamizu/blob/1fa8a63aed6faf4693d46d84d4612bb4f48fb925/docs/HANDOFF.md)

## Selected engine

The only retained playing change is tapered piece mobility at
`bdfa20c`. Knights, bishops, rooks and queens receive phase-weighted
credit for reach outside friendly occupancy and enemy pawn attacks.
Session 4 remains the primary immutable control. The selected ARM64
binary has SHA-256
`63207bccbc69e572733007390aea848c6ba3b18e253a6dcb8cf8ce746f01ee01`.
The 32-position 100k-node signature SHA-256 is
`01fd460943a607a8777a5ff2fb1425a8ecdf3869121320df1842b252851ce125`.
Use Neutral, Threads=1, Hash=32 MiB, Move Overhead=75, MultiPV=1,
Ponder=false and no book. Turn on UCI_Chess960 for its variant lane.
[Architecture](ARCHITECTURE.md#session-4b-neutral-mobility) ·
[Selected signature](../benchmarks/neutral-selected-signature.json) ·
[Archived Session 4 signature](../benchmarks/session-4-signature.json)

## Ranked decisions

| Trial | Screen at 5+0.05 | Independent confirmation at 10+0.1 | Decision |
| --- | --- | --- | --- |
| Tapered mobility vs frozen S4 | 60.16%, 64 games | 71.21%, 132 games, +157.3 Elo [+105.8, +216.4] | Accepted at LLR 2.98 |
| Guarded reverse futility vs mobility | 48.44%, 64 games | No confirmation | Screen missed |
| Signed quiet history vs mobility | 53.91%, 64 games | 52.94%, 510 games, +20.5 Elo [−5.5, +46.6] | Inconclusive at LLR 1.21 |
| Threshold capture staging vs mobility | 49.22%, 64 games | No confirmation | Screen missed |

Intervals at sequential stop are descriptive. The three-miss rule
closed ranked optimization. Reverse futility reduced sampled cold
depth-six nodes 43.9% and raised median match depth by one ply. Its
timed score did not clear the screen. R1, H1 and X1 playing changes
stay in the local experiment archive. The first X1 preflight
correctly rejected an illegal FEN fixture. Correcting the test and
resuming from recorded decisions left all previous game data intact.
[Experiment register](EXPERIMENTS.md#session-4b--competitive-handcrafted-strength)

## Match qualification

| Opponent | Condition | Games | W/D/L | Score | Paired 95% score interval |
| --- | --- | ---: | ---: | ---: | ---: |
| Frozen S4 | Standard 10+0.1 | 240 | 133/54/53 | 66.67% | 61.67–71.46% |
| Frozen S4 | Standard 30+0.3 | 36 | 24/8/4 | 77.78% | 68.06–87.50% |
| Frozen S4 | Standard 50k nodes | 48 | 33/3/12 | 71.88% | 58.33–84.38% |
| Frozen S4 | Chess960 10+0.1 | 48 | 26/12/10 | 66.67% | 55.21–78.12% |
| Pandafish v1.0 | Standard 10+0.1 | 120 | 107/9/4 | 92.92% | 88.75–96.67% |
| Pandatran cp10 | Standard 10+0.1 | 120 | 82/17/21 | 75.42% | 68.75–82.08% |
| Stockfish 19 Skill 5 | External 5+0.05 | 48 | 23/5/20 | 53.13% | 41.67–64.58% |
| Stockfish 19 Skill 7 | External 5+0.05 | 48 | 12/10/26 | 35.42% | 22.92–47.92% |
| Arasan 26.1 Elo 2150 | External 5+0.05 | 48 | 36/1/11 | 76.04% | 63.54–87.50% |
| Arasan 26.1 Elo 2250 | External 5+0.05 | 48 | 3/2/43 | 8.33% | 2.08–15.62% |

The primary direct difference is **+120.4 Elo [+82.6, +159.4]**
under matched standard clocks. Both pandas clear the established
development threshold. On the identical 2250 opening pairs, frozen
S4 scored 7.29% (2/3/43). The matched difference is +1.04 percentage
points [−7.29, +9.38]. Transfer to that rung is unresolved and both
engines are far below parity under this setup. Skill 7 provides a
closer competitive target at −104.4 relative Elo [−210.7, −14.5].
Arasan 2050 stays in the historical ladder (frozen S4 scored 78.12%).
Historical Arasan 2150 and Stockfish Skill 5 runs used separate
development families. Each local result describes its recorded referee,
hardware, binary, strength setting and opening population.

The fixed-work trace verified all 5,594 requests carried the 50,000-node
limit. The Chess960 play included 45 castles across 6,235 legal plies.
External runner peak child RSS reached 413,728,768 bytes with Stockfish
and 68,075,520 with Arasan, within the 512 MiB external envelope.
The 2150 stdout filename collided with the 2250 run. The original PGN,
wire trace, timings and decision summary survived, and the per-game
stdout was reconstructed from them. [Reproduction](BENCHMARKING.md#session-4b-competitive-development) ·
[Match manifest](../benchmarks/session-4b-manifest.json)

## Correctness, performance and reproduction

The M2 Release C++20 build used AppleClang 21.0.0, CMake 3.30.2,
SDK 27.0 and deployment target 26.6. Two clean builds matched each
other and the ranked match binary byte-for-byte. Native GCC 14.1
using the explicit SDK include search path passed core and reproduced
the entire cold signature. GCC emitted the existing optional-depth
warning in the offline inspect mode. Native Linux and Pi runtime
evidence are separate from these toolchain checks.

Core perft returned 4,865,609 at startpos depth five and 4,085,603
on Kiwipete depth four. The Python oracle checked 13,893 legal sets
and 1,108 divides, including all 960 starts. Release, ASan/UBSan and
TSan each passed core and 1,000 randomized protocol sequences,
including active and parked pondering. The release python-chess game
ended in mate after 23 plies. The pinned public lichess-bot fixture
at `a31b965a` passed offline. It covered standard and Chess960
reconstruction, managed options, ponder hit and miss, reconnect and
shutdown. Release clock
qualification passed all 144 legal, timely replies at the sample's
six controls with 20 ms simulated transport, with and without the
defined CPU competitor.
[Protocol results](UCI.md#session-4b-requalification)

Median reported NPS in the 240-game direct lane was 5.29M for 4B
versus 6.72M for S4, a 21.3% drop, with both at median depth 9.
Five alternating warm batches covered 32 mixed standard and 960
positions. Median depth-six time grew from 0.462 s to 0.688 s and
nodes from 2,842,153 to 3,176,761. Median 300k-node test time grew
from 1.460 s to 1.869 s. The evaluation changes the tree and the
score at equal work. An instrumented depth-six batch counted about
2.65M evaluation calls and 2.89M quiescence calls. On M2 at Hash=32,
start-position peak RSS was 35,635,200 bytes at 1T and 36,175,872
bytes at 2T in the 750 ms probe. The ordinary native RSS probe
through `time -l` was sandbox-blocked, so the replay used separate
processes and the native child resource counter.

Run from the repository root. Build in fresh output directories.

```sh
out="$PWD/.local/replay-session4b"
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

The qualification log and fixture traces are under `.local/session4b`.
The branch's CI uses the selected signature via the existing
compatibility link. The original v0 signature and Session 4 signature
each have separate archived identities.

## Resource ledger

All 17 lanes completed 1,750 starts and 204,209 legal plies. Zero
flags, crashes, illegal moves or aborted starts. Measured matches
consumed 13.0365 CPU-hours and 13.2410 match wall-hours. Charge
14 CPU-hours and 14 active host-hours with the rounded allowance for
preflights, replays, archives, reproduction and QA. Remaining capacity
is 1,450 tournament starts, 34 CPU-hours and 18 host-hours. The
three-miss rule ended ranked optimization before any ceiling bound.
The token-free protocol fixtures are tracked separately from
tournaments. The sealed Session 6 reserve files stayed unopened, and
the 4B generator excluded their parent book in full.

## Next decision

**Recommend Session 4C for additional handcrafted strength, with
separate approval.** The fresh direct win and slower and Chess960
transfer show the positional gain survived beyond the screening
conditions. Three misses mark diminishing returns for this search
queue. The session still found a large improvement, and the design
has other distinct mechanisms to test.

1. **Attack-weighted king danger from the existing reach pass.** This
   measures coordinated threats and available attacking force. Session 4's
   pawn-shelter trial measured shield geometry and remained inconclusive.
   Reusing the reach pass limits overhead. Measure positional corrections,
   tactical safety and timed Elo on fresh families.
2. **Reduce the per-node cost of mobility.** Profile the actual ARM
   workload, then consider an exact score cache or a cheaper sliding attack
   lookup if its footprint is competitive. Require per-position and
   fixed-work parity before testing timed transfer. Native Pi performance
   is the decisive unresolved cost.
3. **Context-aware ordering with selective depth.** Evaluate a compact
   continuation-history mechanism and an explicit re-search policy on
   the selected evaluation. The capped signed-history result limits the
   case for another sign or bonus tweak. Observe memory and cutoff quality
   before launching a powered confirmation.

The first two hypotheses are candidates for a focused budget with fresh
opening families and a small number of confirmations. A 255-pair
confirmation still needs a large effect to be decisive, and at the
measured cadence can use about five serial host-hours. Budget time
for diagnostics and longer-clock transfer before launching tests.
The architecture needs a cheaper way to obtain richer leaf information
on small cores. Attack recomputation consumes time, and the strict TT
history key limits safe bound reuse across transposed move orders.

NNUE remains worth considering under separate authorization if the
stronger ladder stays out of reach or the attack-derived path stops
paying off. A future proposal would need a specific weight, source
and weight rights, measured Pi resource use and an equal-clock
comparison with the best handcrafted freeze.

This freeze is also ready to serve as the Neutral control for Zen if
the owner chooses Session 5. The existing style, time-management and
release gates still apply. Native Pi behavior and sealed Session 6
qualification remain open. The next stage requires an explicit owner
decision.
