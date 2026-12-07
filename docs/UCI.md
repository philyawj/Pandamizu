# UCI and local bot qualification

Treat stdin as a stream of events. An accepted go owns exactly one result until completion or orderly cancellation. A newly received go cannot inherit the right to print an older bestmove. Test with raw pipes, python-chess and the pinned production wrapper. [UCI specification](https://backscattering.de/chess/uci/) · [Source pins](RESEARCH.md)

| Input / situation | Contract | Observable test |
| --- | --- | --- |
| uci, debug on/off | Flush id name Pandamizu, author, supported options then uciok. Keep stdout protocol-only. Diagnostic trace via stderr. | Parse options/types/defaults and all output through strict client, including CRLF, spaces and unknown tokens. |
| isready / ucinewgame | Ready barrier for prior deferred initialization. During ordinary search answer promptly without cancelling. New game resets histories, age/clear TT, cancels and drains any prior generation. | Search infinite and ping; alternate games and 960 rights without process restart. |
| setoption name … [value …] | Case-insensitive known names, button without value, validate type/range. Defer mutable resources safely to idle boundary. For a disruptive change during search, stop/drain first and complete before acknowledging barrier. | Hash resize while pondering, bad integer, huge integer, missing value and multiword name. No crash, partial resize or misleading readyok. |
| position startpos/fen … moves … | Parse six FEN fields, track history, validate moves sequentially, transactional replacement. Default standard. | Truncated FEN, invalid move mid-list, black to move and all promotions. Ensure invalid line leaves prior position usable. |
| go [wtime/btime/winc/binc/movestogo/movetime] | Own-side clock, saturating budgets, hard deadline. With several numeric limits finish on earliest effective limit. No clock or limit means unbounded search until stopped. | Test zero/tiny times, increment only with a clock, conflicting movetime, missing values, large values and black-side asymmetry. |
| depth/nodes/mate | Depth counts completed plies, nodes include qsearch; cap aggregate worker work. Mate in N moves means search for a forced mate within 2N−1 plies for the mover, bound effort by horizon/other limits. Never invent a mate score. | mate-in-one, losing mate, no mate in range, nodes=1 legal fallback, exact 1T cap and reproducible cold search. |
| infinite / searchmoves | Infinite suppresses spontaneous bestmove until stop, including if combined numeric work limit is exhausted. Parse all legal allowed root moves including promotions and 960 castles. Empty/invalid restriction reports error and empty result for accepted go; never silently play unrestricted. | One allowed move, duplicates, disallowed TT move, MultiPV greater than permitted roots, cap then stop. |
| info / bestmove | Flush depth, seldepth, time (ms), nodes, nps, score cp or mate from root mover, lowerbound/upperbound when warranted, pv, sampled hashfull per mille. MultiPV lines from same completed iteration, distinct legal roots, ranked and indexed. Emit bestmove 0000 if no legal move. | Replay every PV and optional ponder reply on its own board. Test terminal root, partial iteration and fail-high retry. Correct mate sign and units. |
| stop / quit / EOF / overlapping requests | Stop an active go, drain one bestmove, no duplicate on repeated stop. On orderly quit drain accepted work and join, EOF tolerates closed output pipe. During replacement finalize old result before accepting new go. | Flood stop-position-go-isready, quit during held/cancelled search, closed pipes; verify generation-to-position legal result and prompt exit. |

The [v1.0 options](#v10-interface) below supersede the original
release proposal of selectable Neutral and Zen. The UCI state contract
and test matrix above apply to both standard chess and Chess960.

**Chess960.** Parse file-letter rights and unambiguous X-FEN KQkq rights with the correct entitled rook. In 960 mode encode castles as king-origin to rook-origin in searchmoves, PV, ponder and bestmove; standard uses king destination. Test all 960 starts against python-chess, plus positions with immediately legal castling, checks through transit, blocked paths, pinned or captured entitled rook, king/rook crossing or already at destination. Include EP pin, underpromotion, repetition with changed rights and asymmetric halfmove across TT hits.

## Ponder state transitions

| State and event | Work and output |
| --- | --- |
| Idle + normal go | Snapshot root and legal fallback, search. Upon completion take PV[1] only if legal after PV[0], omit prediction otherwise. |
| Idle + go ponder | GUI already applied our move and predicted reply. Search this supplied position once. Keep active generation, stack, TT, nodes and completed iteration. Ordinary time cannot release bestmove. |
| Ponder + finite work cap / solved or terminal | Save result. Wait on a condition variable with no busy polling. Ping remains responsive. |
| Ponder + ponderhit | Atomically switch to normal in the **same generation**; start own-clock charging at receipt. Use clock/increment supplied by go ponder; UCI has no updated time field on ponderhit. Preserve all usable work. Release held result if work limit was satisfied, else continue within recomputed remaining budget. |
| Ponder + stop (miss or GUI cancel) | Cancel/drain the required result for predicted board, then accept actual position and new go. Controller ignores a stray hit when no ponder is active. |
| Any + shutdown | Wake parked workers, cancel, join, flush on open pipe, exit. Ponder=false means no automatic speculative work. An explicit go ponder is still a command. |

Test a hit trace with timestamped info before and after, an internal test observer for same session ID, monotonic node totals and preserved completed depth; a warm TT after a restart cannot satisfy this test. Hit can arrive before first iteration, during output and after parking. Test stop before hit, miss to a board with a disjoint legal root set, no PV reply after mate, quit while parked, rapid consecutive games and terminal go ponder. Aim for 1,000 randomized command sequences with no duplicate/stale results. Measure p99 stop→bestmove and ping→readyok ≤50 ms on unloaded M2/Pi; under a defined one-core competitor target ≤100 ms, record maxima and all flag losses. Sample parked/idle CPU (<1% of a core averaged over 10 s). Search stop targets do not substitute for earlier bullet clock reserves.

## Wrapper boundary and dry run

The published Lichess guidance calls for serial API requests and a full minute of backoff after HTTP 429. Bot participation in an arena depends on the organizer enabling bots. These belong in deployment/client qualification. Engine integration uses offline fixtures throughout development. [Lichess API guidance](https://lichess.org/page/api-tips) · [Arena creation schema](https://github.com/lichess-org/api/blob/87b513327cf4b21bfd20fec6060e47f0914495f3/doc/specs/tags/arenatournaments/api-tournament.yaml) · [Fair-play rules](https://lichess.org/page/fair-play)

Upstream wrapper 2026.11.22.1 differs from the available sibling checkout (2026.11.12.1). Pin the former in an isolated test directory with a compatible chess 1.11.x package (start with 1.11.2), lock exact dependency versions, then test the owner's deployed pin when known. python-chess manages Ponder, MultiPV, UCI_Variant and UCI_Chess960. A matching board alone is insufficient for a ponderhit; game identity, history and options matter. The wrapper gives the bot's first move a fixed 10-second limit and suppresses pondering on that reply. Subsequent clocked moves honor the client's ponder setting. [Wrapper implementation](https://github.com/lichess-bot-devs/lichess-bot/blob/a31b965a8eda79f3a8ec76b49ef9349fbf6c63bd/lib/engine_wrapper.py) · [python-chess protocol](https://github.com/niklasf/python-chess/blob/cc98e47c7f803d555528a2669e718ef38c16c07b/chess/engine.py)

Token-free fragment to merge with the chosen wrapper's defaults for local testing. Owner sets challenge acceptance and production latency allowance.

```yaml
engine:
  dir: "./engines/"
  name: "pandamizu"
  protocol: "uci"
  ponder: false
  uci_options:
    Threads: 1
    Hash: 32
    Move Overhead: 75
    Style: Neutral
fake_think_time: false
move_overhead: 2000
challenge:
  concurrency: 1
  variants: [standard, chess960]
  time_controls: [bullet, blitz, rapid, classical]
```

Top-level move_overhead is the wrapper's millisecond transport/setup allowance (upstream example 2000). The engine reserve protects local output/stop latency. Measure them together before lowering either. Dedicated opt-in is `engine.ponder: true`; expect continuous CPU on some games and measure thermal headroom. Restrict outgoing matchmaking to the same variants/controls if enabled. UltraBullet is excluded. Correspondence needs separate qualification and owner opt-in. [Pinned configuration](https://github.com/lichess-bot-devs/lichess-bot/blob/a31b965a8eda79f3a8ec76b49ef9349fbf6c63bd/config.yml.default)

1. Raw subprocess transcript exercises every matrix row. Repeat using SimpleEngine.play/analyse with persistent game identity, explicit limits and two successive positions. Capture exact stdin/stdout including go ponder and ponderhit.
2. Instantiate real lib.engine_wrapper.create_engine with a local Configuration and executable. Supply synthetic standard and 960 Game/gameState fixtures, controlled clocks, transport stub at the API boundary. Exercise the wrapper move path, legal move submission into the stub, timeout cleanup, reconnect from move list and a new game in the same process. Check first-move exception and managed options on the wire. No account, HTTP call or private config required.
3. Simulate latency/CPU contention and abrupt disconnect; show every accepted move replays, draw/termination and new game cleanup work, idle CPU returns to baseline. Wrapper owns challenge filtering, matchmaking, arenas, draw offers/claims, resignation, game/event streams, backoff on 429 and reconstruction on reconnect. Engine receives local UCI only. Any future live test requires the owner's BOT account and explicit authorization. [Bot API](https://lichess.org/api) · [Game stream schema](https://github.com/lichess-org/api/blob/87b513327cf4b21bfd20fec6060e47f0914495f3/doc/specs/tags/bot/api-bot-game-stream-gameId.yaml)

## Neutral v0 coverage

The engine advertises Hash (1–128 MiB, power-of-two allocation rounded down),
Clear Hash, Ponder, UCI_Chess960, Move Overhead, Threads and Style. Threads
has the single supported value 1. Style has the single value Neutral.
Clients opt into pondering through their own managed setting and send
`go ponder` when appropriate. Setting Ponder on the engine never starts
speculative work by itself. Changing UCI_Chess960 resets the root to that
mode's start position. The client supplies the intended position afterward.

The initial 1T protocol includes searchmoves, depth, nodes, mate, movetime,
infinite and clock limits. Mate limits cap main-search depth at 2N−1 plies.
Noisy/evasion quiescence can extend a line past main depth and reported mate
distance reflects the verified line. A bare unbounded ordinary `go` parks
a solved result until stopped. Completed `info` lines describe the last
complete depth, so the displayed node count can be below the exact node cap
when a deeper iteration is interrupted. At a claimable position the displayed
PV ends at the claim boundary for referee compatibility. Search still compares
continuations with exercising the claim.

Session 3 added genuine MultiPV, helper threads and the pinned-wrapper
fixture described below. Sustained real-clock qualification belongs to Session 6.
Use `tests/protocol.py` for the current raw UCI and python-chess entry points.

## Session 3 analysis and wrapper tests

Threads accepts 1 or 2 and MultiPV accepts 1–32. Both default to 1. With
two workers, the allocated table splits into two equal, disjoint cluster
ranges. The helper gets half the clusters even at Hash=1. Rank numbers start at 1 and the legal restricted
root count caps the number of lines. The default Move Overhead is 75 ms,
the fault-free Session 2 panda profile. Clients can override it. The wrapper also applies its separate transport reserve. A finished automatic draw emits bestmove 0000.
Protocol continues to accept explicit go ponder with either thread count.

Run tests/wrapper.py with the engine, an isolated public wrapper checkout
at a31b965a8eda79f3a8ec76b49ef9349fbf6c63bd and an output log path.
The test constructs Configuration and Game objects, reconstructs each
position through setup_board, and calls create_engine and play_move with
a local move-submission stub. It covers the first-move clock exception,
ponder hits and misses, process reuse across variants, a lost submission,
process cleanup and reconnection. Fixture dependencies on this M2 were
Python 3.12.4, chess 1.11.2, PyYAML 6.0.3, requests 2.34.2, backoff 2.2.1
and rich 15.0.0. The engine has no Python runtime dependency.

On the M2, the v0-search protocol build analyzed eight mixed standard/960
positions at depth five and MultiPV=4. After warmup, five alternating
timing batches took a median 1.688 s with one thread and 1.010 s with two
threads (1.67× speedup). All four ranked scores agreed in every position
and all PVs replayed legally. The two workers searched 10,589,071 nodes
per batch versus 10,412,747 with one. An independent single-PV probe found
less depth with the split-root implementation, so this analysis speedup
has no implied match Elo. Two-thread idle and parked-ponder samples used
0.0069 s and 0.0049 s of total process CPU over ten seconds, including setup.

For the M2 clock stress sample run the following after timed matches have
finished. Each of the six project clocks is sampled with 75, 150 and 500 ms
left on the moving side, at both colors, on normal go and on a live ponderhit.
The referee charges 10 ms before sending and 10 ms after receiving. Repeat
with one runnable CPU competitor and measure 200 active-search pings and
stops per condition. The output directory contains the timestamps and each
request's observed wall time. Full games at these clocks belong to S6.

```sh
"$ORACLE" tests/clock_samples.py "$CANDIDATE" "$OUT/clock-sample"
```

Run the pinned wrapper fixture directly on a checkout with Python 3.12:

```sh
git clone https://github.com/lichess-bot-devs/lichess-bot .local/wrapper
git -C .local/wrapper checkout --detach a31b965a8eda79f3a8ec76b49ef9349fbf6c63bd
.local/venv/bin/python -m pip install -r tests/wrapper-requirements.txt
.local/venv/bin/python tests/wrapper.py build/pandamizu .local/wrapper .local/wrapper.log
```

The actual move and reconnect tests run offline. The proposed dedicated
CI job is preserved in commit `f256438`. The repository credential lacked
GitHub workflow-write scope, so the checkpoint uses the existing hosted
jobs and qualifies the wrapper locally.

## Session 4 requalification

The frozen neutral candidate passed the native 1T/2T and MultiPV
protocol paths, including active ponderhit and start/stop races,
Chess960 and managed options. Release, ASan/UBSan and TSan passed
core tests and 1,000 raw-pipe sequences each. Differential replay
checked 13,893 sets, 960 Chess960 starting divides and 148 special
divides. Standard startpos depth five and Kiwipete depth four returned
4,865,609 and 4,085,603. The local python-chess game ended in mate
after 25 plies. The pinned wrapper fixture passed standard and
Chess960 reconstruction, hit/miss, transport loss, reconnect and
shutdown. Evidence is in `.local/session4/follow-search.log` and
`.local/session4/selected/wrapper.log`.

The current M2 clock sampler passed 144 requests across the six
tested controls with 20 ms simulated transport and at least 49.76 ms
left. Active-search ping/stop p99 was 0.06/0.06 ms idle and
0.08/0.05 ms under the defined one-CPU competitor. At Hash=32 peak
RSS was 35,635,200 bytes at 1T and 36,159,488 at 2T for a 750 ms
startpos probe. Full real-clock games and native Pi measurements
remain Session 6 qualification items.

## Session 4B requalification

The frozen mobility build passed core tests and 1,000 raw-pipe
sequences each in Release, ASan/UBSan and TSan. The release fixture
also completed a 23-ply python-chess game. The offline wrapper
pinned to `a31b965a8eda79f3a8ec76b49ef9349fbf6c63bd` passed both
variants, reconstruction, ponder hit and miss, reconnect and clean
shutdown. The upstream versioning file at this checkout reports
2026.11.22.1. The UCI options and clock policy match Session 4.

Differential replay covered 13,893 legal sets and 1,108 divides,
including all 960 starting arrangements. The timed Chess960
development match replayed 48 games and 45 legal castles. The 50k
match wire log carried the node cap in all 5,594 search requests.

All 144 release clock requests across the six sampled controls
returned legal moves on time, with 20 ms simulated transport and
at least 44.70 ms remaining after each response. Active-search
ping/stop p99 was 0.05/0.06 ms idle and 0.05/0.08 ms under the
defined CPU competitor. The worst ping and stop were under 0.09 ms
in both conditions. At Hash=32, the 750 ms start-position RSS probe
peaked at 35,635,200 bytes (1T) and 36,175,872 (2T). Native Pi and
full real-clock qualification remain Session 6 tasks.
[Commands and artifacts](HANDOFF.md#correctness-performance-and-reproduction)

## Session 4C requalification

The selected compact sliding-attack build passed core and 1,000
raw-pipe sequences in each of Release, ASan/UBSan and TSan.
The python-chess fixture ended in mate after 23 plies. The
pinned offline lichess-bot wrapper passed standard and Chess960
reconstruction, managed options, active and parked ponder paths
including hit and miss, reconnect and shutdown. Existing UCI
options, pondering defaults, and clock policy carry forward.

The Python move-generation oracle passed 13,893 legal sets and
1,108 perft divides, including all 960 starting arrangements.
Startpos depth five and Kiwipete depth four returned 4,865,609
and 4,085,603. The release clock sampler returned all 144 legal
moves on time across six controls with 20 ms injected transport.
The minimum remaining clock after charge was 49.75 ms.
Active-search ping/stop p99 was 0.05/0.06 ms without load and
0.05/0.08 ms with the one-CPU competitor. The largest observed
ping or stop latency in these two clock samples was 0.085 ms.
The 750 ms RSS probe at Hash=32 measured 35,651,584 bytes at
1T and 36,192,256 at 2T. Native Pi clock, memory and soak
qualification remain Session 6 work.

## Session 5 experimental options

| Option | Values and effect |
| --- | --- |
| Style | Neutral (default), Verify, Zen. Verify attempts the Zen re-search and returns its objective iteration winner. Zen may select a verified alternative. |
| Time Policy | Fixed (default), Adaptive. Adaptive adjusts the single-PV, one-worker soft stop on side-clock requests. Movetime keeps its existing interpretation. |
| debug on | Single-worker ordinary search emits a UCI info string named search_stats with total nodes, completed and attempted depth, verifier attempts and completions, verifier nodes, and qualifying substitutions across iterations. Use iteration info for ranked searches. |

Set either option while idle. Changes drain an active request. Standard
and Chess960 use the same root checks; searchmoves limits both choices.
Fixed-node and fixed-depth requests are deterministic in cold
single-thread play. MultiPV and two-thread searches keep their objective
ranking and fixed stops. Infinite and ponder requests skip personality
verification. Ponderhit retains the search and starts the charge clock.
Adaptive soft stops may operate after a hit with side-clock limits.
Ponder remains disabled in the shared deployment profile. Scores and
ponder moves come from the actual reported line.

The candidate passed release, ASan/UBSan and TSan core and 1,000
raw sequences per build. Cold candidate Neutral reproduced the
historical signature twice. All 13,893 differential legal sets and
1,108 divides matched, including every 960 start. The python-chess
endgame reached mate at ply 23. The pinned public wrapper reconstructed
both variants offline and exercised ponder hit, miss and shutdown.
Zen/Adaptive produced 144/144 legal, on-time replies with transport
delay across the six idle/loaded clock controls. Idle stop p99/max
was 0.072/0.080 ms; loaded was 0.058/0.067 ms. The worst reply,
including simulated transport, was 454.87 ms in the 500 ms clock
tier. Six dedicated cold rule fixtures matched 4C, including the
only allowed stalemate, saving repetition, rook underpromotion and
mate before an automatic draw. Sixteen three-PV comparisons at one
and two threads also matched. Native M2 child RSS was 35,684,352
bytes at one thread and 36,241,408 bytes at two in the Neutral RSS
fixture. These measurements apply to the tested host.

## Session 5B experimental style options

`Style=Zen Eval` enables supported-activity evaluation. `Zen Intensity`
is a spin option accepting 1 or 2, default 1, and applies to Zen Eval.
`Style=Zen Defense` enables the root mover's king-resilience evaluator
at its fixed weight. The historical `Style=Zen` and `Style=Verify`
retain the Session 5 behavior. The recommendation is `Style=Neutral`
with `Time Policy=Fixed`, one thread, 32 MiB, 75 ms overhead and
pondering off.

With either new profile, `score cp` reports the searched,
style-conditioned estimate from the root mover's perspective. Mate
and draw scores retain their rule meaning. MultiPV ranks in the chosen
scoring domain, searchmoves restricts its root set, and fixed work or
timed search uses the same evaluation as an explicit ponder request.
Ponderhit keeps the active root and the existing time accounting.
Option changes drain active searches. The next search clears both
table shards if its score domain differs. Changing intensity in
Neutral has no effect on evaluation or the existing TT domain.

Use the pinned wrapper fixture and `tests/protocol.py` with
`--style "Zen Defense"` or `--zen-intensity 2` for Zen Eval. The
dedicated [safety replay](../benchmarks/session-5b/safety.py) exercises
both scoring families including the defended-color transition.

## Session 5C experimental root options

| Option | Experimental value |
| --- | --- |
| Style | `Zen Replies` samples two shallow opposing replies for a root preference. `Zen Lines` compares the ordinary search's completed near-best trajectories. |
| Zen Reply Bias | 0–2, default 1. It applies only to the two Session 5C modes. At zero, Zen Replies measures its reply predictor with objective search and selection, and Zen Lines runs the same wider root search with objective selection. |

Both modes report the searched Neutral-domain score, PV and legal
ponder prediction for the selected move. The debug substitution
counter includes successful 5C root preferences across completed
iterations. Fixed-node and fixed-depth 1T requests use the same
eligible root policy as ordinary timed play. The node limit counts
normal search visits. Zen Replies' shallow positional forecast is
charged to elapsed time. MultiPV, two threads, explicit mate searches,
infinite and explicit ponder take the objective path, including after
ponderhit. `searchmoves` restricts both contestants. A style or
active preference-bias transition drains old work and clears the TT.
Neutral with Fixed clocks, one thread, 32 MiB, 75 ms overhead and
pondering off remains the recommended profile.

## v1.0 interface

<a id="v10-rc1-interface"></a>

`uci` returns `id name Pandamizu v1.0` and the options below. RC1
exposes the same options with the historical version suffix.
Clock management uses the built-in Fixed policy. The Session 5–5C
option tables describe historical checkouts.

| Option | UCI type | Default | Accepted values |
| --- | --- | --- | --- |
| Threads | spin | 1 | 1–2 |
| MultiPV | spin | 1 | 1–32, limited by the legal root count |
| Hash | spin | 32 MiB | 1–128 MiB, rounded down to a power of two |
| Clear Hash | button | — | Send without `value` |
| Ponder | check | false | Managed GUI/client preference |
| UCI_Chess960 | check | false | Managed GUI/client variant |
| Move Overhead | spin | 75 ms | 0–5000 ms |
| Style | combo | Neutral | Neutral |

The controller drains the active search before hash, threads, MultiPV,
Chess960 and clear-hash changes. The next search snapshots the current
Move Overhead. `go ponder` and `ponderhit` work with either thread count.
Fixed-work replay uses one thread, one PV and a cold table. See the
[deployment profile](DEPLOYMENT.md) for wrapper-managed settings and
the [release manifest](RELEASE.md#artifact-manifest) for final artifact
identities.
