# Session 1 evidence • 2 December 2026

Pandatran is the stronger measured predecessor on the available Mac short-clock evidence. Start with a neutral handcrafted evaluator and spend the first optimization budget on getting legal, ordered moves to search cheaply. Establish a time-controlled opponent benchmark before introducing Zen. No Pandamizu executable or match result exists.

## What changed in the two pandas

| Historical test on Apple M2 | Observation | Decision for Pandamizu |
| --- | --- | --- |
| Pandafish v0.20 specialized legality, v0.21 ordering, v0.22 search kernel, v0.23 worker-owned child storage | v0.23 cut warm time 14.142% on 1,145 roots with all 43,118,858 nodes preserved. Direct screen scored just 51%. | Keep fixed-work signatures for speed changes and game scores for strength changes. |
| Pandafish v1.0 protected queen-contact defense vs v0.23 | Development binary went 24/6/20 W/D/L at 100 ms/move, with 50 ms grace. Warm cost rose 5.180%. A separate move-count candidate scored 48% direct. | Turn the threat into a tactical regression position. A bounded special case with a narrow screen lead is a poor general search foundation. |
| Pandatran checkpoints 4–10 | TT/order, selectivity, classical terms, clock safety, quiet history and finally staged tactical generation. At checkpoint 6 it scored 0/1/9 vs Pandafish on five short-clock pairs. Staged qsearch later cut fixed-work time about 60% on the reported workload. | Implement a specialized tactical generator early. Many concurrent architectural differences prevent attributing the final lead to C++, Fortran, or one heuristic. |
| Frozen staged Pandatran vs released Pandafish v1.0 | At 5 s + 0.05 s, 89/19/20 over 64 pairs, score 77.0%, paired 95% interval 70.7–83.2%. At 10 s + 0.1 s, 61/14/5 over 40 disjoint pairs, 85.0% (79.4–90.6%). Zero forfeits. | Strong direct evidence at those two clocks. Keep both as anchors, test new starts and slower clocks. |
| Pandatran post-confirmation experiments | Exchange pruning saved 5.1% fixed-depth time. Fresh 64-pair retest scored 52.0% (45.7–58.2%). Pin-aware legality saved 6.7–6.9% and missed its 10% timing gate. Early-exit legal probe saved 10.3–13.1%, scored 56.6% (51.2–62.1%) vs control, and was deferred for release. | Guard stalemate cheaply in qsearch. Distinguish a rejected optimization, unresolved strength and a validated development candidate excluded from the release. |

Confirmation used GOMAXPROCS=1, fresh processes, equal clocks, no ponder/adjudication, a common audited 64 MiB RSS ceiling and up to four concurrent games. The local archives match both published executable and PGN digests. Peak sampled RSS was about 5.5 MiB and 21 MiB respectively. These clocks are in seconds, far faster than ordinary blitz. Skill-level Stockfish and public bot ratings mix opponent, clock, opening and deployment effects. Neither gives an absolute rating for the new engine. [Pandafish assessment](https://github.com/philyawj/Pandafish/blob/27a34937c2aaee23d6e22bf60cee9b0075c16ad6/docs/NEXT_ENGINE_ASSESSMENT_V023.md) · [Pandatran chronology](https://github.com/philyawj/Pandatran/blob/9e7c4e976be2e3f3ba96eb03fcf416cc13f181b1/benchmarks/README.md) · [Failed and deferred trials](https://github.com/philyawj/Pandatran/blob/9e7c4e976be2e3f3ba96eb03fcf416cc13f181b1/EXPERIMENTS.MD)

## Three decisions that follow directly from predecessor source

* **Start with real ponder state.** Pandafish's runEngine has a single writer and cancels/joins the worker safely. On ponderhit it calls finish(false) and starts another search. The TT survives, but the active iteration does not. Its output also omits a predicted reply. Pandatran documents go ponder and ponderhit as unimplemented. This makes an ordinary local bot game an inadequate compatibility test for Pandamizu. [Pandafish protocol loop](https://github.com/philyawj/Pandafish/blob/27a34937c2aaee23d6e22bf60cee9b0075c16ad6/main.go) · [Pandatran release notes](https://github.com/philyawj/Pandatran/blob/9e7c4e976be2e3f3ba96eb03fcf416cc13f181b1/README.md)
* **Measure the thing that got cheaper.** On five rotating M2 runs Pandatran's 899,001-node bench took 1.3803 s in the previous binary, 1.3252 s in the trial binary's full-list mode and 0.5481 s in the same binary's staged mode. Scores, moves and reductions matched. This isolates a large implementation cost. Its direct 63.6% score over the previous engine at the short clock came from only eleven pairs. Separate controlled time and game evidence even when both point in the same direction. [Checkpoint 9](https://github.com/philyawj/Pandatran/blob/9e7c4e976be2e3f3ba96eb03fcf416cc13f181b1/benchmarks/README.md)
* **Give correctness its own gate.** Pandafish's compact search saved 8.162% on exact work and scored 46% direct. Its dead-material correction scored 50%. A board-only evaluator capacity trial found identical FENs with conflicting target preferences. A representation can be fast, a rules fix can be correct, and a training target can be impossible irrespective of the match score. Test rules against an oracle; include path-dependent data explicitly wherever a target needs it. [Pandafish unsuccessful trials](https://github.com/philyawj/Pandafish/blob/27a34937c2aaee23d6e22bf60cee9b0075c16ad6/docs/RESEARCH_V024.md)

Session 1 also replayed both archived PGNs locally with python-chess 1.11.2. All 25,633 plies were legal, the final results matched the claim-aware rule oracle, and each scheduled EPD had both colors. The primary/longer five-bin pair counts were [0,5,16,12,31] and [0,0,6,12,22]. Concurrent PGN records can arrive out of order. Pair by opening identity and colors before calculating uncertainty. See [Session 1 handoff reproduction](https://github.com/philyawj/Pandamizu/blob/b014c97a64b1c928a9585a2454a78d8ba97a7960/docs/HANDOFF.md#evidence-and-reproducibility).

## Source matrix

Pins identify the inspected tree, including development revisions between releases. License column describes the project-level grant identified, with separate clearance required for bundled assets, training rights and any reuse. Smallbrain, Stormphrax and Koivisto are the three additional engine selections. Findings come from targeted source, history and documentation reads. Upstream benchmarks below are author reports.

| Project | Language and license | Commit | Implementation evidence and transfer |
| --- | --- | --- | --- |
| [official-stockfish/Stockfish](https://github.com/official-stockfish/Stockfish/tree/96b1f64ec4b4bf725e6e5443fe99d14bac003f81) | C++, GPLv3 | `96b1f64ec4b4bf725e6e5443fe99d14bac003f81` | Search separates iterative deepening, selective non-PV work and root time decisions. TimeManagement::init derives optimum and maximum from the moving side's clock and overhead. Network::load checks the serialized layout. Benchmark a new evaluator together with the search margins it changes. [src/search.cpp](https://github.com/official-stockfish/Stockfish/blob/96b1f64ec4b4bf725e6e5443fe99d14bac003f81/src/search.cpp) · [src/timeman.cpp](https://github.com/official-stockfish/Stockfish/blob/96b1f64ec4b4bf725e6e5443fe99d14bac003f81/src/timeman.cpp) · [src/uci.cpp](https://github.com/official-stockfish/Stockfish/blob/96b1f64ec4b4bf725e6e5443fe99d14bac003f81/src/uci.cpp) · [src/nnue/network.cpp](https://github.com/official-stockfish/Stockfish/blob/96b1f64ec4b4bf725e6e5443fe99d14bac003f81/src/nnue/network.cpp) |
| [jdart1/arasan-chess](https://github.com/jdart1/arasan-chess/tree/11b467f245dd9f00db2c476b780ed6269335b6b5) | C++, MIT | `11b467f245dd9f00db2c476b780ed6269335b6b5` | Protocol switches the controller out of background on a hit and has a wait state for a search that finishes early. README documents a NEON target. The network directory falls explicitly under the engine’s MIT-form grant. An attractive rights candidate still has a substantial feature implementation cost. [LICENSE](https://github.com/jdart1/arasan-chess/blob/11b467f245dd9f00db2c476b780ed6269335b6b5/LICENSE) · [src/protocol.cpp](https://github.com/jdart1/arasan-chess/blob/11b467f245dd9f00db2c476b780ed6269335b6b5/src/protocol.cpp) · [src/calctime.cpp](https://github.com/jdart1/arasan-chess/blob/11b467f245dd9f00db2c476b780ed6269335b6b5/src/calctime.cpp) · [src/nnue/nnue.h](https://github.com/jdart1/arasan-chess/blob/11b467f245dd9f00db2c476b780ed6269335b6b5/src/nnue/nnue.h) · [README.md](https://github.com/jdart1/arasan-chess/blob/11b467f245dd9f00db2c476b780ed6269335b6b5/README.md) |
| [Adam-Kulju/Patricia](https://github.com/Adam-Kulju/Patricia/tree/8a19babe82a4ff6f701121e5e688ee89c164bcb4) | C++, MIT | `8a19babe82a4ff6f701121e5e688ee89c164bcb4` | The search reads game-history material differences, root color, score and phase to reward sustained sacrifices, and biases capture history. This couples style to the tree and the path to the node. A sign reversal would reward hoarding and change cache semantics. Measure preferences at the root first. [engine/src/search.h](https://github.com/Adam-Kulju/Patricia/blob/8a19babe82a4ff6f701121e5e688ee89c164bcb4/engine/src/search.h) · [engine/src/nnue.h](https://github.com/Adam-Kulju/Patricia/blob/8a19babe82a4ff6f701121e5e688ee89c164bcb4/engine/src/nnue.h) · [README.md](https://github.com/Adam-Kulju/Patricia/blob/8a19babe82a4ff6f701121e5e688ee89c164bcb4/README.md) |
| [Adam-Kulju/Willow](https://github.com/Adam-Kulju/Willow/tree/10c5a82dff1253dcac51edbc1adafed024a07cdb) | C++, MIT | `10c5a82dff1253dcac51edbc1adafed024a07cdb` | A mailbox engine progressed from HCE to self-play NNUE. datagen serializes FEN, a searched label and eventual result. The author reports 2 billion positions and abandonment of deliberate mistakes as a source of noise. Keep dataset selection and outcome provenance auditable. [src/datagen.cpp](https://github.com/Adam-Kulju/Willow/blob/10c5a82dff1253dcac51edbc1adafed024a07cdb/src/datagen.cpp) · [src/nnue.h](https://github.com/Adam-Kulju/Willow/blob/10c5a82dff1253dcac51edbc1adafed024a07cdb/src/nnue.h) · [README.md](https://github.com/Adam-Kulju/Willow/blob/10c5a82dff1253dcac51edbc1adafed024a07cdb/README.md) |
| [gab8192/Obsidian](https://github.com/gab8192/Obsidian/tree/720614a61ed6201037516d555f0bd2f7e5aeae3c) | C++, GPLv3 | `720614a61ed6201037516d555f0bd2f7e5aeae3c` | Accumulator::doUpdates selects added/subtracted features for a dirty move. calcOptimumTime separates target and maximum. Search and TT fail-high conditions have changed even between adjacent revisions. Preserve a full accumulator rebuild oracle before considering incremental inference. [src/timeman.cpp](https://github.com/gab8192/Obsidian/blob/720614a61ed6201037516d555f0bd2f7e5aeae3c/src/timeman.cpp) · [src/search.cpp](https://github.com/gab8192/Obsidian/blob/720614a61ed6201037516d555f0bd2f7e5aeae3c/src/search.cpp) · [src/nnue.cpp](https://github.com/gab8192/Obsidian/blob/720614a61ed6201037516d555f0bd2f7e5aeae3c/src/nnue.cpp) |
| [Yoshie2000/PlentyChess](https://github.com/Yoshie2000/PlentyChess/tree/fb2e2b2bb34d49dc934c85e14d05828429c0534d) | C++, GPLv3 | `fb2e2b2bb34d49dc934c85e14d05828429c0534d` | NNUE::updatePieceThreatsGeometry and finalizeMove track attack changes beyond pieces that moved. An x-ray can change two stationary pieces’ relationship. The README describes 15+ billion standard/960 positions and ARM64 NEON. Add castling to the searchmoves regression matrix, visible in this very revision. [src/nnue.cpp](https://github.com/Yoshie2000/PlentyChess/blob/fb2e2b2bb34d49dc934c85e14d05828429c0534d/src/nnue.cpp) · [README.md](https://github.com/Yoshie2000/PlentyChess/blob/fb2e2b2bb34d49dc934c85e14d05828429c0534d/README.md) · [src/search.cpp](https://github.com/Yoshie2000/PlentyChess/blob/fb2e2b2bb34d49dc934c85e14d05828429c0534d/src/search.cpp) |
| [PGG106/Alexandria](https://github.com/PGG106/Alexandria/tree/1c48e415cf55ab6a7579ae323ec800da28a0b044) | C++, GPLv3 | `1c48e415cf55ab6a7579ae323ec800da28a0b044` | NextMove offers the TT move, partitions noisy moves with SEE, then stages killer/counter, quiets and deferred captures. A capture rejected for early ordering can still be searched later. Build that distinction before trying a pruning threshold. [src/history.cpp](https://github.com/PGG106/Alexandria/blob/1c48e415cf55ab6a7579ae323ec800da28a0b044/src/history.cpp) · [src/movepicker.cpp](https://github.com/PGG106/Alexandria/blob/1c48e415cf55ab6a7579ae323ec800da28a0b044/src/movepicker.cpp) · [src/search.cpp](https://github.com/PGG106/Alexandria/blob/1c48e415cf55ab6a7579ae323ec800da28a0b044/src/search.cpp) |
| [AndyGrant/Ethereal](https://github.com/AndyGrant/Ethereal/tree/0e47e9b67f345c75eb965d9fb3e2493b6a11d09a) | C, GPLv3 | `0e47e9b67f345c75eb965d9fb3e2493b6a11d09a` | tm_update tracks repeated PV heads. tm_finished combines stability, score change and non-best node share, with a separate hard limit. Use each signal in a one-at-a-time clock experiment. History includes a Fischer network update, so 960 evaluation coverage deserves an explicit test. [src/movepicker.c](https://github.com/AndyGrant/Ethereal/blob/0e47e9b67f345c75eb965d9fb3e2493b6a11d09a/src/movepicker.c) · [src/evaluate.c](https://github.com/AndyGrant/Ethereal/blob/0e47e9b67f345c75eb965d9fb3e2493b6a11d09a/src/evaluate.c) · [src/timeman.c](https://github.com/AndyGrant/Ethereal/blob/0e47e9b67f345c75eb965d9fb3e2493b6a11d09a/src/timeman.c) |
| [jhonnold/berserk](https://github.com/jhonnold/berserk/tree/1d2354d3250e5ed6fe832d0c6f60eb0b684d3e49) | C, GPLv3 | `1d2354d3250e5ed6fe832d0c6f60eb0b684d3e49` | NextMove has distinct qsearch noisy and evasion stages, including quiet evasions. In-check nodes cannot take a stand-pat cutoff. The recent threat-kernel speedup was measured with equal bench nodes on Zen 4 AVX512; it gives no Pi speed estimate. [src/movepick.c](https://github.com/jhonnold/berserk/blob/1d2354d3250e5ed6fe832d0c6f60eb0b684d3e49/src/movepick.c) · [src/search.c](https://github.com/jhonnold/berserk/blob/1d2354d3250e5ed6fe832d0c6f60eb0b684d3e49/src/search.c) · [src/nn/evaluate.c](https://github.com/jhonnold/berserk/blob/1d2354d3250e5ed6fe832d0c6f60eb0b684d3e49/src/nn/evaluate.c) |
| [Disservin/Smallbrain](https://github.com/Disservin/Smallbrain/tree/68574c255590f9ea99008190c1fb8d146895da6d) | C++, GPLv3 | `68574c255590f9ea99008190c1fb8d146895da6d` | Chosen for its compact optimumTime implementation. It estimates a horizon in sudden death, handles movestogo and caps maximum relative to both optimum and remaining clock. Its fixed overhead illustrates a parameter to measure on the bot host. [src/timemanager.cpp](https://github.com/Disservin/Smallbrain/blob/68574c255590f9ea99008190c1fb8d146895da6d/src/timemanager.cpp) · [src/search.cpp](https://github.com/Disservin/Smallbrain/blob/68574c255590f9ea99008190c1fb8d146895da6d/src/search.cpp) · [LICENSE](https://github.com/Disservin/Smallbrain/blob/68574c255590f9ea99008190c1fb8d146895da6d/LICENSE) |
| [Ciekce/Stormphrax](https://github.com/Ciekce/Stormphrax/tree/2b33a5c91cbf7ff30ae2a7b6cebfbb14e6846269) | C++, GPLv3 | `2b33a5c91cbf7ff30ae2a7b6cebfbb14e6846269` | Chosen for its separable SearchLimiter. stopSoft and stopHard compose node and time limits. TimeManager::update combines node share, stability and score trend. Its recent network revert makes a useful counterexample to assuming each training run improves play. [src/limit.cpp](https://github.com/Ciekce/Stormphrax/blob/2b33a5c91cbf7ff30ae2a7b6cebfbb14e6846269/src/limit.cpp) · [src/eval/nnue.cpp](https://github.com/Ciekce/Stormphrax/blob/2b33a5c91cbf7ff30ae2a7b6cebfbb14e6846269/src/eval/nnue.cpp) · [LICENSE](https://github.com/Ciekce/Stormphrax/blob/2b33a5c91cbf7ff30ae2a7b6cebfbb14e6846269/LICENSE) |
| [Luecx/Koivisto](https://github.com/Luecx/Koivisto/tree/6de225ad856d35c365ec5dd5789351ba1374bf59) | C++, GPLv3 | `6de225ad856d35c365ec5dd5789351ba1374bf59` | Chosen for the readable distinction between TimeManager::rootTimeLeft and isTimeLeft. It bounds time by clock and overhead and adjusts root allocation from node and evaluation signals. A positive minimum think time is unsafe when the remaining usable clock is zero. [src_files/timemanager.cpp](https://github.com/Luecx/Koivisto/blob/6de225ad856d35c365ec5dd5789351ba1374bf59/src_files/timemanager.cpp) · [src_files/nn/eval.cpp](https://github.com/Luecx/Koivisto/blob/6de225ad856d35c365ec5dd5789351ba1374bf59/src_files/nn/eval.cpp) · [LICENSE.md](https://github.com/Luecx/Koivisto/blob/6de225ad856d35c365ec5dd5789351ba1374bf59/LICENSE.md) |
| [Disservin/fastchess](https://github.com/Disservin/fastchess/tree/07fc150ac666f0c4e590810d63bce4d280ef8d2e) | C++, MIT | `07fc150ac666f0c4e590810d63bce4d280ef8d2e` | Runner manual describes repeated color-swapped games, timing margin and pentanomial SPRT. Pin the binary and verify the realized PGN schedule. Its history includes fixes to skipped starts and reading an engine’s final output. [man.md](https://github.com/Disservin/fastchess/blob/07fc150ac666f0c4e590810d63bce4d280ef8d2e/man.md) · [app/src/matchmaking/sprt/sprt.cpp](https://github.com/Disservin/fastchess/blob/07fc150ac666f0c4e590810d63bce4d280ef8d2e/app/src/matchmaking/sprt/sprt.cpp) |
| [official-stockfish/fishtest](https://github.com/official-stockfish/fishtest/tree/d7567bda59d58f81da7df58f484b0e4e9cbe8ee8) | Python, undetermined | `d7567bda59d58f81da7df58f484b0e4e9cbe8ee8` | stat_util supports logistic and normalized Elo hypotheses and pentanomial counts. Borrow the experimental design. A local match runner needs neither a server nor distributed workers. Top-level metadata did not establish a project-wide reuse license. [README.md](https://github.com/official-stockfish/fishtest/blob/d7567bda59d58f81da7df58f484b0e4e9cbe8ee8/README.md) · [server/fishtest/stats/sprt.py](https://github.com/official-stockfish/fishtest/blob/d7567bda59d58f81da7df58f484b0e4e9cbe8ee8/server/fishtest/stats/sprt.py) · [server/fishtest/stats/stat_util.py](https://github.com/official-stockfish/fishtest/blob/d7567bda59d58f81da7df58f484b0e4e9cbe8ee8/server/fishtest/stats/stat_util.py) |
| [lichess-bot-devs/lichess-bot](https://github.com/lichess-bot-devs/lichess-bot/tree/a31b965a8eda79f3a8ec76b49ef9349fbf6c63bd) | Python, AGPLv3 | `a31b965a8eda79f3a8ec76b49ef9349fbf6c63bd` | 2026.11.22.1 at this pin. EngineWrapper calls play with a Limit and ponder flag, filters python-chess managed options and disables ponder on the first move. Sample config enables engine pondering. Override this explicitly. Runtime requirement chess~=1.11. [config.yml.default](https://github.com/lichess-bot-devs/lichess-bot/blob/a31b965a8eda79f3a8ec76b49ef9349fbf6c63bd/config.yml.default) · [lib/versioning.yml](https://github.com/lichess-bot-devs/lichess-bot/blob/a31b965a8eda79f3a8ec76b49ef9349fbf6c63bd/lib/versioning.yml) · [lib/engine_wrapper.py](https://github.com/lichess-bot-devs/lichess-bot/blob/a31b965a8eda79f3a8ec76b49ef9349fbf6c63bd/lib/engine_wrapper.py) |
| [niklasf/python-chess](https://github.com/niklasf/python-chess/tree/cc98e47c7f803d555528a2669e718ef38c16c07b) | Python, GPLv3 | `cc98e47c7f803d555528a2669e718ef38c16c07b` | UciProtocol.play speculates from bestmove+ponder and sends adjusted clocks with go ponder. Hit requires a matching game, options and board including move stack. The hit message has no clock payload. Pin the wrapper-compatible release for the integration lane. [chess/engine.py](https://github.com/niklasf/python-chess/blob/cc98e47c7f803d555528a2669e718ef38c16c07b/chess/engine.py) |
| [lichess-org/api](https://github.com/lichess-org/api/tree/87b513327cf4b21bfd20fec6060e47f0914495f3) | OpenAPI / TypeScript, AGPLv3 | `87b513327cf4b21bfd20fec6060e47f0914495f3` | The public Bot schema supplies a gameFull NDJSON snapshot followed by gameState and other events. Move submission takes UCI text and can carry a draw offer. Bot upgrade is irreversible, requires an unplayed account, and bot endpoints require bot:play. Only the wrapper handles these operations. [doc/specs/tags/bot/api-bot-game-stream-gameId.yaml](https://github.com/lichess-org/api/blob/87b513327cf4b21bfd20fec6060e47f0914495f3/doc/specs/tags/bot/api-bot-game-stream-gameId.yaml) · [doc/specs/tags/bot/api-bot-game-gameId-move-move.yaml](https://github.com/lichess-org/api/blob/87b513327cf4b21bfd20fec6060e47f0914495f3/doc/specs/tags/bot/api-bot-game-gameId-move-move.yaml) · [doc/specs/tags/bot/api-bot-account-upgrade.yaml](https://github.com/lichess-org/api/blob/87b513327cf4b21bfd20fec6060e47f0914495f3/doc/specs/tags/bot/api-bot-account-upgrade.yaml) |
| [philyawj/Pandafish](https://github.com/philyawj/Pandafish/tree/27a34937c2aaee23d6e22bf60cee9b0075c16ad6) | Go, MIT | `27a34937c2aaee23d6e22bf60cee9b0075c16ad6` | searchAtPly separates main TT use from quiescence. contactMateProof makes the checking move and verifies mate. A hypothetical pass diagnoses a possible threat. The v1.0 release includes a modified MIT chess dependency and its notices. [search.go](https://github.com/philyawj/Pandafish/blob/27a34937c2aaee23d6e22bf60cee9b0075c16ad6/search.go) · [contact_threat.go](https://github.com/philyawj/Pandafish/blob/27a34937c2aaee23d6e22bf60cee9b0075c16ad6/contact_threat.go) · [docs/NEXT_ENGINE_ASSESSMENT_V023.md](https://github.com/philyawj/Pandafish/blob/27a34937c2aaee23d6e22bf60cee9b0075c16ad6/docs/NEXT_ENGINE_ASSESSMENT_V023.md) · [tools/research/v1.0-validation.md](https://github.com/philyawj/Pandafish/blob/27a34937c2aaee23d6e22bf60cee9b0075c16ad6/tools/research/v1.0-validation.md) |
| [philyawj/Pandatran](https://github.com/philyawj/Pandatran/tree/9e7c4e976be2e3f3ba96eb03fcf416cc13f181b1) | Fortran, MIT | `9e7c4e976be2e3f3ba96eb03fcf416cc13f181b1` | search_branch performs scout and full-window work, negamax probes by key, context and halfmove clock. budget_for_move protects a reserve and stop_after_iteration projects growth for a stable move. Cooperative input polling and the separate Windows transport show why the protocol lifecycle needs its own tests. [src/chess_search.f90](https://github.com/philyawj/Pandatran/blob/9e7c4e976be2e3f3ba96eb03fcf416cc13f181b1/src/chess_search.f90) · [src/uci_clock.f90](https://github.com/philyawj/Pandatran/blob/9e7c4e976be2e3f3ba96eb03fcf416cc13f181b1/src/uci_clock.f90) · [benchmarks/CONFIRMATION.md](https://github.com/philyawj/Pandatran/blob/9e7c4e976be2e3f3ba96eb03fcf416cc13f181b1/benchmarks/CONFIRMATION.md) · [benchmarks/STOCKFISH.md](https://github.com/philyawj/Pandatran/blob/9e7c4e976be2e3f3ba96eb03fcf416cc13f181b1/benchmarks/STOCKFISH.md) |

## Reading the pins against development history

The matrix pins are source snapshots. Several differ materially from tagged releases. Patricia 5.1 points to f1ee4273, Willow 4.0.0.1 coincides with the inspected tree, and the Obsidian v16.0 tag points to 2838ce52. In Obsidian the later f90784d4 change tightened fail-high TT depth requirements. Smallbrain’s 7.0.0 tag predates both a fullmove-counter fix and TT/hash-history work. Koivisto’s inspected history includes a crash hotfix followed by an illegal-move fix. Save a perft corpus and long-running game harness alongside the strength bench. [Obsidian TT change](https://github.com/gab8192/Obsidian/commit/f90784d4) · [Smallbrain counter fix](https://github.com/Disservin/Smallbrain/commit/3e0fea9e) · [Koivisto hotfix](https://github.com/Luecx/Koivisto/commit/6de225ad856d35c365ec5dd5789351ba1374bf59)

Arasan changed self-play tablebase adjudication to retain more low-material positions. Ethereal updated a Fischer-specific network separately from its default network. Stormphrax reverted net096 after training-stage changes. For an eventual original net, record the sampling and adjudication policy and qualify endgames and Chess960 as distinct groups before changing the default file. [Arasan data change](https://github.com/jdart1/arasan-chess/commit/0b3c9db0) · [Ethereal Fischer net](https://github.com/AndyGrant/Ethereal/commit/0e47e9b67f345c75eb965d9fb3e2493b6a11d09a) · [Stormphrax revert](https://github.com/Ciekce/Stormphrax/commit/2b33a5c91cbf7ff30ae2a7b6cebfbb14e6846269)

Pandatran already combines a square array with per-color piece and occupancy bitboards, and its classical evaluator exposes separable pawn, mobility and safety profiles. Pandafish stores board-only hints separately from history-qualified score entries. Both are useful design precedents for an original implementation. Retain an independently reconstructed board/key and evaluation for checking incremental state. [Pandatran position](https://github.com/philyawj/Pandatran/blob/9e7c4e976be2e3f3ba96eb03fcf416cc13f181b1/src/chess_positions.f90) · [Evaluation profiles](https://github.com/philyawj/Pandatran/blob/9e7c4e976be2e3f3ba96eb03fcf416cc13f181b1/src/chess_evaluation.f90) · [Pandafish table](https://github.com/philyawj/Pandafish/blob/27a34937c2aaee23d6e22bf60cee9b0075c16ad6/transposition.go)

## What upstream tests actually measured

* Stockfish’s near-miss null-move change included retuned conditions. The commit reports 27,264 STC and 37,152 LTC games. A preceding network failed STC but passed LTC and VLTC. Clock and surrounding margins matter. A laptop-sized experiment should target larger effects. [Search test](https://github.com/official-stockfish/Stockfish/commit/96b1f64ec4b4bf725e6e5443fe99d14bac003f81) · [Network test](https://github.com/official-stockfish/Stockfish/commit/6808f781)
* Alexandria’s failed-LMR-search tuning reports +3.01 ±2.11 at 8+0.08 and +4.02 ±2.49 at 40+0.40, after 25,712 and 16,490 games. Increasing the input buckets tested positively on its engine. Neither number is a transferable Elo estimate. [Search trial](https://github.com/PGG106/Alexandria/commit/1c48e415cf55ab6a7579ae323ec800da28a0b044) · [Bucket trial](https://github.com/PGG106/Alexandria/commit/829daf40)
* Berserk reports about 8.6% on a specific Zen 4 vector kernel change with an identical 2,674,956-node bench. PlentyChess’s castling fix retained the previous bench count. A bench can detect unintended search changes while missing an entire protocol error. [Berserk timing](https://github.com/jhonnold/berserk/commit/4bc3a0ec) · [PlentyChess fix](https://github.com/Yoshie2000/PlentyChess/commit/fb2e2b2bb34d49dc934c85e14d05828429c0534d)

## Expected return on finite compute

Ranking is a design prior relative to a basic single-thread search. No numerical Pandamizu Elo estimate is justified. Test costs use the tiers in [Benchmarking](BENCHMARKING.md).

| Order and intervention | Expected strength leverage | Risk and cost to establish | Incremental memory / ARM judgment |
| --- | --- | --- | --- |
| 1. Legal tactical/evasion stages, cheap undo, iterative PVS + TT | High from basic baseline | High correctness risk, perft + exact work + confirmation | 32 MiB shared TT, fixed per-ply lists. Locality useful on both Pis. |
| 2. TT-first, capture and quiet history, SEE for ordering | High, enables selectivity | Medium, fixed nodes + timed confirmation | Small tables per worker, simple integer operations |
| 3. Guarded LMR then null move and verified re-search | High conditional on ordering | High tactical/zugzwang risk, separate confirmations | Minimal per-node data, saves expensive subtrees |
| 4. Tapered positional terms, king safety, passed pawns | Moderate to high from material baseline | Medium, held-out tactics/endgames + timed match | Small tables, profile hot attack recomputation |
| 5. Aspiration and instability-aware time | Moderate, clock dependent | Re-search storms and flags, clock matrix | Negligible memory, calibrate polling per host |
| 6. Bounded futility, continuation history, killers | Uncertain marginal | Order-sensitive, screen then confirm each | Cap or compress tables per worker. Watch cache misses. |
| 7. NNUE | Potentially high ceiling, uncertain practical return | Highest data/rights/parity cost, requires new timed baseline | Weights and accumulators compete with hash and shared cache |
| 8. SMP, advanced pruning, tablebases | Workload dependent, low priority for 1T bot | Concurrency, disk I/O, reproducibility or tactical risk | Threads raise RSS/CPU. Defer tablebases, test required threads separately. |

The wiki documents re-searching promising late moves after reductions and varying protection for tactical moves. It supplies the family of methods. Our constants and exceptions must be tested against our ordering. [Chessprogramming Wiki](https://chessprogramming.org/Late_Move_Reductions)

## Evaluation alternatives

1. **Original HCE first.** Inspectable scoring, cheap test oracle, small offline binary and a reproducible neutral opponent. Its likely ceiling in positional evaluation is the chief cost. Time-box term tuning once profile and match gains flatten.
2. **Pretrained inference.** Arasan’s pinned v11 file is 35,728,640 bytes (Git blob 0b5252a3f38a0da113f6b9cdfb5bc7a3360aa162). Its grant explicitly covers the network directory. Its trainer specifies mirrored king buckets, pawn pairs and 59,808 threat inputs. These must map identically in both perspectives. Stockfish’s nn-cffaa7088d7d.nnue requires its matching features, layer routing, quantization and format hash. A custom small accumulator cannot simply read either file. Arasan is the first candidate for a separately approved compatibility spike. Confirm training-data provenance, upstream notices, exact weight SHA-256 and offline redistribution terms first. Stockfish source licensing alone does not clear a weight download. [Arasan license](https://github.com/jdart1/arasan-chess/blob/11b467f245dd9f00db2c476b780ed6269335b6b5/LICENSE) · [Trainer and format](https://github.com/jdart1/arasan-chess/blob/11b467f245dd9f00db2c476b780ed6269335b6b5/network/arasanv11.rs) · [Stockfish loader](https://github.com/official-stockfish/Stockfish/blob/96b1f64ec4b4bf725e6e5443fe99d14bac003f81/src/nnue/network.cpp)
3. **Original compact net.** A candidate two-perspective shared piece-square transform with 768 inputs × 256 int16 lanes is 384 KiB before heads and biases. Start scalar, compare full recompute vs incremental after every special move, then bit-exact NEON. King buckets multiply the input weights. Quiet self-play samples need deduplication, licensed starts, evaluation perspective, search settings, outcome labels and split by game/opening family. Validate calibration, then play equal-clock matches. Illustrative 10M labels at 1k nodes/label and 0.5M nodes/s cost ~5.6 core-hours for label search alone. Generating games, deeper teachers, epochs, validation and failed runs add cost. At 2B labels that lower-order model is ~1,111 hours before training. Throughput is an assumption, not a Mac measurement. Defer training; reconsider with a licensed corpus, measured pilot throughput and separate budget. [Willow](https://github.com/Adam-Kulju/Willow/blob/10c5a82dff1253dcac51edbc1adafed024a07cdb/README.md) · [PlentyChess](https://github.com/Yoshie2000/PlentyChess/blob/fb2e2b2bb34d49dc934c85e14d05828429c0534d/README.md)

**Memory qualification changes the shortlist.** Arasan's stored weights alone are about 34.1 MiB. With a 32 MiB TT, even that sum exceeds the initial 64 MiB HCE process ceiling before accounting for decoding, stacks and binary. Measure resident decoded size first. An NN trial would need a separately specified memory envelope or a smaller TT shared fairly across both configurations. Patricia's header describes three networks with 768 inputs, 1,024 first-layer lanes and squared clipped activation; Willow uses four input buckets, 768 lanes and different quantization. Both demonstrate smaller feature implementations, but evaluation scales, training distribution and independent asset grants need investigation before proposing reuse. [Patricia inference](https://github.com/Adam-Kulju/Patricia/blob/8a19babe82a4ff6f701121e5e688ee89c164bcb4/engine/src/nnue.h) · [Willow inference](https://github.com/Adam-Kulju/Willow/blob/10c5a82dff1253dcac51edbc1adafed024a07cdb/src/nnue.h)

## Protocol and style sources

The April 2006 UCI text requires asynchronous input, a reply to each stopped search and a wait during ponder. The bot schema and wrapper code above define the actual integration surface. EAS uses win-conditioned sacrifice and short-win measures and material-based draw classifications. Keep component denominators and matched opportunities alongside every aggregate. [UCI specification](https://backscattering.de/chess/uci/) · [Lichess API](https://lichess.org/api) · [EAS list](https://www.sp-cc.de/eas-ratinglist.htm) · [Scoring rules](https://www.sp-cc.de/files/eas_scoring_explanation.txt)

## Session 3 application of the pinned research

The Alexandria move-picker study motivated testing losing captures later
in the move order while preserving them in the tree. Stockfish's selective
scout work and the scale of its null-move tests informed the guarded LMR
and verified null prototypes. The Arasan early-finish wait state informed
the wrapper tests for parked and active pondering. Patricia's path-dependent
material incentives were left for the separate style stage. Here, quiet
history records a cutoff at a piece/destination and stays independent of
root color or sacrifice preference. All engine changes are original C++.
The neutral evaluation trial used passed pawns. The Arasan weight footprint,
format parity work and the Willow training-data scale still require a
separate NNUE decision. No network or engine source was imported into the
playing binary.

## Session 4 strength diagnosis

The S3 experiments asked different questions against different controls.
Quiet history had the largest direct estimate and an independent positive
screen. Its 60-pair interval just crossed zero. With pair SD near 0.30,
+50 Elo has about 46% two-sided power at 60 pairs and 96% at 240.
The new fixed-size test uses the protocol-qualified parent and independent
starts at the same clock. A cold depth-six rebase visited 5,085,822
instead of 5,960,534 nodes (14.7% less) with all scores equal. The
ordering signal comes from quiet cutoffs over one search. It has neither
a negative history update nor context beyond piece and destination.

SEE ordering's positive estimate came against the history build.
Pandamizu's prototype simulates legal recaptures and computes negative
exchange information for ordering, including at qsearch. Extra work per
node can erode the benefit of a smaller tree, and the effect can depend
on quiet ordering. Alexandria stages deferred captures behind quiets
and uses a cheaper threshold query to decide whether a move belongs in
that stage. Those differences motivate measuring exchange activation and
cost on a validated search before reconsidering it. Aspiration had 16
retries over 192 instrumented iterations and a negative 10+0.1
confirmation point estimate. The fixed-depth reduction in work had
limited value under a clock when a failed iteration had to widen.
[Alexandria move picker](https://github.com/PGG106/Alexandria/blob/1c48e415cf55ab6a7579ae323ec800da28a0b044/src/movepicker.cpp)

The standalone S3 LMR rebase removes 33.0% of depth-six work. With
history, the incremental saving is 37.5%. The strongest observed
mechanism does not need SEE or aspiration. The early move ordering
assumption still needs a timed test. Arasan uses depth, move index,
history, and PV context when choosing a reduction. Stockfish gives
quiet histories signed feedback and couples reductions to several
search signals. Pandatran's one-ply guarded LMR saved work but posted
only a 55% score across five internal pairs. Its first null probe
increased work. These are reasons to measure simple guarded reductions
and null separately on a known parent before adopting broader tuning.
[Arasan search](https://github.com/jdart1/arasan-chess/blob/11b467f245dd9f00db2c476b780ed6269335b6b5/src/search.cpp) · [Stockfish search](https://github.com/official-stockfish/Stockfish/blob/96b1f64ec4b4bf725e6e5443fe99d14bac003f81/src/search.cpp) · [Pandatran development trace](https://github.com/philyawj/Pandatran/blob/9e7c4e976be2e3f3ba96eb03fcf416cc13f181b1/benchmarks/README.md)

The selected S3 engine reported median depth seven versus Pandatran's
six in their development pilot, yet scored 31.25%. Different engines'
reported depth has different meaning under selective search. To locate
testable failures, inspect each of the 21 losses through ply 71 with
the frozen full-skill Stockfish 19 artifact. Compare unrestricted against
forced actual move at 20,000 nodes. Take the first decision whose
unrestricted score is at least −125 cp and drops at least 100 cp on the
forced move at both 20,000 and 100,000 nodes. All 21 supplied a case.
Re-search those positions with S3 at 3M nodes. One selected a move
within 70 cp of the anchor's best and improved over the original choice
by more than 40 cp. Twenty did not meet that diagnostic threshold.
Boards, choices, scores and filters are in
`.local/session4/pandatran-diagnosis.jsonl`.
Many cases involve pawn advances in front of a king or quiet improvements
available to the opponent. These selected losses are development probes,
the anchor's scores are estimates, and 3M nodes often buys only one
iteration or less. The evidence supports testing both selectivity and
richer handcrafted evaluation. It cannot isolate an evaluator ceiling.

The M2 sample attributed about half the active leaf samples to staged
move generation and attack checks. Position make/unmake and state-key
construction were also prominent. Static evaluation rarely appeared
at the top of stack because its material and PSQT work is incremental.
The strongest isolated exact-work optimization removes a redundant
legality probe on the quiescence continuation path. The two cold timing
profiles and their preserved work are recorded as S4-QW.
Neither static evaluation cost nor NPS measures positional quality.

NNUE remains an authorization decision. The diagnostic suggests checking
king shelter and activity after the pawn-structure trial if the budget
and stopping counter permit. The existing Arasan-compatible format and
memory caveats still apply. An inference pilot would need an identified
redistributable weight, a separately funded feature parity test and
a fair equal-clock comparison with the best frozen HCE, including Pi RSS.
Large original training has no measured cost or strength case here.

Rechecking the 21 loss positions at a 3M-engine-node budget and
300k reference nodes per unrestricted or forced line shows a small
mechanism shift. The S3 engine, quiet history, history plus LMR, and
the pawn prototype on S3 chose moves within 70 reference cp of best
on 2, 1, 5 and 4 positions, respectively. Median reference loss was
161, 180, 155 and 155 cp. Median relative reported depth was seven
except for LMR at eight. This selected diagnostic favors neither a
claim of strength from history alone on Pandatran nor an evaluation
ceiling. The independent timed comparisons decide both promotion
and external transfer. Data are in
`.local/session4/diagnostic-transfer.jsonl`.

### What survived the Session 4 gates

Quiet history reproduced a gain with four times the S3 confirmation
sample. Guarded LMR retained its fixed-work advantage on a validated
parent and added a confirmed timed gain. A neutral pawn-structure
score added another timed gain after search improvements, establishing
that the original material/PSQT evaluator left useful positional
information on the table. Guarded null move passed timed confirmation
even with a smaller cold tree saving after LMR. These are direct
internal experiments on their immediate parents. The four effects
need not add across control clocks, opponent styles and opening pools.

The full freeze's 10+0.1 matches against both pandas used the same
60 development opening families. Both paired intervals cleared even.
The previous S3 deficit versus Pandatran was at 5+0.05 on different
book starts. The new comparison establishes the head-to-head result
under the new conditions. It cannot assign Pandatran's earlier edge
to a single heuristic. The retained stack now reports greater median
depth within the new matches. That observation and the pawn
confirmation support the search-efficiency and evaluation hypotheses
together.

The king-shelter implementation remained inconclusive at its
predeclared cap. The historical king-exposure failures still support
considering richer evaluation. A fresh trial would need a different,
specifically motivated mechanism, such as attack-weighted danger or
piece activity with measured overhead. The clear handcrafted gains give
no evidence that NNUE is a prerequisite for further progress. A
separate offline inference evaluation could be justified for a higher
competitive target once a compatible weight and its rights are known.

## Session 4B · competitive handcrafted candidates

The main evidence is Session 4's repeatable gain from better ordering,
selectivity and pawn structure. Its S3 loss review found quiet
improvements and king exposure among the unresolved decisions. The S4
profile also put move generation and attack checks at the top of the
sample. Together these observations favor terms that provide new
position information and search changes that avoid unnecessary visits.
S4 shelter reached an inconclusive SPRT at its cap. The ranked queue
leaves it and aspiration frozen in the experiment archive.

| Priority | Mechanism and expected leverage | Risk or limiting cost |
| --- | --- | --- |
| 1. Tapered mobility | Differentiate blocked or pinned-down pieces on the same square. Use the existing rays and exclude enemy pawn-controlled destinations. | Occupancy-dependent work at each evaluated leaf. Compare useful depth as well as node speed. |
| 2. Guarded reverse futility | Skip clearly winning shallow scout subtrees, outside the depth range of the existing null probe. | Static score may miss initiative. Restrict to high margins and reuse material, check and rule safeguards. |
| 3. Signed quiet history | Correct stale positive history when real earlier quiet tries fail and another quiet cuts off. | Extra updates change ordering and therefore effective LMR. Qualify separately. |
| 4. Threshold capture ordering | Session 3's broad exchange simulation could erase a tree benefit. Use threshold short-circuiting and leave quiescence alone. | Approximate pin handling may defer sound captures. Hash move, evasions and legal enumeration remain protected. |

The mobility model follows the idea of filtering pawn-controlled
destinations. It neither counts full legal moves nor treats an
attacked square as tactically safe. Reverse futility uses a beta bound
and separate draw/terminal gates. Alexandria's pinned staged picker
motivates separating a losing-capture ordering decision from a pruning
decision. Signed feedback draws on the history study in Session 4.
The implementations and weights are original Pandamizu code.
[Mobility](https://www.chessprogramming.org/Mobility) ·
[Reverse futility](https://www.chessprogramming.org/Reverse_Futility_Pruning) ·
[Threshold exchange](https://www.chessprogramming.org/Static_Exchange_Evaluation) ·
[Alexandria pinned picker](https://github.com/PGG106/Alexandria/blob/1c48e415cf55ab6a7579ae323ec800da28a0b044/src/movepicker.cpp)

### Independent-opponent ladder

| Family | Historical local profile | Next comparable rung |
| --- | --- | --- |
| Arasan v26.1, official pinned NEON build, MIT | Elo 2050 and 2150 at 5+0.05. The latter was near even with frozen S4. Elo 2250 previously exceeded v0's practical challenge band. | Try 2250 on fresh paired families if the selected engine remains competitive against 2150. Retain 2050 as a historical lower rung. |
| Stockfish 19, pinned M2 build, GPLv3 | Skill 5 at 5+0.05 nearly even with frozen S4. | Try Skill 7 on fresh starts if the selected engine remains competitive at Skill 5. Skill can sample a legal move outside its displayed PV. |
| Patricia 5.1 and Willow 4.0.0.1, MIT | No local calibrated lanes. The official tagged asset lists have Linux/Windows builds, with no macOS ARM64 artifact. | Consider native-source builds and small calibration pilots. The public pool shows competitive full-strength programs and does not predict a score against Pandamizu. |
| Euwe v2.1.0, C++ under Apache-2.0, `47accc63724e7487b13475510dddad801f780e3c` | An additional HCE reference with automatically tuned terms. The tagged binaries are Linux/Windows. | Candidate for a separately pinned native build and calibration as a third family. No source or build parity qualified in 4B. |

Each ladder rung is identified by its clock, options, binary and
referee. Configured Elo, unrated local match Elo and public pool
ratings measure different things. The 4B ladder uses the verified
external executables already present on the M2. Match-side network
assets belong to those existing external programs. No assets move
into the Pandamizu engine or its packaging.
[Arasan release](https://github.com/jdart1/arasan-chess/releases/tag/v26.1) ·
[Stockfish 19](https://github.com/official-stockfish/Stockfish/releases/tag/sf_19) ·
[Patricia release](https://github.com/Adam-Kulju/Patricia/releases/tag/5.1) ·
[Willow release](https://github.com/Adam-Kulju/Willow/releases/tag/4.0.0.1) ·
[Euwe repository](https://github.com/JoostHouben/Euwe-chess-engine) ·
[Euwe release](https://github.com/JoostHouben/Euwe-chess-engine/releases/tag/v2.1.0) ·
[CCRL pool](https://computerchess.org.uk/4040/index.html)

### Interpretation after qualification

Mobility's 21.3% median reported NPS cost in the direct match
coexisted with comparable reported depth and +120.4 Elo
[+82.6, +159.4] on 120 fresh pairs. The position-dependent information
was useful enough to overcome its compute cost on the M2. The result
also transferred at 30+0.3, at fixed nodes, and in Chess960.
Static branch-count and speed proxies would have favored reverse
futility, which reduced sampled depth-six work 43.9% but missed the
clocked screen. Signed history's capped +20.5 estimate leaves smaller
search gains unresolved. Cheaper exchange ordering was near even
in its screen and did not earn a confirmation.

Skill 7 is a credible nearer outside target. The 2250 Arasan rung was
much harder than the 2150 rung in this setup, and the matched
comparison shows an unresolved change near its score floor. These
lanes use distinct opening schedules across strength settings. Choose
any future intermediate rung through a fresh calibration before
committing tournament resources. The new handcrafted gain supports
another focused HCE session if competitive strength remains the next
priority. Network inference remains a separate owner decision.
[Complete 4B comparisons](https://github.com/philyawj/Pandamizu/blob/6bc0af53bb1a7947d6b24eaea262df77a60263c3/docs/HANDOFF.md#match-qualification)

## Session 4C · isolating weaknesses and cost

Review the first eight 4B losses against Stockfish 19 Skill 7. For
each Pandamizu move at plies 16–63, compare full-strength Stockfish
at 100,000 requested nodes with a separate search restricted to
the played move. Keep the first case per game with an unrestricted
absolute score below 180 cp and a drop of at least 100 cp. Six
games supplied a case. For instance, `11...Qb4` delayed castling
(`11...O-O` was preferred) and `13.Nf4` allowed `13...exf4`
in the returned line. The other examples involved tactical replies
to pressure, an exchange sequence and a possible queen capture.
The selected moments had 0.904–2.337 seconds remaining after the
move, with reported depths seven through ten. A clock-expired
fallback is a poor explanation for these examples. Reference
scores and lines are diagnostic and come from a shallow, selected
sample. They cannot isolate static scoring, realized tactical depth,
reduction policy or the availability of a quiet defensive reply.
Boards, clocks and probe commands are in `.local/session4c`.

The archived coverage profile of the byte-reproduced 4B source
gives a workload rather than a time attribution. Of 3.17M total
search visits at cold depth six, 2.89M were quiescence and about
2.65M called evaluation. The evaluator invoked about 24.1M
four-direction reach kernels, with about 30.6M more invoked from
attack tests. On the same workload, 282k main nodes probed the TT.
About 75.8k probes returned an entry with compatible history and
rule count. At sufficient depth and in scout windows, 66.9k
same-board candidates reached the history check, 39.6k passed it
and 37.7k returned a bound. The incompatible entries can still
order a move. This quantifies one reason a faster leaf and more
reusable board-only information may matter. Reusing bound scores
more freely would require a separate repetition/claim safety
argument and oracle work.

The sample included about 34k eligible reduced scouts before the
check guard and 339 full-depth scout retries. Ordering can change
which quiets become reduced, but the count gives a weak case for
targeting these retries alone. The 4B signed table supplied no
independent promotion, so the new search trial only changes the
signal provided by the parent move. Static piece complementarity
separately tests whether stable pawn-supported minor placement and
control of both bishop color complexes add useful information
beyond instantaneous mobility.

Euwe v2.1.0 remains a relevant handcrafted reference. Upstream
reports +279.5 ±15.4 Elo in 3+0.1 self-play against its earlier
version without tablebases. The accompanying repository documents
BMI2 as a requirement. That blocks a straightforward native ARM64
build on M2 and Pi, and an ARM port or x86 emulation would define
a distinct opponent. Defer that lane. Patricia 5.1 and Willow
4.0.0.1 remain attractive references with tagged Linux/Windows
downloads and no calibrated native M2 build in this session.
The existing native Stockfish Skill 7 and Arasan 2200 ladder
provides two independent families with fewer configuration
confounds. [Euwe repository](https://github.com/JoostHouben/Euwe-chess-engine) ·
[Euwe releases](https://github.com/JoostHouben/Euwe-chess-engine/releases) ·
[Patricia 5.1](https://github.com/Adam-Kulju/Patricia/releases/tag/5.1) ·
[Willow 4.0.0.1](https://github.com/Adam-Kulju/Willow/releases/tag/4.0.0.1)

### What qualified in Session 4C

Compact slider arithmetic preserved score and search work and
recovered a substantial fraction of the wall-time gap introduced by
mobility. Several million reach comparisons plus a forced fallback
check and the ARM64 `rev` code generation support the portability
case. Performance on a real Pi is still open. The tested king term
and minor package did not cross the promotion boundary. The
continuation ordering crossed the lower boundary even though a
small fixed-depth sample needed fewer full-depth scout retries.

The two independent opponents showed opposite matched differences
on the first schedule, and neither result reproduced on fresh
families in reversed test order. This and the clean direct match
support treating 4C as an efficiency checkpoint. The failed
predeclared promotions narrow the attractive handcrafted queue at
the available experimental power. The older mobility gain, the
conservative history check on TT bounds and the continuing cost
of leaves all leave credible opportunities for later work.
[Full match results](HANDOFF.md#direct-and-transfer-results)

## Session 5 · opportunity frequency and the meaning of 8 cp

Patricia's path-sensitive incentives motivated testing whether an original
root preference could be observed independently of tree scoring. The
4C PVS loop made this distinction consequential. Most trailing moves
only carry bounds. A good-looking returned score at alpha often says
little about the cost of choosing the move.

To estimate the scale of the proposed gate, fit a local linear outcome
slope over mover scores between −100 and +100 in the independent 4C
direct games. The units below are percentage points of game score per
eight HCE cp. Intervals resample whole opening families, 2,000 draws.

| Nonpawn phase | Positions | Families | Change, pp [95%] |
| --- | ---: | ---: | --- |
| Early (17–24) | 8,096 | 118 | 1.07 [0.43, 1.74] |
| Middle (9–16) | 2,656 | 95 | 1.79 [0.78, 2.83] |
| Late (0–8) | 2,876 | 69 | 1.65 [0.51, 2.97] |

These observational slopes mix future play and position difficulty.
They give no guarantee of ≤1 pp loss on individual move substitutions.
The full-window feasibility replay of 120 development FENs at fixed
depth six found 50 positions with a top-three move within eight cp.
Thirteen contained both a checking and a nonchecking best reply, and
only four had a checking reply to the top choice and an eligible
nonchecking alternative. The median unrestricted three-line search
cost 630,526 nodes. This diagnoses two distinct obstacles for the
bounded design: expensive exact alternatives and a rare directional
opportunity even when more alternatives are available.

If the owner authorizes another personality investigation, first build
a larger independent collection of *verified opportunities* using a
prespecified pool and acceptance rule. Retain a separate natural-frequency
sample to estimate recognizability in ordinary play. Evaluate an objective
narrow-window alternative search on development data and include checks
that retain compensation over several replies. Compare against the same
additional-work control. A broader pressure or resilient-defense rubric
would need its own independent referee agreement and promotion test.

## Session 5B · evaluate supported activity and defensive exposure in the tree

The owner authorized two original handcrafted evaluation experiments
after the Session 5 root verifier returned identical decisions across
240 positions. Position scoring gives a coherent positional preference
throughout a principal variation and avoids paying for a separate exact
root alternative. It also changes the search tree. Quiescence can
stand pat at a different score, guarded null probes can activate at
different nodes, and quiet ordering learns from different cutoff
outcomes. Equal requested nodes, equal completed depth subsets and an
independent referee help distinguish evaluation effects from time and
selection effects. They cannot establish timed playing strength.

Patricia's pinned search provides a useful precedent for player-relative
incentives. Its project's published description and release history also
show that style mechanisms and strength must be measured together under
their actual operating configuration. Pandamizu's first candidate uses
support and access within the position. Its second fixes the defended
king to the root mover and lets ordinary search resolve the consequences.
No external playing code, weights or assets enter Pandamizu.
[Patricia pinned search](https://github.com/Adam-Kulju/Patricia/blob/8a19babe82a4ff6f701121e5e688ee89c164bcb4/engine/src/search.h) ·
[Patricia project and release notes](https://github.com/Adam-Kulju/Patricia/releases)

Neutral already measures reach after excluding enemy pawn attacks, so
adding more per-piece mobility would largely repeat the existing signal.
Supported activity instead counts joint access and defended footholds.
This differs from the 4C minor package's fixed pawn-outpost criteria and
bishop pair, and avoids requiring an expensive dynamic attack map.
The king experiment uses opposing piece access through pawn gaps and
one root-relative defended side. Session 4's shelter experiment scored
pawn shield and storms, and 4C's ring-contact bonus rewarded attack
on the opponent's king. The two new objectives have distinct predictions
and separate independent position labels.
[Mobility](https://chessprogramming.org/Mobility) ·
[Outposts](https://chessprogramming.org/Outposts) ·
[Classical king evaluation](https://chessprogramming.org/CPW_King)

The first candidate-blind sample again found that multiple quiet
alternatives can be hard to verify at close independent scores.
Testing additional positions from the same archived game can increase
the conditional opportunity pool while keeping one observation per
opening family. Frequency in normal play still requires the unfiltered
sample. Referee PV snapshots represent one continuation, attack
geometry may include pins, and a deeper referee can change either
the ranking or the reply. These uncertainties motivate explicit
opportunity counts, adverse rows and separate match qualification.

A style-aware move ordering could carry a positional signal into cheap
scout searches while preserving the nominal score. In a full fixed-depth
search that only saves work, unless a tie changes or a selective search
reduces a different move. The earlier continuation-ordering trial
changed the reduction workload and fell short in its timed test.
Broader root choice can retain a principled objective score constraint,
but the Session 5 full-window diagnostic measured a substantial cost
before any selection. A future bounded root trial would need a
different verified set of opportunities and evidence that a small
number of additional reply comparisons changes choices at ordinary
clocks. Session 5B used ordinary search for both evaluators and
made no dedicated ordering or extra-root-work change.

## Session 5C · what a recognizable decision looks like

A style should identify decisions under comparable objective conditions and
leave a repeated signature over a trajectory. A quiet move can lose the
initiative. A forcing capture can prevent counterplay and preserve a plan.
Study what survives the opponent's response and how many usable continuations
remain. Measure material, king exposure, game length and EAS as descriptors
with denominators. A change in any one of them has several explanations.

| Source | Observed mechanism or measurement | Implication for Zen |
| --- | --- | --- |
| Patricia 5.1 release and inspected project pin `8a19babe`, C++, MIT | Project history describes aggressive data and search incentives. The pinned tree uses material history, root color, evaluation and phase for sacrifice incentives, and capture history for search priority. Release 5.1 describes diminishing returns under the current method. | A signal can act in both value and selective search. The published style evidence is for the combined system, so source inspection cannot assign causal effects to individual components. Study the choices and objective cost of each, using original code. [Pinned source](https://github.com/Adam-Kulju/Patricia/blob/8a19babe82a4ff6f701121e5e688ee89c164bcb4/engine/src/search.h) · [5.1 notes](https://github.com/Adam-Kulju/Patricia/releases/tag/5.1) |
| Rodent IV, C++, GPLv3 | The author documents selectable HCE personalities with many position-scoring controls. The profiles include attacking and positional systems. Opening book and strength-related settings can also affect the observed games. | Handcrafted families can express different tradeoffs. Evaluate comparable starts, identical search limits and selected features as a coherent hypothesis. [Author's project documentation](https://www.pkoziol.cal24.pl/rodent/rodent.htm) · [Profile index](https://github.com/nescitus/rodent-iv/blob/master/personalities/basic.ini) |
| Leela Chess Zero v0.30 | WDL rescaling models changes in conversion and draw likelihood with opponent strength and clock. The implementation distinguishes reported evaluation and the value used to search. | Expected score and risk can rank similar lines differently. Pandamizu has no calibrated model for an individual opponent or a WDL head. Treat reply sets as plausible stress cases and keep the objective minimax estimate primary. [WDL implementation](https://lczero.org/blog/2023/07/the-lc0-v0.30.0-wdl-rescale/contempt-implementation/) |
| Donkers and van den Herik, 2004 | Opponent-model and probabilistic opponent-model search can exploit an opponent with a different decision policy. A misestimated continuation or opponent strength can make the result worse even with some correct assumptions. | Compare multiple credible replies without assigning invented probabilities. Keep dangerous known replies in scope and distinguish forced play from optional risks. [Opponent Models in Games](https://www.ercim.eu/publication/Ercim_News/enw57/donkers.html) |
| Zahavy et al., revised 2024 | The authors measure behavioral differences with piece-occupancy trajectories, choice variation and opening-specific match performance. Some diversity designs and deliberation variants did not help. | Pair opening and color, report effects across position types, and at game level record where and for how long a playable idea survives. The paper's neural mechanisms are outside this experiment. [Diversifying AI](https://arxiv.org/abs/2308.09175) |
| Chessprogramming Wiki and EAS | Safe and relative mobility describe restricted access and available activity. EAS derives aggression partly from sacrificial and short wins, with outcome-conditioned counts and material-defined draw classes. | Safe geometric reach is a hypothesis about usable activity. A deep move/reply and trade audit is needed to distinguish reach from tactics. Use EAS components only on comparable games. [Mobility](https://www.chessprogramming.org/Mobility) · [EAS scoring](https://www.sp-cc.de/files/eas_scoring_explanation.txt) |

For this session, **sustainable pressure** means multiple useful resources
survive strong replies. **Resilience** means useful pieces and safe routes
remain available when the opponent presses. **Restriction** means removing
an opponent's useful destinations or forcing them to respond to a credible
threat. **Maneuvering** improves the least useful piece or changes the point of
attack. An active defense, forcing move or suitable trade can produce any of
these effects. Retain phase, mover advantage, material change, and forcing
status so no single behavior stands in for the full philosophy.

Session 5 had both an architecture problem (only two verifications completed)
and a narrow opportunity definition (one mixed example per split). Session 5B
established that scores can steer search, and independently exposed weak
directionality and a tactical tradeoff. Its strict unconditional disagreement
gates added a requirement without characterizing the move differences. Removing
that floor would leave the measured directional evidence and safety failure
intact. The primary unknown is whether cheap, runtime-available information can
predict a broad, independently verified chess distinction at useful depth.

A fresh source check confirms the distinction between Patricia's inspected
development snapshot and release 5.1 at `f1ee4273`. In the tag, the first
evaluation incentive asks whether the evaluation compensates for a
material deficit. A separate incentive scans sustained deficits in game
history. Material and score gates, phase selection and capture-history
updates affect choices through ordinary search. The version changes
matter when reproducing the author-reported EAS or strength. Rodent IV's
`cEngine::Evaluate` branches between conventional mobility and a
rebalanced scoring option. Its Petrosian preset weighs the opponent's
attack more heavily than its own and specifies other positional
weights. This is an inspectable asymmetry in a profile. A player-name
preset alone supplies no evidence of human imitation or strength parity.
The Session 5C policies use neither project's code, evaluation constants
or assets. [Patricia 5.1 search](https://github.com/Adam-Kulju/Patricia/blob/f1ee4273c6e6068bd6ec0d53ca91c1c391543f85/engine/src/search.h) · [Rodent IV evaluator](https://github.com/nescitus/rodent-iv/blob/e8d84c8c8c189a1cf4eb27c578fc573af3b916d2/sources/src/eval.cpp) · [Rodent IV Petrosian profile](https://github.com/nescitus/rodent-iv/blob/e8d84c8c8c189a1cf4eb27c578fc573af3b916d2/personalities/petrosian.txt)

### What the first development diagnostics isolated

In the first 32 independently labelled enriched development cases,
frozen Pandamizu's restricted same-depth evaluation placed the high
move within 16 internal cp of its own selected move on 20 cases at
300k and 21 at 1M. That number rises to 26 at each budget for a 48 cp
margin. The high move is absent from some practical candidate windows,
and the search already assigns many of the other high moves a
competitive score. Even in the latter cases the shallow predictor
or the searched-line preference seldom moved the result toward the
referee label. Widening PVS without a preference also changed decisions
and sometimes delayed a useful depth. This explains why more apparent
activity in the candidate alone is insufficient.

Arasan with matched depths eight and ten confirmed only a subset of
the 24 sampled Stockfish objective comparisons. Some sampled positions
are evidently unstable across referee choices, even when the
original Stockfish score and two replies met the preregistered checks.
The project now has a way to measure that uncertainty. More agreement
work on strategic consequences and whole trajectories would be more
informative than stronger bonuses on either of these predictors.
