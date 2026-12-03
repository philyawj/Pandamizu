# Session 3 handoff · advanced search, evaluation and UCI

Session 3 used the owner-specified GPT-6.2-Astra at High reasoning effort
on `development/session-3`, branched from merged main `691b471`. The
[original prompt](../PROMPTS.md), [Session 2 handoff](https://github.com/philyawj/Pandamizu/blob/691b471/docs/HANDOFF.md)
and [Session 2 manifest](../benchmarks/neutral-v0-manifest.json) preserve
the approved starting state.

## Frozen control and measurement conditions

Neutral v0 source `60db7c72ab0b7e6e4fbed488d9d8309493f47d92` rebuilt
byte-for-byte on the Mac14,2 M2 using AppleClang 21.0.0, CMake 3.30.2,
Release C++20, macOS SDK 27.0 and deployment target 26.6. Its executable
SHA-256 is `58e4e3da1f15868923a9b45160a33a05d9ee52b1bb14ff8f031078e118d31c41`.
Both cold 32-position benchmarks reproduced the committed signature
`8e4ad5978a87740264a6a8570781832c9b98cedae3819a47daaadcd3f28bda52`
and 1,672,587 completed-iteration nodes. The historical panda, anchor and
runner binaries, opening schedules and baseline PGNs matched their pins.

Single-thread strength lanes ran serially with equal clocks, 32 MiB where
supported, pondering off, a 75 ms Pandamizu reserve and zero referee
grace. Screens used 32 pairs at 5+0.05 and confirmations used 60 fresh
pairs at 10+0.1. Both clocks are seconds plus increment in seconds.
The predeclared promotion criterion required the lower paired 95% limit
to exceed 50%. The [experiment register](EXPERIMENTS.md#s3-h1--quiet-cutoff-history)
records the controls, interrupted games and independent replays.

## Source and protocol work

The branch history preserves quiet history (`f3cbccf`), legal SEE and
capture staging (`faeca7e`), aspiration (`864d7c0`), guarded LMR
(`366f3fb`), guarded null probes (`26deaa0`) and tapered passed pawns
(`49ec3e4`). All are original C++ implementations. The NNUE investigation
ended at the research and licensing assessment. Zen remains a later
owner-gated experiment.

MultiPV returns up to 32 distinct legal root lines ranked at the same
completed depth. Threads supports 1 or 2, default 1. Two search workers
share a total node budget, a cancellation/ponder clock and disjoint
ranges of one hash allocation. At Hash=32 the tested 1T/2T peak RSS
was 35,684,352/36,241,408 bytes. In five alternating batches, two threads
sped up four-line depth-five analysis across eight standard/960 positions
by 1.67×, with matching ranked scores. One second of single-PV startpos
search reached depth eight at 1T and seven at 2T. Two-thread match strength
and Raspberry Pi throughput remain unmeasured.

The wrapper fixture calls the pinned production `create_engine` and
`play_move` paths with synthetic games and a local submission stub.
It exercises standard/960, first-move handling, actual ponderhit and miss,
transport failure, reconnection and shutdown. Configuration and dependency
pins are in [UCI](UCI.md#session-3-analysis-and-wrapper-tests).

## Selection and remaining strength gate

The third unsuccessful confirmation triggered the approved stopping rule.
The selected engine source is `618291c696e5ff5aebcce30db2c8bdcabf851072`.
Its M2 executable at `.local/session3/neutral-protocol` has SHA-256
`26515a99c2d7100ae7309e12661dbed121b3fece112c50bb43885047a0655396`.
The main checkout's cleanly linked Release binary matched the qualified
copy. Cold 1T search reproduces v0. The best direct timed candidate, quiet
history, scored 56/25/39 against v0, +49.6 Elo with a paired interval of
−2.9 to +104.4. The exit requirement for a confirmed timed gain remains open.
Guarded reductions and the passed-pawn prototype have no match-strength
estimate. Further strength trials require the owner's next-session decision.
