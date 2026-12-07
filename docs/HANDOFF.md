# Session 5B handoff · expressive handcrafted personality

**Keep frozen 4C Neutral/Fixed.** Supported activity and king
resilience both changed fixed-work decisions. Neither achieved the
registered activation rate on natural-frequency validation. Supported
activity also missed a mandatory tactical defense. Session 5B produced
experimental profiles and evidence, with a recognizable, competitively
qualified Zen still open.

Session 5B used GPT-6.2-Sol at High, as authorized, on
`development/session-5b` from merged main `17cc6dd`.
[Exact starting prompt](../PROMPTS.md#session-5b-expressive-zen-personality) ·
[Session 5 handoff](https://github.com/philyawj/Pandamizu/blob/17cc6dd/docs/HANDOFF.md)

## Frozen control and experimental profiles

| Identity | Disposition |
| --- | --- |
| Competitive Neutral, frozen source `02a206b81d8e11ca99d387a11b819de8dca05c04` | Use Style=Neutral, Time Policy=Fixed, Threads=1, Hash=32 MiB, Move Overhead=75 ms, MultiPV=1 and Ponder=false |
| Session 5 `e4610b9`, Zen root verifier, Verify, Adaptive | Historical reproducible diagnostics |
| Session 5B `a70095f`, Zen Eval at intensities 1 and 2 | Missed development activation and added one mandatory tactical failure at either intensity |
| Session 5B `f0b40ac`, Zen Defense | Missed development activation, passed all mandatory cases in the sampled safety suite |

The archived 4C engine and clean Release build from the pinned source
were byte-identical at SHA-256
`7ce1498e11bb183277351e8deb41615a421c04129ca333c615d35e1ecb3119ca`.
The cold 32-position Neutral signature remained
`01fd460943a607a8777a5ff2fb1425a8ecdf3869121320df1842b252851ce125`.
The archived engine matched 240 historical Neutral decisions, including
completed depth, work, score and PV. Both historical Panda binaries,
the local fastchess runner, Stockfish referee, and the source PGNs
matched the pinned manifest. The Session 5 experimental binary and
opening hashes matched their archive. The Session 6 allocation stayed
sealed.

## What changed inside search

Zen Eval scores shared access and supported footholds with the mobility
rays already available in 4C. It is symmetric and phase-tapered. Zen
Defense fixes the defended color at each root and penalizes exposed
approach squares under opposing piece access. It leaves draw and
mate scores at their rule values. It can shift judgments about whether
to claim a draw because it lowers some live estimates from the mover's
perspective. Both profiles influence quiescence, guarded null probes
and subsequent cutoff ordering through their scores. No new pruning
or separate root verification was added. The existing TT clears both
shards on an evaluation-domain transition, including a defended-color
change. Each mode's reported cp score describes its own evaluation.
[Architecture](ARCHITECTURE.md#session-5b-experimental-evaluation-domains) ·
[Protocol](UCI.md#session-5b-experimental-style-options)

## Validation and strength disposition

| Profile | Natural validation at 100k | Natural validation at 300k |
| --- | ---: | ---: |
| Zen Eval 2 | 10/120 different, 8.3% [4.6%, 14.7%] | 11/120 different, 9.2% [5.2%, 15.7%] |
| Zen Defense | 8/120 different, 6.7% [3.4%, 12.6%] | 8/120 different, 6.7% [3.4%, 12.6%] |

The preregistered natural floors were 15% and 10% respectively.
Both profiles had some changes at identical completed depth. The
supported-activity endpoint moved by +1.9 pp (52 opportunities,
three favorable and two reverse discordances, paired 95% interval
−5.8 to +9.6 pp). King resilience moved by 0 pp (13 opportunities,
zero discordances, paired bounded 95% interval −75.3 to +75.3 pp).
The enriched results and annotated cases appear in
[Personality](PERSONALITY.md#session-5b--in-tree-personality-experiments).
The natural samples estimate behavior at these node budgets on the
archived opening/game populations. Independent referee scores are
position estimates with depth and PV variability.

**No Session 5B tournament games started.** The development gates
closed direct confirmation, both Panda regressions, slower-clock and
independent-opponent transfer matches. The −20 local Elo criterion is
unestablished for either new profile. The 512 independent opening
pairs remain unplayed, and Session 6's separate reserve stayed sealed.
The [4C results](../benchmarks/session-4c-manifest.json) and
[Session 5 results](../benchmarks/session-5/manifest.json) retain
their own engine and opening identities. In the archived 4C
10+0.1 lanes, Neutral scored 95.83% against Pandafish (paired 95%
92.50–98.75%) and 76.67% against Pandatran (69.58–83.33%), each
over 120 games. Those results apply to the frozen 4C profile.

## Correctness and protocol

Release core, 13,893 legal-move sets, 960 start divides, 148 special
divides, standard startpos depth five (4,865,609) and Kiwipete
depth four (4,085,603) passed. Two clean Release builds matched.
The local GCC 14.1 SDK-adjusted fallback passed its core suite and
reproduced the Neutral signature. The pinned credential-free
lichess-bot wrapper passed standard and Chess960 reconstruction,
ponder hit/miss, and shutdown with each new profile exercised in its
qualification. Each experimental family passed Release, ASan/UBSan
and TSan core and 1,000 raw-pipe sequences in its respective build.
The two offline protocol games reached checkmate at ply 23 (Neutral)
and ply 27 (Zen Defense). These were fixtures outside tournament play.

All scoring profiles passed the nine deterministic endgame, draw and
rule checks. They included only legal defense, stalemate, repetition,
promotion to rook or knight and mate before the automatic draw.
On 40 archived tactical positions the referee verified 15 mandatory
choices. Frozen Neutral and Zen Defense found 15/15. Both supported
activity intensities played the same worse knight capture in place of
the mandatory pawn capture and found 14/15. This is a tactical
regression, while the protocol and legal move tests were fault-free.

Sixteen warm returns to Neutral matched frozen depth, nodes, scores
and PVs with 1T/2T and MultiPV 1/3. Eight defended-color switches
matched the cold comparison. Switching during an active ponder
drained exactly one old result and took the new Neutral request.
Zen Defense had 144/144 legal on-time responses at low remaining
clocks across six time controls with 20 ms simulated transport,
including the one-CPU competitor. Stop p99/max was 0.40/0.76 ms in
the nominal idle lane and 1.26/1.76 ms under the explicit competitor.
The smallest remaining clock after simulated transport was 24.71 ms.
Background referee screening was active then. Twelve cold positions
per experimental setting matched completed depth, nodes, score and PV
across Release, ASan/UBSan and TSan. See the
[reproduction commands](BENCHMARKING.md#session-5b--fixed-work-activation-and-enriched-opportunities)
and `.local/session5b/final-qa.log`. These are native Apple M2 results.

## Cost and budget

Five alternating serial 32-position batches at a 300k-node cap gave
the following native M2 medians. Completed-node throughput includes
the effect of different completed iterations. Isolated evaluator
time is a separate loop over the same 32 boards after warmup.

| Configuration | Batch wall | Completed nodes/s | Eval ns/call | RSS at 1T/2T, MiB |
| --- | ---: | ---: | ---: | ---: |
| Frozen 4C | 1.672 s | 3.421 M | — | 33.98 / 34.52 |
| 5B Neutral | 1.668 s | 3.429 M | 29.7 | 34.05 / 34.56 |
| Zen Eval 1 | 1.711 s | 3.496 M | 40.9 | 34.03 / 34.55 |
| Zen Eval 2 | 1.718 s | 3.255 M | 41.3 | 34.03 / 34.56 |
| Zen Defense | 1.752 s | 2.973 M | 47.2 | 34.05 / 34.56 |

Zen Eval added about 2.6–3.0% batch wall time relative to 5B Neutral.
Zen Defense added about 5.0%. The initial memory harness reported zero
before the subprocess had been reaped. Explicit UCI shutdown and a
fresh repeat produced the positive RSS measurements above. Both raw
runs are archived. Isolated evaluation is more expensive in the two
experimental profiles. There is no extra TT entry, position or per-ply
storage. Runtime on Pi and real-clock Elo remain unmeasured.

The resource ledger charges **0 tournament starts, 2.25 CPU-hours
and 0.75 active host-hours** including preparation and measurements.
The instrumented jobs total about 1.88 CPU-hours. The rounded charge
covers other short jobs and the second performance run. Remaining
allocation is 2,400 starts, 37.75 CPU-hours and 29.25 active host-hours.
The direct schedule was generated and hashed with zero games started.
Review exact input hashes, benchmark timings, and compact outcomes in
the [Session 5B manifest](../benchmarks/session-5b/manifest.json).
Raw inputs, UCI logs, referee rows, timing and configurations are
retained under `.local/session5b`.

## Next decision

Recommend a separately authorized Session 5C if a recognizable Zen
remains a release requirement. Start by collecting verified decisions
with several close, robust lines and enough independent examples of
productive defense and piece coordination. Use the Session 5B safety
failures as regressions. Evaluate the opportunity rate at ordinary
search budgets before choosing a mechanism. A targeted preference
that accounts for more than one plausible opponent reply is the
strongest remaining research direction. These experiments offer
little support for sweeping larger weights on the same static terms.

Frozen 4C Neutral is the only configuration ready to enter a separately
authorized Session 6 qualification. Zen and Adaptive remain
unqualified. Native Pi performance, real-clock soak, held-out matches
and release readiness still belong to future owner-approved work.
