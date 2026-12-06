# Session 5 handoff · Zen personality and productive patience

**Keep frozen 4C Neutral with Fixed time management and Ponder=false.**
The Z1 experiment produced no measurable change in style. Adaptive
time management redistributed work between stable and less stable
positions. Neither experimental policy qualified for promotion.

This session used the owner-specified GPT-6.2-Astra at High, branching
from merged main `e94e485` into `development/session-5`. The
[exact starting prompt](../PROMPTS.md#session-5--zen-personality-and-productive-patience)
and [previous handoff](https://github.com/philyawj/Pandamizu/blob/e94e485/docs/HANDOFF.md)
preserve the scope and historical qualifications.

## Frozen controls and decisions

| Configuration | Identity | Disposition |
| --- | --- | --- |
| 4C Neutral, Fixed | `02a206b`, binary SHA-256 `7ce1498e11bb183277351e8deb41615a421c04129ca333c615d35e1ecb3119ca` | Selected competitive engine |
| Z1, Verify, T1 experimental build | `e4610b9`, binary SHA-256 `c1463647ccfc6d2ccbba00a4308322e5a325c82035f3f168a4b2e654cd8526ef` | Reproducible opt-in candidates |
| Cold Neutral | 32-position SHA-256 `01fd460943a607a8777a5ff2fb1425a8ecdf3869121320df1842b252851ce125` | Repeated for control and candidate Neutral |

Verified archived match/referee/runner identities against the 4C
manifest and compared engine source to 4C before changing it.
All 240 cold probe positions matched the archived binary on completed
depth, node count, score and full PV. The historical opening block hashes matched. The sealed Session 6
reserve was never read. One thread, 32 MiB, 75 ms overhead, MultiPV=1
and Ponder=false apply to primary comparisons.

## Personality

240 independent families, six strata, 120 development and 120 validation
positions, each equally split by moving color. All three modes chose the
same move on every position. One development family and one validation
family satisfied the strict independent opportunity definition. In
validation, all modes chose the exposed move: 0 pp reduction, 0/1
discordances. One family leaves the paired interval uninformative.
The comparison cannot establish the required ≥10 pp reduction.
Aggregate verifier use was 0.18% of the development node budget and
0.20% of validation. At 100k requested nodes, the verifier completed
0/15 development attempts and 2/8 validation attempts. Neither completed
comparison yielded a substitution. Cold development outputs reproduced
across release and both sanitizer builds.

A development-only three-line exact search found a directional
opportunity on 4/120 positions even before the additional tactical
safeguards. Median cost was 630,526 nodes at depth six. Uncapping that
work would be expensive on shared hardware, and the independent
evidence for the narrower choice remains sparse. No candidate calibrated
a per-position strength loss bound. [Annotated positions and secondary
measures](PERSONALITY.md#session-5-observations) · [Phase calibration
and alternatives](RESEARCH.md#session-5--opportunity-frequency-and-the-meaning-of-8-cp)

## Clock, pondering and correctness

In the 30-position factorial, all four cells agreed on every move.
Neutral/Adaptive saved 14.5 ms on the stable subset and spent 13.7 ms
more on the less stable subset. Across all positions it abandoned
three iterations to Fixed's one. The 144 Zen/Adaptive low-clock samples
completed on time with transport delay. Release, ASan/UBSan and TSan
passed core and 1,000 protocol sequences each. The M2 clean builds were
byte-identical. 13,893 legal sets and 1,108 divides passed, along with
the offline wrapper, six targeted rule fixtures and three-PV parity
at one and two threads. An initial probe request used file-letter
castling rights in standard mode; its PV replay caught the rejected FEN.
The corrected run used canonical standard rights for all 360 development
requests. The first raw protocol run rejected a valid debug info string;
the parser now checks its seven numeric fields, and the full rerun passed.

The archive-conditioned ponder replay hit on 8/15 predictions. Mean
next-move completed depth rose from 7.60 to 8.27. Batch child CPU rose
from 1.200 s to 1.955 s. Max miss cancellation was 0.472 ms. No
strength benefit is established. [UCI and latency checks](UCI.md#session-5-experimental-options)
· [Factorial and clock results](EXPERIMENTS.md#z1-and-t1-measurements)

## Direct and predecessor matches

All four lanes used fresh development openings, colors reversed, one
game at a time, 5+0.05, zero runner time margin and pondering off.
Intervals resample whole pairs within opening strata. Both candidate
configurations played the archived 4C binary in the direct lanes.

| Candidate and opponent | Games | W/D/L | Score | Paired 95% score interval |
| --- | ---: | --- | ---: | --- |
| Zen/Fixed vs 4C | 24 | 10/6/8 | 54.17% | 43.75–64.58% |
| Neutral/Adaptive vs 4C | 24 | 7/5/12 | 39.58% | 29.17–52.08% |
| Zen/Fixed vs Pandafish v1.0 | 48 | 43/3/2 | 92.71% | 84.38–98.96% |
| Zen/Fixed vs Pandatran cp10 | 48 | 34/10/4 | 81.25% | 72.92–88.54% |

**Noninferiority remains unestablished.** The direct pilot's local
estimate was +29.0 Elo, two-sided interval [−43.7, +104.4] and
descriptive one-sided lower bound −29.0. The −20 floor was missed.
The 512-pair independent strength confirmation was reserved for a
candidate surviving development. Its estimated power for truly equal
strength was about 70% assuming paired score SD 0.30. It would not
resolve the failed personality endpoint. The positive predecessor
results clear a regression smoke test. They use development families
and a faster clock than the 4C predecessor matches.

The adaptive pilot scored −73.5 Elo [−154.1, +14.5]. Its point estimate
and increased abandoned iterations favor retaining Fixed. The same
12 openings were used for the clock pilot, but the direct Zen and
adaptive samples do not constitute an independent full factorial
strength confirmation. No slower-clock, Chess960 match or independent
ladder lane was entered after the stop. The style and protocol probes
did include Chess960. No tablebase, official EAS ranking or native Pi
qualification was claimed.

## Reproduction and resources

The [experiment register](EXPERIMENTS.md#session-5-preregistration--before-candidate-decisions)
records the development stop. The [manifest](../benchmarks/session-5/manifest.json)
contains per-mode signatures, phase calibration, detailed game descriptors,
opening identities, runner arguments by digest and per-lane audits.
Raw data reside in `.local/session5`. See the [replay commands](BENCHMARKING.md#session-5--disjoint-style-replay-and-diagnostics).
The 144 starts produced 15,522 replayed legal plies and zero engine faults.
Tournament time totaled 0.5983 active host-hours and 0.5813 CPU-hours.
The clean QA rerun took 178.55 seconds wall and 190.66 CPU seconds.
Conservatively charge **1.25 active host-hours and 1.50 CPU-hours**
including preparation, the first protocol attempt, referee work,
diagnostics, implementation and final QA. These are rounded allowances.
The idle interval between tournament closure and report assembly is
excluded. Remaining budget is 2,256 starts, 28.75 host-hours and
38.5 CPU-hours. No unused capacity is carried forward.

## Owner decision

The strength/style frontier contains one independently qualified
configuration: 4C Neutral/Fixed. Keep Z1 and T1 available for
reproduction. Neither has shown a competitive reason to replace the
selected engine. Before spending another match budget, seek owner
approval for a new style experiment with enough prelabelled opportunities
and demonstrate a decision difference on development positions.
Neutral can be considered for separately authorized release qualification.
The Zen personality release gate remains open.
