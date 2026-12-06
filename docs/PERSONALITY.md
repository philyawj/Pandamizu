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
