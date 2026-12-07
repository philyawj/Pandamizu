# Zen personality and productive patience

**Chop wood. Carry water. Play chess.** In equal positions Pandamizu should be willing to improve a piece and keep a persistent threat. When a sacrifice is the only route to a win, it should play it. When behind, it should keep counterplay and take a sound drawing resource. These are testable choices, not an instruction to exchange pieces, maximize game length or wait on the clock.

## Intervention

Freeze the strongest validated neutral build plus its clock policy and preserve an independently selectable Neutral mode. First try a deterministic root preference. At a completed iteration start with the neutral PV. Shortlist at most one additional plausible move from the previous iteration; use a small preallocated re-search budget (trial cap 10% of normal node/time allowance). Verify both at the same depth, with comparable exact scores or tight proven intervals. A failed scout returning alpha is **not** a second-place score. If there is insufficient time, unstable ordering, only a partial PV, a mate band or forced move, use the neutral choice. Measure the cost of even looking for a second move using a control with the extra search and neutral selection.

Start with an eligibility window of 8 internal cp on the HCE pawn=100 scale. Verify that 8 units corresponds to a small expected-score difference on training games grouped by phase; tighten or disable where calibration or deeper-search agreement is poor. Trial separate positive and negative score strata. A WDL model trained with independent outcomes may later bound predicted score loss (initial target ≤1 percentage point). Close estimates are uncertain even with full windows; the test is a risk limiter, never a tactical proof.

Within this set prefer the move whose score held up across completed iterations and whose best opposing reply leaves fewer *verified* forcing threats against our king. Count legal checks and credible threats after the local PV reply, restricting computation to the shortlist. Calibrate against deeper neutral replies on disjoint positions; raw check counts include losing moves. With a stable advantage, trial a secondary preference for a transition to a held or winning ending with lower king exposure and preserved conversion. When worse, retain forcing counterplay or a verified repetition. Suppress the preference where the neutral PV is a forced win, a single saving move, a verified tablebase outcome if available, or the margin to the next move exceeds the gate. Keep scoring deterministic and do not insert style bonuses into TT entries or reported cp.

Avoid global contempt or asymmetric material valuation in v1. A draw against a stronger opponent and a squandered advantage look identical at the scoreboard. Keep draw=0, search available claims and allow better continuations. If later proposing root-color asymmetric HCE, declare the cache invalidation/key implications, test color reversal and effects on both attack and defense, and run a separate match. Neutral terms already value structure and shelter; scoring them again on every node risks double counting. Test one preference at a time, record activation by phase, and remove a mechanism that seldom changes a decision.

## Measurement independent of opponent and strength

Freeze a 240-position probe before choosing constants. Use 40 distinct positions per stratum: equal quiet alternatives, pressure with no forcing win, advantage with optional exchanges, worse with drawing resources, tactical sacrifices/only moves, and defensive king threats. Balance moving color, material and phase; include disjoint 960 positions in each where feasible. Split development and final probes by game/family. Annotate neutral best and candidate alternatives with fixed deeper independent referee analysis at identical nodes, include a second opinion on disagreements and exact small endings where available. Pin referee binary, node budget (start 200k, repeat disputed cases at 1M), hash, threads and score scale. Blind mode labels in review. Positions copied from earlier failures belong to regression/development, not fresh validation.

| Observable | Denominator and measurement | Interpretation |
| --- | --- | --- |
| Exposed-king choice (primary) | Same pre-labelled equal-score opportunity in both modes; count choice with a verified forcing reply into own king zone. Compare paired choice proportions, bootstrap by source game. | Target ≥10 percentage points fewer exposed choices on eligible cases and interval excluding zero. Always report count eligible and discordant. |
| Persistent pressure/activity | Eligible quiet middlegames: retention over next 4 own turns of a credible passed-pawn advance, open-file entry, or attack on a weakness while evaluation holds. Code a blind rubric and audit a sample manually. | Detect the passive mode that merely locks up its own position. |
| Weak pawns, simplification | Count new isolated/backward or doubled weaknesses per eligible pawn-structure decision; count voluntary queen/piece trades when ahead by a preregistered referee band. Compare resulting score, conversion and defending activity. | A forced recapture or a drawn pawn ending must not look like good simplification. |
| Sacrifice quality | Material invested ≥1 pawn beyond immediate forced recapture (sustain for 4 plies); annotate forced sequence, compensation and eventual result. Report sound sacrifices chosen / sound opportunities, and unsound sacrifices / eligible decisions. | Long sacrifices and nonmaterial threats require deeper review. Missing a winning sacrifice is a failure. |
| Outcome and safety | Conversion of advantages (referee ≥+150 cp), saves from ≤−150, draw rate by initial evaluation and opponent, game length by result, flags, mate misses and tactical/ending suite changes. | Publish confidence intervals and raw transitions. Increased draws or longer games alone are ambiguous. |
| External comparison | Run the same EAS version on matched pooled PGNs, broken down by opponent, color, openings and clock. Report wins, sac wins, short wins and material-classified bad draws even when EAS is unavailable. | Win-conditioned selection, pool-relative length and adjudication can change the score with identical policy. Low EAS is not an optimization objective. [EAS scoring](https://www.sp-cc.de/files/eas_scoring_explanation.txt) |

For matches use the same openings and color assignments for each mode vs each fixed opponent. Direct Zen–Neutral and neutral-vs-neutral controls answer different questions. Replay the *same FEN* under both modes to remove different trajectories. Report opportunity counts by stratum, conditional differences and whole-game/family intervals. Define the eligible pool before seeing mode choices; a tiny pool leaves distinctiveness unresolved. Treat secondary metrics as exploratory. Keep clock experiments factorial (Neutral/Zen × fixed/adaptive time with identical opponents), then lock the selected policy before the held-out comparison.

## Provisional promotion criteria approved for development

Require zero new failures on forced wins, only defenses, stalemate and perpetual checks. Report regression in conversion or defense with interval even if style metric improves. Independently require the predeclared direct lower bound above −20 Elo and the held-out panda leads in [Benchmarking](BENCHMARKING.md). Do not infer equivalence from an inconclusive match. If both objectives cannot be established, present Neutral alongside each nondominated Zen candidate with paired style change, direct strength interval, clock losses and compute spent. Owner selects a tradeoff or keeps Neutral as default. An insufficient sample is a reason to reserve judgment, not to silently expand the budget.

## Session 5 observations

**Retain Neutral.** Z1 changed zero decisions relative to Verify and
Neutral in each 120-position half at 100,000 nodes. Every half contains
20 positions per stratum, 60 per moving color and 12 Chess960 positions.
Each FEN comes from a different archived development opening. Strata
are sampling indications from played moves and scores. Only the
independent analysis establishes an opportunity. In particular, the
historic draw label alone cannot establish a sole saving move.

The primary exposure definition required an immediate best checking
reply on a close referee PV, with agreement at 200k and 1M nodes;
disputed standard positions required agreement with Arasan. Disputed
960 labels were excluded because the pinned Arasan has no UCI_Chess960.
The resulting pool contained one verified mixed opportunity per half.
Final exposed choices were 1/1 Neutral, 1/1 Verify and 1/1 Zen. The
paired observed reduction was 0 pp with zero discordances. One family
cannot give an informative population interval (the conservative
possible range is −100 to +100 pp). The ≥10 pp target with an interval
excluding zero was missed. The sample permits very little inference
about other definitions of practical king danger.

* In development game 316 (activity confirmation), after White's
  **40.Kc3**, Black has **40...Rc1+**. The referee gave **40.Ke4**
  equality as well. All three modes chose Ke4. Neutral already avoided
  the exposed choice.
* In validation game 460 (same tournament, independent family),
  **68.Re3** allows **68...Rd8+**, while **68.Re6** allows **68...Kg5**.
  Both scored −3 Stockfish cp at 1M nodes. All three modes chose Re3.
  This was a genuine missed opportunity under the primary definition.

Since the moves were identical, all action-conditioned secondary
differences were zero on these FENs. On validation, 79/120 chosen
moves had a top-three referee PV. Among eligible quiet/pressure lines
with four reported own turns, 2/12 kept an advanced passed pawn or
advanced open-file rook throughout. The 21 pawn moves created no new
doubled or isolated pawns. Seven of ten reviewed advantageous exchange
positions started with a capture and recapture. Nine of 65 sufficiently
long lines had a material deficit of at least one pawn sustained for
four plies relative to the root. Eight of those nine started within
10 referee cp of best. These are limited PV proxies. Backward pawns,
sacrifice compensation beyond the PV and save/conversion causality
remain unresolved. The tactical sampling stratum had 0/40 changes
across both halves. No observed move illustrates a successful style
substitution.

The first color-reversed direct match pair illustrates the difference
between game divergence and a verified style decision. The two games
followed the same 38 plies. In the shared position
`2r1kb2/6r1/Q1p1bp2/3q4/3P1p2/1P3N2/PB3RpP/2R3K1 w - - 0 20`,
Zen/Fixed played **20.Re1** (+35 at depth 7), while frozen Neutral
played **20.Nh4** (+25 at depth 6). White lost the first game and drew
the second. The players completed different depths with different
search histories. The paired game scores alone cannot attribute this
divergence to the root preference.

## Session 5B · in-tree personality experiments

The owner authorized expanding beyond the historical Session 5 root
verifier. The experiments use original evaluation terms within the
ordinary search. Supported activity values shared access and defended
central footholds for both players. King resilience penalizes pathways
to the root mover's king through pawn gaps. The latter can lower the
estimated value of continuing relative to an available draw in some
positions, even though rules and draw scores stay fixed. That matters
when interpreting savings, conversion and repetition. Direct evidence
on those game outcomes would be required before competitive use.

The development decision required 15% different moves at 100k nodes
and 10% at 300k nodes plus directional activation on independent
opportunities, no new mandatory failures and an acceptable search cost.
The two archived natural samples contain 120 positions per half.
Each split uses unique opening families, and each hypothesis has its
own archive. These are fixed-work results on the sampled game mix.

| Candidate | Development changes at 100k | Development changes at 300k | Mandatory tactical replay |
| --- | ---: | ---: | ---: |
| Supported activity 1 | 6/120 (5.0%) | 14/120 (11.7%) | 14/15 |
| Supported activity 2 | 13/120 (10.8%) | 13/120 (10.8%) | 14/15 |
| King resilience | 11/120 (9.2%) | 12/120 (10.0%) | 15/15 |
| Frozen Neutral | reference | reference | 15/15 |

One adverse decision repeats across both supported-activity strengths.
In archived 4C activity-confirm game 429, Black to move at
`r2qk2r/1b1n2pp/2pb1n2/3p1p2/pP1PP3/B1Q1P2N/P2NB1PP/R4RK1 b kq - 0 12`,
Neutral and king resilience played **12...fxe4**. Both supported-activity
settings chose **12...Nxe4**, allowing **13.Nxe4 fxe4 14.b5**.
The independent referee ranked the pawn capture as the mandatory
choice at both budgets. The knight capture received −377 and −415
referee cp on the two exact restricted searches. The practical lesson
is to track necessary active decisions even when a candidate changes
few moves. This replay used an archived position and did not play a
new game.

One favorable move change in development 4C continuation-confirm game
325 came after **21.Qd5+** by Neutral versus **21.Qf3** by both activity
strengths in the position
`r3q1k1/p2b4/3p1bN1/2p5/2PpQ3/P7/5PPP/1R3RK1 w - - 0 21`.
The forced referee difference favored Qf3 by 91 and 94 cp. This is an
example of a quiet alternative preserving objective value. The
position-specific evidence alone cannot establish a persistent
preference or its cause across other games.

The historical Session 5 exposure statistics remain as recorded above.
Session 5B's enriched endpoints use prespecified relative support or
legal king access measured on independent referee PVs, with matched
budgets and a narrow score band. That qualification uses whole
opening families. Descriptive exposure changes on equal-quality
changed moves use the older immediate-check idea as a secondary
measure. Both proxies can miss threats outside the reported PV.

### Natural-frequency validation

| Locked profile | 100k nodes, different moves (Wilson 95%) | 300k nodes, different moves (Wilson 95%) |
| --- | ---: | ---: |
| Supported activity 2 | 10/120, 8.3% [4.6%, 14.7%] | 11/120, 9.2% [5.2%, 15.7%] |
| King resilience | 8/120, 6.7% [3.4%, 12.6%] | 8/120, 6.7% [3.4%, 12.6%] |

Of the supported-activity changes, six at 100k and four at 300k
occurred at the same completed depth as Neutral. The corresponding
counts for king resilience were five and five. Cold TT, one thread
and identical node caps isolate the evaluation setting. Changes in
completed depth reflect a different tree, so the matched-depth subset
helps interpret the result. Both candidates influence move choice,
with disagreement below the recognizability requirement at both budgets.

The last-exact-iteration referee replay found median changes of +20 cp
at 100k and −1 cp at 300k for the supported-activity validation choices,
relative to the corresponding Neutral move at 400k referee nodes.
One validation change at the 300k engine cap was worse by more than
50 referee cp at both independent budgets. On development king
resilience, the corresponding medians were −3 and −21 cp, with
two and three persistent adverse moves respectively. One development
position in 4B's slower lane illustrates the risk. Zen Defense chose
**Bh6** where Neutral chose **f4**. The difference was −212 and −208
referee cp across the two budgets. These differences describe only
changed choices and the sampled referee continuations. They do not
estimate expected score or local Elo.

### Enriched validation

Supported activity's first independent pass found one development
and two validation opportunities across 218 screened positions per
half. The additional candidate-blind per-family screen checked 3,937
more development and 3,853 more validation positions. It produced
39 and 52 eligible families in total. At 100k nodes, both development
intensities chose the prelabelled high move on 2/39, the same as
Neutral, with zero favorable or reverse discordances. In validation,
the higher intensity chose 13/52 versus 12/52 from Neutral. Three
choices moved toward the endpoint and two moved away. The +1.9 pp
effect had a paired 95% interval of −5.8 to +9.6 pp and exact
p=1.00. Both modes chose an option outside the deep referee shortlist
on 13/52 positions. Such moves receive no credit in this endpoint.

In 4C direct game 209's position
`4r1k1/3b4/2p1p1p1/q1N1Pp1p/1bBPpP1P/1P4P1/5Q2/1R4K1 b - - 10 28`,
Neutral selected **28...Qa7**, while supported activity selected
**28...Bc8**. Both scored +5 cp on the 400k multi-line referee replay.
Supported access over the three PV snapshots was 0, 3, 4 after Qa7
and 7, 3, 4 after Bc8. The bishop retreats while keeping the queen
on a5 and allowing the other bishop to trade on c5 in the reported
PV. This family counts as one favorable discordance, alongside
two other favorable and two reverse decisions.

King resilience yielded eight development and 13 validation
opportunities after screening 2,705 and 2,659 positions. Each mode
chose the high move on 1/8 in development and 1/13 in validation.
Five validation moves changed, with zero favorable or reverse
discordances on the primary endpoint. The conservative paired
bounded-mean 95% interval is −75.3 to +75.3 pp and exact p=1.00.
Outside-shortlist choices increased from one to four. The enriched
sample missed the required 40 cases and the observed effect was 0 pp.
The five disagreements in this enriched set cannot represent ordinary
play. The independent natural rate was 8/120 at the same node cap.

Both 100k natural-frequency validation comparisons supplied some
same-depth differences but too few moves in the intended direction to
establish the distinct personality. The improved sample size for
supported activity makes the directional finding clearer. Further
work should first assemble a larger library of independently
verified alternatives spanning more than one credible reply per move.
Then test an intervention that can demonstrate improvement in both
tactics and sustained positional choices before running strength
confirmation.

King resilience's validation exact-score medians were 0 cp across
seven comparable changes at 100k and +27.5 cp across eight at 300k.
The latter group contained one persistent gain and one persistent
loss above 50 cp. In 4B direct game 30, **7...Re8** held the
h-pawn in place, while Neutral played **7...h6**. The referee
estimated +519 versus +297 cp at matched depth 20. In 4B
mobility-confirm game 23, Zen Defense's **14.c5** scored −420
versus −369 for Neutral's **14.O-O-O** at the higher referee
budget. In the secondary checking-reply proxy, the candidate reduced
checks on one of one independently comparable changed choices at
300k, with none at 100k. Supported activity had no checking-reply
change in three comparable cases at each limit. These denominators
are too small for a reliable broader exposure estimate.

The registered enriched endpoints were orthodox. The 4C Chess960
archive used for the R1 source had already contributed its families
to the Session 5 probe, which R1 excluded. R2's natural split
included five development and six validation Chess960 positions.
The full protocol and move-generation tests separately exercised
Chess960. This sample cannot establish recognizability or strength
transfer for the variant.

## Session 5C · useful options through strong replies

The behavioral unit is a choice between competitively evaluated
continuations. Favor the one that leaves more usable resources or
restricts the opponent over more than one plausible reply. The
independent rubric counts persistent pressure and minor-piece
freedom, subtracts opponent pressure and access, and records isolated
pawns. It accepts forcing candidates and separates pressure from
move type. A high label requires consistent mean and worst-reply
advantages across two referee budgets. Independently evaluated
natural positions measure incidence. An augmented enriched sample
measures direction when the type of choice is present. The rubric
does not directly prove sustainable advantages beyond the sampled
lines or model an opponent's probabilities.

Zen Replies takes a shallow cross-reply forecast. Zen Lines examines
a longer actually searched path, with a same-work objective control.
Both root selectors use ordinary Neutral estimates to limit the
immediate objective concession. These internal estimates can miss
a tactic at the completed depth. Wider search can lose an iteration
even when it never selects a style alternative.

### Representative positions

- **Forcing play can serve the rubric.** Black to move in 4C
  king-confirm game 65 at
  `r4rk1/7p/pp6/3P2Pp/3P4/Pp6/1P6/R4RK1 b - - 0 25`.
  **25...Rxf1+** scored +1 cp in both root probes, compared with
  +7 and +13 for **25...a5**. After either **26.Rxf1** or
  **26.Kxf1**, Black's remaining rook can contest a file or take
  the white d-pawn in the sampled continuations. After ...a5 the
  samples allowed **26.d6** or **26.Rac1**, and the forward d-pawn
  and competing files left Black fewer usable resources by the
  rubric. All 300k profiles chose **25...Rad8**. The example illustrates the endpoint on a forcing alternative.
- **A directional change with a limited comparison.** In 4C
  king-confirm game 83 at
  `r5rk/3nq2p/4bp2/p2p1p2/P1pPpN1P/2R1PPP1/2PN4/Q4R1K w - - 3 21`,
  Zen Replies at bias 2 played **21.Qa3** at 300k, where frozen
  Neutral played **21.g4**. The queen offers switches toward the
  third rank. The verified reference contrast was Qa3 versus
  **21.Kg2**, which yielded lower sampled access at both budgets.
  It is a high-move transition under the endpoint. The contrast
  itself supplies no trait ranking for g4. The engines completed
  depths five and seven, adding a plausible work confound.
- **A different search tree can appear to be personality.** Black
  to move in 4C continuation-confirm game 50 at
  `rn1qk2r/pbp2ppp/3bpn2/3p4/RP1P3P/2P1PN2/5PP1/1NBQKB1R b Kkq - 0 4`.
  At 300k, Zen Lines chose the labelled **4...c6**, preparing
  central support, while frozen Neutral played **4...Nbd7**.
  Both Zen Lines biases and the zero-preference control chose c6
  at depth four, one ply less than Neutral. It is a change
  associated with widened search, without evidence of a
  trajectory preference in this position.
- **A preference can make a strategically inferior move.** At
  100k in 4C king-confirm game 53 at
  `3r2k1/7p/5p1p/2Rpp2P/1n1pPP2/1P4P1/3NK3/8 w - - 2 32`,
  Zen Lines at both biases played **32.Kf1** at the same completed
  depth as its ablation's **32.Rb5**. Stockfish scored Rb5 at
  equality at both budgets and Kf1 at −142 and −192. The latter
  leaves **32...f5**, and **33.Rb5 Nc2 34.exd5 Ne3+** gives
  Black active counterplay. At 300k, the widened bias-zero
  search in the same case chose **32.Kf3** (−342 and −442 cp
  relative to Rb5), while the two preferences restored Rb5.
  The two mechanisms can help or harm on the same board as
  search depth changes.
- **Castling can increase practical danger.** At 300k on a
  position from the 4B Chess960 transfer lane at
  `1r1krnqb/p1p2p1p/1nb5/1p2p1p1/1P1PP1P1/1N3B2/P1P4P/BR1KRNQ1 b EBeb - 0 8`.
  Zen Replies at bias 2 chose **8...O-O-O**, while Neutral and the
  lower bias chose **8...Ng6**, all at completed depth five.
  Both permit **9.d5**, with the castled line facing White's own
  queenside castle and **Nc5** in the sampled continuation. The
  independently forced scores were −316/−300 versus −186/−203.
  The stronger preference's four internal cp difference hid a
  persistent objective loss of 130 and 97 referee cp.

These are positions from archived games replayed under experimental
modes. Whole-game style needs matched experimental games on fresh
starts and a separate trajectory analysis.

A third 3.2M-node Stockfish replay put the Chess960 castle 121 cp
below Ng6 and Kf1 196 cp below Rb5. Arasan at matched depth 12
also put Kf1 below Rb5, by 249 Arasan units. In the **19.h3**
case the higher Stockfish run confirmed a 116 cp loss relative
to **19.Qe1**, and Arasan independently preferred Qe1. Its
absolute score scale differs. The recorded positions include their
game prefixes. [Regression cases](../benchmarks/session-5c/adverse-cases.json)

### Repaired validation results

The strict range-separation rule found 37 enriched validation
opportunities. The main worst-reply and mean rule verified 76,
including eight cases whose high move was a capture, check or
promotion. The natural validation sample had 12 qualifying positions
among 160 (7.5%, Wilson 95% 4.3–12.7%). Keep both counts. Enrichment gives more contrasts per
replay and does not estimate incidence in ordinary play.

| Experimental profile | Natural changes, 100k / 300k / 1M out of 160 | 300k enriched change in high choices [95%] | 1M enriched change in high choices |
| --- | ---: | ---: | ---: |
| Zen Replies 1 | 8 / 9 / 13 | 0.0 pp [−31.2, +31.2] | −1.3 pp |
| Zen Replies 2 | 14 / 12 / 20 | −1.3 pp [−32.5, +29.8] | −2.6 pp |
| Zen Lines 1 | 12 / 18 / 19 | +2.6 pp [−3.9, +9.2] | +1.3 pp |
| Zen Lines 2 | 11 / 19 / 19 | +1.3 pp [−5.3, +9.2] | +2.6 pp |

Zen Lines' high-choice counts at 300k were 13 and 12, compared
with 11 for Neutral and 14 for the same-work objective control.
Its apparent advantage over Neutral came from the changed search
workload. Against that ablation, Zen Lines had one favorable
transition and two reversals at bias 1, and one favorable and
three reversals at bias 2. Neither Zen Replies setting showed a
positive shift. At 300k no candidate moved directly from the
prelabelled low choice to the high choice. A high choice can replace
an unlabelled move without establishing the trait difference between
those actual two moves. This sensitivity analysis makes the
practical limits of the high-choice endpoint visible.

The combined evidence distinguishes three bottlenecks. The
referees do not always agree on objective proximity. Pandamizu
already sees many of the same-depth near alternatives on its
own scale, where neither preference identifies them reliably.
Widening the tree adds computation and changes which iteration
finishes. A more reliable preference needs to solve the first two
before spending more time on the third. Stronger weights on
these scores lack an empirical case.

## v1.0 disposition

The owner deferred Zen after Sessions 5–5C. The v1.0 candidate uses
the 4C Neutral evaluation, objective search and Fixed clock policy.
The original experimental sources, manifests, decisions and adverse
fixtures support future research from the same evidence. The historical
style and strength gates still apply to the experiments that proposed
them. [Release architecture](ARCHITECTURE.md#v10-release-candidate)
