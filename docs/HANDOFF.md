# Session 5C handoff · multi-reply personality research

**Retain frozen Session 4C Neutral/Fixed.** Both experiments changed
chess decisions. Neither established a recognizable Zen personality.
Zen Lines also failed the development objective-quality gate.

Session 5C used GPT-6.2-Sol at High on `development/session-5c`,
branched from merged main `3867bb99f51fc3f74d6afb1692939f9729ddc9de`.
[Exact starting prompt](../PROMPTS.md#session-5c-zen-personality-research-redesign-and-qualification) ·
[Session 5B handoff](https://github.com/philyawj/Pandamizu/blob/3867bb99f51fc3f74d6afb1692939f9729ddc9de/docs/HANDOFF.md)

## Frozen control and historical evidence

| Identity | Use |
| --- | --- |
| Neutral source | `02a206b81d8e11ca99d387a11b819de8dca05c04` |
| M2 Release binary SHA-256 | `7ce1498e11bb183277351e8deb41615a421c04129ca333c615d35e1ecb3119ca` |
| 32-position Neutral signature SHA-256 | `01fd460943a607a8777a5ff2fb1425a8ecdf3869121320df1842b252851ce125` |
| Primary settings | Style=Neutral, Time Policy=Fixed, Threads=1, Hash=32 MiB, MultiPV=1, Move Overhead=75 ms, Ponder=false |
| Zen Replies experiment | `7ff7a7f`, `c0a516ce1753e55538c004027260d39647c78bc7c977c260ff322a3cb3d1636d` |
| Zen Lines experiment | `3aaa2bf`, `44e0de4be2b4124641a243513c2c02b0ba12e7307c44551459994dae62d6474c` |

The historical binary uses its built-in fixed clock policy. The
current branch exposes the equivalent policy as `Time Policy=Fixed`.
A fresh archive build of frozen Neutral matched the historical M2
binary byte for byte and reproduced the cold signature. Frozen Neutral
also reproduced all 240 historical decisions in depth, complete
work, score and PV. The archived Pandafish and Pandatran binaries,
their 4C PGNs, fastchess, Stockfish, Arasan assets, Session 5 labels
and replay binary, and Session 5B candidate binaries all matched
their pinned hashes. In the historical 4C 10+0.1 lanes, Neutral
scored 113/4/3 against Pandafish (95.83%, paired 95% 92.50–98.75%)
and 83/18/19 against Pandatran (76.67%, 69.58–83.33%), over 120
games each. Those comparisons identify the frozen source and settings.
[4C evidence](../benchmarks/session-4c-manifest.json) ·
[Session 5 evidence](../benchmarks/session-5/manifest.json) ·
[Session 5B evidence](../benchmarks/session-5b/manifest.json)

## Research findings

Patricia combines material- and score-gated position incentives,
history and search behavior. Rodent shows how coordinated positional
weights can express an asymmetric policy. Leela's outcome
transformations illustrate how opponent assumptions can alter risk.
The transfer to Pandamizu is to start from strategically meaningful,
objectively competitive choices, then test for a repeatable preference
under resistance. Matching game trajectories and opponent context
matters more than the absolute aggression score. Source details and
licensing are recorded in [Research](RESEARCH.md#session-5c--what-a-recognizable-decision-looks-like).

Session 5 suffered both a narrow checking-reply definition and scarce
completed verifications. Session 5B moved decisions in the ordinary
tree, with small or absent directional signals and a real tactical loss.
Its natural disagreement floor was provisional. This session assesses
direction on independently evaluated alternatives, frequency on
an unfiltered position sample, and objective cost separately. The extra
MultiPV audit caught mixed-depth groups in the referee's interrupted
output. The original analysis survives as provisional, and the
matched-depth repair preserves the thresholds, independently specified
positions and both candidate binaries. See [design history](EXPERIMENTS.md#session-5c--preregistered-behavior-and-candidate-development).

## Behavioral evidence

The candidate-blind referee program screened **2,773 archived positions**
from 1,200 distinct opening families. Development and validation each
contained 160 natural families and 440 different families enrolled for
enrichment. The audited final positions had no cross-family transpositions.
The natural validation split had 76 White-to-move positions, 12 Chess960
positions and 3–32 pieces. Its phase counts were 70 early, 31 middle and
59 late. Both natural samples yielded 12 verified opportunities (7.5%
of their archive population). The expanded independent screens yielded
89 development and 76 validation opportunities. The latter included
50 balanced, 16 advantaged and ten defensive positions under the
referee bands, with eight forcing high choices and three Chess960
positions. The more restrictive
disjoint-branch test yielded 32 development and 37 validation enriched
opportunities. Nine of 24 certified development pairs checked with
Arasan remained within 70 of its best observed score at both matched
depths. This agreement check is expressed in Arasan's own scale.

| Frozen experimental setting | 300k natural validation changes / 160 | 300k enriched validation effect, pp [paired 95%] | Favorable / reverse |
| --- | ---: | ---: | ---: |
| Zen Replies 1 | 9 | 0.0 [−31.2, +31.2] | 2 / 2 |
| Zen Replies 2 | 12 | −1.3 [−32.5, +29.8] | 2 / 3 |
| Zen Lines 1 | 18 | +2.6 [−3.9, +9.2] | 5 / 3 |
| Zen Lines 2 | 19 | +1.3 [−5.3, +9.2] | 5 / 4 |

The comparator is frozen Neutral. Zen Lines' zero-bias control used
identical traversal and produced 14/76 high choices against Neutral's
11/76. Its two preferences produced 13/76 and 12/76, so their contrasts
against the same-work control are −1.3 and −2.6 pp. At 1M nodes those
contrasts were −1.3 and 0.0 pp. No enabled profile made a verified
low-to-high switch at 300k in the enriched validation sample. Each had
one high-to-low switch against frozen Neutral. The natural and enriched
replays measure different quantities. Higher disagreement at deeper
budgets did not establish a positive style effect. All four settings
missed the +8 pp development advancement criterion in the corrected
89-case enriched set, and validation had fewer than 80 cases.
[Detailed behavior and annotated positions](PERSONALITY.md#session-5c--useful-options-through-strong-replies)

Both profiles passed the 15 mandatory tactical decisions, including
5B's `12...fxe4` defense, at both biases. The broader independent
quality checks still identified strategic errors. In the natural
development sample, Zen Lines replaced **32.Rb5** with **32.Kf1**
in a rook ending. The same-work control found Rb5 and the preference
lost 142 and 192 Stockfish cp at its two check budgets. A deeper
Stockfish and matched-depth Arasan check agreed on direction. In a
second example, the wider traversal dropped an iteration and played
**19.h3** instead of **19.Qe1** at every bias. A separate Chess960 case
shows Zen Replies bias 2 losing 130 and 97 referee cp after castling.
The 300k natural validation rechecks found persistent losses greater
than 50 referee cp in 1/9 and 3/12 comparable changes for Replies,
and 1/18 and 2/19 for Lines. The high-budget medians were 0, 0,
−0.5 and 0 cp respectively. Some changed moves also improved objective
quality. The individual cases expose persistent losses that the medians and
mandatory suite miss.
[Adverse fixtures and independent lines](../benchmarks/session-5c/adverse-cases.json)

## Strength disposition

Zero tournament starts. The fresh 512-pair direct noninferiority lane
and both 60-pair Panda regressions stayed reserved. The direct
one-sided 95% lower bound strictly above −20 local Elo therefore remains
unestablished. There are no experimental game-level style, conversion,
defense, EAS, independent-opponent, slower-clock or variant-transfer
match estimates. The Chess960 probes and protocol checks give
position-level and correctness evidence. The Session 6 opening
reserve remained sealed. Preserve the strongest competitive control and
retain the two new modes as documented research instruments.

## Technical qualification

Release core, differential legality, 960 and standard perft, protocol,
ASan/UBSan, TSan and the pinned, credential-free lichess-bot wrapper
passed on the native Apple M2. Differential replay covered 13,893
legal sets, all 960 start divides and 148 special divides. Standard
startpos and Kiwipete totaled 4,865,609 and 4,085,603. Two clean
AppleClang Release builds matched each other and the frozen Zen Lines
binary. The local SDK-adjusted GCC 14.1 build passed core and reproduced
the Neutral signature. Release results for 48 cold mode/position
combinations matched ASan/UBSan, TSan and GCC in nodes, depth, score
and PV. The two local protocol fixtures reached mate at plies 25
and 27. These are integration fixtures.

The QA includes 1,000 raw-pipe sequences in each Release Neutral and
experimental run and both sanitizer builds. Nine deterministic rule
and endgame checks passed, including saving repetition, stalemate,
underpromotions and last-move mate before automatic draw. The 16 warm
returns matched frozen depth, work, scores and PV at 1T/2T and MultiPV
1/3. A further eight warm returns exercised the new policies at depth
five or more, then returned to Neutral on standard and Chess960 with
the same cold result. Active search changes drained exactly one old
result before applying the next objective request. Native Pi performance
and sustained on-host qualification remain Session 6 work.
[Reproduction and scope](BENCHMARKING.md#session-5c--independent-alternatives-and-root-policy-replays) ·
[Protocol](UCI.md#session-5c-experimental-root-options)

## Cost and next decision

Five alternating serial M2 batches after warm-up used the same 32
boards and 300k requested nodes per search. Completion-depth sums
and throughput below describe the finished iterations.

| Configuration | Batch wall | Completed nodes/s | Depth sum | Peak RSS, 1T / 2T |
| --- | ---: | ---: | ---: | ---: |
| Frozen 4C | 1.682 s | 3.40 M | 251 | 34.00 / 34.52 MiB |
| Current Neutral | 1.685 s | 3.39 M | 251 | 34.06 / 34.56 MiB |
| Zen Replies 1 / 2 | 1.681 / 1.689 s | 3.54 / 3.50 M | 251 / 250 | 34.06 / ≤34.56 MiB |
| Zen Lines 1 / 2 | 1.677 / 1.676 s | 3.24 / 3.24 M | 241 / 241 | 34.08 / ≤34.56 MiB |

Wall time at the fixed cap varied by less than 0.5% from frozen 4C
at the medians. Zen Lines' zero-bias traversal also finished a depth
sum of 241. This gives a useful-depth cost despite similar batch wall
time. The working search state adds a 2 KiB per-root preference buffer
and, in Zen Lines, one saved PV per permitted root. It needs no network,
per-node persistent state, or change in hash size. The feasibility
evidence applies to native macOS and leaves Pi hardware results open.

The clock fixture returned 144/144 legal on-time responses per
profile across six controls with 20 ms simulated transport. Worst
remaining margin was 42.82 ms for Zen Lines and 44.76 ms for
Zen Replies. Stop p99/max was 0.53/0.94 ms in the Zen Lines nominal
lane and 0.45/1.55 ms with the explicit CPU competitor. Background
referee work was active. The serial Zen Replies run recorded
0.060/0.065 ms idle and 0.078/0.079 ms with the competitor.
These environments differ. No hardware or full-game clock claims
follow for the Raspberry Pi.

The ledger charges **0 tournament starts, 2.00 CPU-hours and 0.85
active host-hours**. The instrumented jobs account for about 1.77
CPU-hours. The rounded charge covers short commands, builds and
unmetered preparation. Remaining ceilings are 2,400 starts, 38.00
CPU-hours and 29.15 active host-hours. Raw referee evidence,
engine traces, comparisons and timings are under `.local/session5c`.
[Digests, exact replay summaries and cost ledger](../benchmarks/session-5c/manifest.json) ·
[Reproduction commands](BENCHMARKING.md#session-5c--independent-alternatives-and-root-policy-replays)

**Recommended configuration.** Use frozen `02a206b`, Neutral, Fixed, one
search thread, 32 MiB hash, 75 ms move overhead, MultiPV=1 and
pondering disabled. If a recognizably styled engine remains a release
requirement, the next useful experiment is independently reproducing
a set of defensible strategic trajectory labels and showing that an
affordable runtime predictor can select them at matched depth.
Only nine of 24 sampled alternatives received the defined objective
corroboration from both referees. Raising these weights or widening
more root searches would address a different problem. If shipping a
strong neutral engine is the immediate priority, frozen Neutral
can enter a separately approved Session 6 qualification.
