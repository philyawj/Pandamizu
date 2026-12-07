# Approved initial architecture

**Chop wood. Carry water. Play chess.** The first release should spend most of its limited resources on one well-ordered search. Keep the neutral engine independently usable for analysis, regression testing and as the control for Zen. The research behind these choices is in [Research](RESEARCH.md).

## Boundaries and data ownership

| Component | Contract | Ownership and lifetime |
| --- | --- | --- |
| Protocol controller | Parse one complete line, validate against current board/options, submit immutable SearchRequest, serialize info/results | Sole authority for active generation and protocol output. Input remains serviceable while search runs. |
| Game position | FEN/startpos plus actual move history → validated position, rule counters, earlier keys, Chess960 rook origins | Controller builds a replacement off to the side and commits only after the entire move list succeeds. |
| Position / StateInfo | Generate legal moves, apply(move, undo), undo(move, undo), attackers(square, occupancy) | Search-local mutable board, fixed-size per-ply undo and move buffers. No heap allocation in the recursive path. |
| Search request | Snapshot of position, reversible history, root mask, clock/limits and options | Independent of subsequent input. Monotonic start and immutable search ID. |
| Search session | Iterative deepening, completed root lines, live cancellation, ponder phase and time budget | One coordinator, optional helpers, per-worker history, stack and board. Only completed coherent results published. |
| Evaluation | position and per-ply incremental state → deterministic side-to-move score; full rebuild for validation | Neutral, independent of GUI, clock and personality. Dispatch once per evaluator variant outside hot loops where practical. |
| Root policy | Comparable completed scores/PVs, rule state, style and remaining budget → legal root choice | Root-only decision. Store neutral bounds in TT; style display reports the actual chosen line and searched score. |
| Clock | Limits, monotonic now, work/stability signals → continue, finish iteration or abort | Hard bound takes priority. Inject fake clock in tests. |
| Harness | UCI subprocess plus match manifests → PGNs, transcripts, metrics, paired outcomes | Development-only Python and fastchess. No runtime network, Python, or book dependency. |

## Position and legality

Use FIDE articles 9.2, 9.3 and 9.6 for repetition and move-count fixtures and Guidelines II.3 for Chess960 castling. An independent library oracle is a cross-check; keep hand-derived fixtures for cases where both generators might share an assumption. [FIDE Laws of Chess](https://handbook.fide.com/chapter/e012023)

Use 64-bit bitboards per piece/color plus side occupancy and a 64-square piece array for lookup. Fix square numbering A1=0, side-to-move and integer widths at the serialization boundary. Use C++20 bit operations, precomputed leaper/pawn attacks and a reference ray walker. Start portable. Benchmark compact occupancy-indexed sliding tables against the ray implementation on both ARM targets before choosing a fast path. x86 BMI2/PEXT and host-native compiler flags cannot be deployment assumptions.

Pack from, to, promotion and special-move kind in a small value type. Internally encode castling with the entitled rook origin to disambiguate an ordinary king move. Store each right as a rook square. On castling remove both movers before placing either on c/d or g/f. Handle stationary king/rook, swapping squares, transit attacks and newly exposed rays with the correct occupancy. On en passant remove the captured pawn before testing discovered check. Mask EP out of the **repetition** key unless a legal capture exists. Preserve FEN state separately for serialization. Verify king captures are never generated. Moves must round-trip through both wire encodings.

Undo records previous rights, EP target, halfmove, key, captured piece/square, previous evaluation increments and fullmove as needed. Update all duplicated representations through the same move primitive. A deterministic fixed-seed Zobrist includes side, pieces, effective EP and castling rook origin. Compare against rebuild on random playout/rewind. Keep game and search histories contiguous logically; a FEN cannot reconstruct positions before it. Null moves mark a search-only barrier, cannot create repetition claims, and never advance the real game history.

## Search and rules

Use iterative deepening, fail-soft negamax/PVS, deterministic tie ordering, separate PV storage and a legal fallback picked before any cancellable deep work. Search first child full-window, later children with a scout; re-search a promising bound before comparing root scores. At interruption discard the unfinished iteration. Quiescence starts with tactical moves/promotions, all evasions when checked, no stand pat in check, explicit stalemate detection even with no captures. Guard maximum ply with legal terminal handling and bounded evaluation. Preserve mate distance across ply with mate-score normalization on TT read/write.

Detect mate/stalemate before rule draws where precedence matters. Handle dead material conservatively (e.g., bare kings, lone minor vs king, bishops all on one color with no other material). Two knights against a king can reach a mating position. Treat fivefold/75 moves as automatic with last-move mate precedence. Model threefold/50 moves as an available draw floor including a valid intended move, allowing a better continuation. Return a legal board move at a live root; the client owns claims/offers. Give path-repetition cycle shortcuts their own search semantics, with no history-independent exact TT score. Test losing/winning alternatives on the same board under different histories.

Use a fixed-size clustered TT, power-of-two index and generation aging. Initial compact entry target 16–32 bytes including verification key, move, depth, bound, mate-normalized value and generation. Prefer empty, old or shallow entries. Verify full key in the initial design. Rule counters and reversible-history identity gate score reuse (start conservatively with an incremental history signature, reset at irreversible boundaries). Position-only matches may supply a legal ordering hint. Keep qsearch/main depth domains distinct. Keep searchmoves, excluded-move and reduced-root results out of unrestricted exact entries. A stopped score is never a bound. Report occupancy sampled from the current generation.

Advance from TT-first + simple captures to staged captures/good quiets/bad captures. Add SEE ordering, bounded history, aspiration with progressive widening, then conservative LMR for late quiet non-checking moves with full-depth verification on improvement. Introduce null move only at eligible non-PV nodes with non-pawn material outside check and away from mate scores, forbid successive nulls, and verify deep fail-highs. Test pawn and low-material zugzwangs. Try reverse futility and shallow futility separately. Protect checks, promotions, PV and forced evasions. Singular extensions, ProbCut and large correction histories have dependencies on calibrated scores and stable ordering; their cost ranks behind testing the fundamentals.

## Neutral evaluation and scoring

Start with tapered middlegame/endgame material and square tables plus phase interpolation clamped after promotions. Add passed/isolated/doubled pawns, activity/mobility, bishop pair, rook files, king shelter and king activity one family at a time. Bound king-danger terms by attacking force and phase. Give an attacked piece tactical verification before enlarging a static penalty. Test vertical mirror + color swap, material monotonic sanity on quiet controls, promotion and make/unmake parity. Use internal units roughly pawn=100, separate mate band and draw=0. Search/eval margins must be retested if the scale changes. Fit score→outcome per phase against disjoint played games before advertising WDL. Neutral deterministic fixed-node single thread is the reproducibility reference.

NNUE can later consume dirty removed/added features and a worker-local accumulator stack, with lazy full refresh on king-bucket transitions. On 256 lanes two int16 perspectives take 1 KiB per saved ply. Require bounded allocation, deterministic scalar/SIMD agreement, overflow checks, checksummed local weights and explicit error on incompatible format; retain HCE as an offline alternative. Gate adoption on Pi RSS/latency and timed strength as well as fixed-node quality. See the [weight comparison](RESEARCH.md).

## Concurrency, footprint and portability

One input path and one search worker at Threads=1. Coordinator exclusively orders lines from immutable result snapshots and generation IDs; a worker cannot print directly. Wake a condition variable for stop, ponderhit and shutdown. Never wait for input while holding the lock required to cancel a search. Drain and join before hash resize or board replacement. For Threads>1 start with root splitting. The coordinator searches the first move, then assigns the other legal roots once per depth to idle workers. Each uses a board copy, private stack/history and TT shard from the one configured total Hash. Return full-window root scores and legal PVs to the coordinator at a barrier. Publish the new depth only when its required roots finish. A stop wakes all workers and falls back to the last complete iteration. This gives helpers useful, auditable work and avoids shared TT races, at the cost of duplicated subtrees and less pruning than serial PVS. Compare timed scores and node use at 1T/2T; consider synchronized shared clusters only if measured duplication justifies the complexity. C++ data races on speculative TT reads are invalid. TSan plus stress is a release requirement where supported.

Default 32 MiB total hash, Threads=1. Target ≤64 MiB engine RSS with HCE on that setting and ≤8 MiB incremental per helper, log peak including allocation during resize. Free old storage before growing or reject size safely with a working fallback. Clamp advertised maxima to tested sizes. Target CMake, Clang/GCC, fixed-seed tests, no mandatory ISA above baseline AArch64. Test portable Linux x86-64 too. Release builds pin compiler, SDK/sysroot, flags, source ID, build path mapping and artifact hashes; compare two clean builds per target. M2 throughput does not establish Pi latency. On real Pi record model/RAM, OS bits, cooling/governor, frequency under load, throttling, RSS and competing services. Shared Pi uses one active game, one worker and ponder off by default.

## Productive time management

A monotonic clock tracks search elapsed and *chargeable own-clock* time separately. Convert all UCI milliseconds with checked arithmetic. For a first experiment let usable be max(0, own time minus measured engine overhead and a small reserve); divide by a bounded moves-to-go estimate (try 30 in sudden death), add a fraction of the increment, clamp to usable. Start hard limit at min(usable, 3 × soft), with explicit movetime as an additional ceiling. An exhausted clock returns the legal fallback immediately. Near a deadline bound polling by elapsed time and check before expensive root/evaluation work. A time-critical input can arrive between nodes.

At iteration boundaries record PV-head changes, best-vs-next verified score gap, root effort fraction, score drops, last iteration cost and growth. Trial a bounded soft multiplier (initial range 0.6–1.6) and skip starting an iteration unlikely to finish. Reduce spend on forced moves, spend more to resolve unstable positions, never exceed hard limit. The wrapper already subtracts transport/setup overhead; measure that separately from the engine's dispatch/stop reserve. Optimize actual score and flags with a full game clock. A high average think time is no goal. See [UCI](UCI.md) for accounting on ponderhit.

## Session 2 implementation

The board uses one packed 16-bit move format, a 64-square mailbox and
piece/color bitboards. Sliding attacks clip precomputed rays at the nearest
occupied square using portable C++20 bit operations. Legality checks project
the move's occupancy and remove a captured enemy from the attack query before
applying any state changes. Castling stores the entitled rook's square and
checks transit and final occupancies separately. Search reserves history and allocates one move picker per ply before
entering recursion. The move-picker storage sits outside the worker stack. Undo snapshots preserve the incremental key and
tapered evaluation, including promotions and overlapping Chess960 origins.

The exact repetition key uses legal EP only. An ordered 64-bit signature
covers the reversible suffix, and the rule clock is stored separately.
TT entries occupy 32 bytes and four entries share a cluster. Score cutoffs
are used only for scout windows with matching board, history and halfmove
counter. Position-only matches can still order a legal move. Quiescence
has a separate search path and no TT entries. Search poses threefold/50-move
claims as an available draw and checks mate/stalemate before automatic draws.
Quiescence uses an early legal-move probe for stalemate and searches captures
and all promotions, or all evasions while checked. Main search emits the
last completed iteration and falls back to a legal restricted root on an
early stop.

The input/controller path owns the root and option state. A single worker
searches the immutable root/limits snapshot. Its output passes through the
controller's serialized generation-aware writer. Resource mutations drain the
worker before changing shared storage. Ponderhit sets the own-clock start
on the existing search control. Work limits park an unfinished UCI request
on a condition variable. The board, TT, iteration, and node count survive the
hit. Evaluation is incremental material plus original generated PSQT values
with a promotion-safe tapered phase.

The frozen code uses no selectivity beyond alpha-beta/PVS and quiescence.
The hash, tactical generator, complete-iteration protocol and score scale are
interfaces for Session 3 experiments. Retain a baseline binary independent
of the working checkout before any search, evaluation, or clock changes.

## Session 3 root analysis and concurrency

At MultiPV >1, each allowed root receives a full-window score at the same
iteration depth. Sort the completed lines stably and publish the top K.
With two workers, partition the legal roots by alternating index. Each
worker owns a board, PV array, move pickers, history and TT. The coordinator
joins at the depth boundary before reading helper results or writing info.
Both workers share cancellation and ponder-clock state. Finite node budgets
use a shared remaining count so unused work on one partition can be spent
on the other. One-thread analysis keeps a local counter. On interruption
both modes retain the last complete iteration. Single-PV, single-thread
search retains PVS across root moves. Splitting work by root can have poor
load balance and costs root pruning. Two-thread Elo and Pi scaling require
independent measurements.

The selected Session 3 source at `618291c` retains the frozen v0
single-PV search and incremental material/PSQT evaluator. The three
timed search candidates missed promotion. Their source commits and
mechanism measurements remain in the [experiment register](EXPERIMENTS.md#session-3-promotion-decision).
The default 32 MiB TT is one allocation split into disjoint ranges when a
second worker is requested; switching thread count at the same hash size
clears and repartitions the existing allocation.

## Session 4 exact-work quiescence path

Quiescence uses its generated tactical list as proof that a legal move
exists on the continuation path. If the list is empty and the king is
safe, an early quiet probe distinguishes a live position from stalemate.
In check the generated list includes every evasion. Stand-pat and maximum
ply exits still require a legal-move probe. Automatic draws can return
without generation when the king is safe, and require mate precedence
when checked. This changes no move list, ordering, evaluation, repetition
rule or search window. The 32-position fixed-depth and fixed-node
comparisons preserve visited work and PV. A restricted depth-one fixture
forces stalemate and mate to occur specifically inside quiescence.

## Session 4 validated search and evaluation

Single-thread Neutral uses a per-search, per-worker 16 × 64 quiet
history table keyed by moving piece and destination. A quiet beta
cutoff increases the score by capped depth squared with a saturating
update. The table orders the quiet stage after the legal hash hint
and tactical stage. Capture and quiescence ordering keep their prior
behavior. A fresh search owns a fresh table.

Late quiet moves receive a one-ply reduced scout from the fifth move
on eligible one-centipawn windows at depth three or more. Skip checks,
evasions, captures, promotions, castling, mate-band windows and
intended-claim situations. An alpha improvement triggers a normal
full-depth scout. The ordinary PVS full-window retry still handles
improvements that require a PV. The unpruned reference-search path
exercises shared move generation and evaluation without reductions.

Guarded null probes run at depth four or more in eligible scouts,
with static evaluation at or above beta, at least two friendly
non-pawn pieces plus a pawn, a safe king, fewer than 80 halfmoves
and no nearby intended claim. A synthetic pass expires en passant,
changes the side/key, and starts a separate reversible context.
Undo restores the exact preceding state and history. Further null
probes stay disabled within the probe and its verification search.
At depth six or more, a fail-high must survive a reduced search on
the actual board. That verification's temporary PV is cleared before
resuming at the original ply. A successful null cutoff returns beta.

Pawn structure caches middlegame and endgame contributions in State.
A frontmost pawn earns a rank-scaled clear-corridor bonus, with a
quarter-weight middlegame contribution. Isolation costs 12/8 cp and
each rear pawn of a doubled file costs 12/16 cp. Pawn moves and pawn
captures rebuild the signed cache, and Undo restores it. The movement
term remains in the original PSQT. The work-preserving quiescence
path and these promoted changes run through the existing serial and
split-root entry points.

## Session 4B neutral mobility

Evaluation extends the cached material, square and pawn terms with
tapered piece mobility. Count the reachable destinations for each
knight, bishop, rook and queen using the existing leaper masks and
occupied sliding rays. Exclude friendly occupancy and squares enemy
pawns attack. A piece's pinned status and non-pawn attacks do not
enter this positional count. Search continues to verify legal moves
and tactical safety. Midgame/endgame weights in centipawns per
destination are 5/3 for knights, 5/4 for bishops, 3/4 for rooks and
1/2 for queens.

The evaluator computes reach from the current position. State and Undo
carry no additional mobility fields, and both worker modes call the
same symmetric tapered score. This increases per-node cost, especially
at quiescence stand-pat. A future attack-derived term can reuse the same
reach calculation. A cache or a faster ray representation would need
exact per-position score parity and measured timing benefit on ARM.

## Session 4C sliding attacks

Move generation, legality and mobility use the same slider attack
functions. Three 64-entry bitboard arrays represent each square's
file and diagonals, excluding the origin. Each line has at most
one bit per byte. Reverse the byte order to compute the opposite
direction with the same unsigned subtraction, then mask back to
the line. The first blocker remains in reach. Horizontal ranks
use a 512-byte table indexed by origin file and the six occupied
interior bits. Edge occupancy changes neither the first
reachable edge nor any other square. The old directional masks
remain available for `attacked`'s unobstructed rejection.

The 2 KiB of constant data lives outside workers, position state,
Undo and TT. Byte reversal lowers to ordinary target instructions
on Arm64 and x86-64 with Clang/GCC. C++20 shifts and masks provide
the fallback. Session 4B's evaluation weights and piece reach
semantics carry over exactly. See the
[fixed-work evidence](EXPERIMENTS.md#s4c-e1-timing-disposition).

## Session 5 experimental root and time policies

Source `e4610b9` keeps the 4C evaluator and TT entry layout. The
one-worker, single-PV root loop maintains separate objective and
reported lines. Objective iteration winners seed move ordering even
after a style substitution. While scanning the root it retains one
hint from the previous completed iteration. A scout result can nominate
that move but cannot qualify it. A fresh worker with its own history,
the same board history, stop control and objective TT searches the
child at the same depth with a full window. Verify and Zen perform the
same extra search. Only Zen may return its PV at its objective score.

Verification starts at depth four or later, with an unchanged best
move, an iteration score change of at most 20 cp, and an objective
score in the nonzero ±150 band. The neutral PV must contain a
noncapturing, nonpromoting, nonchecking root move followed by a
checking reply. The alternative requires a quiet root and a nonchecking
reply, a nonzero score of the same sign, and an exact deficit of 0–8 cp.
Replay checks reject repeated positions, potential claims and automatic
draws throughout both lines. Root check, single legal or allowed moves,
and short PVs bypass the intervention. A credible check here means the
opponent chose it on the searched PV. Other equally strong checking
replies can go undetected.

Cumulative verification nodes are capped at one tenth of ordinary
nodes already searched and charged to the original request. Clocked
verification also draws on a tenth of ordinary elapsed time, subject
to the shared hard deadline and 64-node poll granularity. The 30 ms
minimum soft allowance and a 1 ms minimum verifier slice avoid work
at very short clocks. Unfinished verifier work contributes objective
TT entries. Verify measures its effect on later iterations. The
adaptive soft stop checks at complete iterations, spending 75% of the
fixed soft allowance after two stable transitions or with one allowed
root, otherwise 125%, clamped to the original hard limit.

These options remain experimental. The independently selected Neutral
binary and fixed policy remain at `02a206b`.

## Session 5B experimental evaluation domains

The controller snapshots the scoring domain in `Limits` before starting
a worker. Neutral and the historical Session 5 root modes use the 4C
evaluation. Supported activity uses one of two strengths. King
resilience snapshots the root mover as the defended color. Each worker
uses the same domain in quiescence stand pat, at the ply cap and for
the existing guarded null-move eligibility test. Search controls, move
generation, move ordering rules, reductions, mate values and draw
semantics are the same. There is no new ordering or pruning policy.

The evaluator shares the existing piece reach calculations. Supported
activity counts shared access on c–f, relative ranks 4–7, excluding
friendly occupancy and enemy pawn control. It counts defended knights,
bishops and rooks in that zone. It adds two middlegame cp per shared
square and four per defended foothold capped together at 20 cp per side.
Intensity 2 doubles that adjustment. Both sides contribute and the
phase taper controls the effect in sparse endings.

King resilience considers the king file and adjacent files on the next
two ranks toward the opponent. Friendly pawns and their attacks close
these approach squares. With an enemy queen or two enemy nonpawn,
nonking pieces, the adjustment charges three middlegame cp per open
square, five additional cp when reached by an enemy minor or major,
and three more with a heavy piece or shared enemy reach. The charge
is capped at 48 cp before phase taper. These are geometric scores.
The existing search decides legality and tactical consequences.

Each TT shard clears on a scoring-domain change, including when the
defended color changes. Same-domain searches retain the customary
ordering hints and eligible bounds. The history signature, halfmove
checks and TT entry layout carry over. Each worker starts fresh search
history as before. There is no extra evaluator cache, per-position or
per-ply state, or network. Score-sensitive search can change despite
identical rule handling. The mode tests exercise active cancellation,
ordinary re-use at 1T/2T, MultiPV, and a warm return to frozen Neutral.

## Session 5C experimental root policies

**Zen Replies** starts collecting root preferences at depth five. It
makes and unmakes each allowed root and its legal opponent replies,
ranks replies from the root player's perspective by the Neutral static
estimate, and evaluates relative access over the two most demanding
replies when their static scores are close. The candidate evaluates
distinct forward routes available to minors and rooks on pawn-safe
squares, pawn-free rook entry files and constrained minors. The cheap
reply forecast captures neither pins on every counted destination nor
the tactics beyond a reply. Ordinary PVS calculates those positions.
Only the root scout window is adjusted. A surviving scout produces a
regular full-window search when it can beat either the objective or
preference incumbent. Bias zero calculates the forecast and uses
ordinary objective root PVS. The forecast check is cancellable between
root moves and costs clock time within the existing hard limit. Its
make/unmake operations are outside the search node counter.

**Zen Lines** uses a common 16 internal cp scout allowance around the
current objective leader in its eligible score band. The root accumulates
complete PVs whose ordinary search scores clear the scout window.
Same-depth alternatives within the final 16 cp window may earn
preference by retaining a relative access advantage through both the
second and third own turns. This runtime comparison samples one searched
principal reply path for each alternative. Bias zero uses the same scout
allowance and tree, and returns the objective leader. The candidate
preference never seeds the next iteration. Report the actual selected
line's ordinary Neutral-domain search estimate. The wider tree can
change the completed depth and the objective winner.

The policies preserve the Neutral leaf evaluator, TT bound semantics,
draw scores and mate distance, and keep the usual legal fallback.
Eligible ordinary single-PV 1T roots have multiple permitted moves, a
safe king, no nearby claim, sufficient soft time and a completed depth
of at least five. A preference substitution also rejects a draw-sign
change or repeated/claimable trajectories. Restricted UCI roots keep
their normal legal filtering. MultiPV, 2T, explicit ponder, infinite
and mate-limited requests use the objective policy. Ponderhit retains
its current search. Changing experimental modes or a live bias drains
the old request and clears both table shards. Child values are objective
within each mode, and clearing also prevents learned move hints from
the experimental traversal carrying into Neutral. Neither profile
writes new permanent game state, touches per-position/undo storage, or
adds a cache or trained data. Zen Replies uses a 512-entry root
preference buffer and Zen Lines reserves one PV slot per allowed root.

## v1.0 release

<a id="v10-release-candidate"></a>

The production build takes its position, evaluation, search and UCI
implementation from frozen Session 4C. The controller offers
`Style=Neutral` for configuration compatibility and uses the built-in
Fixed clock policy. The final build reports `Pandamizu v1.0`. The
qualified RC1 reported `Pandamizu v1.0-rc1` and ran the held-out matches.
The final build reproduces the same fixed-work signature.
[Final build and RC1 source pins](RELEASE.md#artifact-manifest)

Session 5, 5B and 5C retain their implementation history and original
build flags. Reproduce them from their pinned source commits in a
separate checkout. To recover the whole experimental tree, archive
`bccdb9277d0ffe5357f9d4a6d4186d414de27e57` into an empty directory and
build there with the corresponding historical manifest. Keep the
historical scripts, adverse cases, openings and raw outputs with those
builds. The owner deferred further personality work for v1.0.
