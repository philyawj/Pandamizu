# Pandamizu

Pandamizu is an original C++20 UCI chess engine for the OneZenPanda project.
It plays standard chess and Chess960 with an incremental handcrafted
evaluation and a configurable hash table. Neutral analysis supports up to
32 distinct root lines through MultiPV and one or two search threads.
It runs offline and supports real pondering when the UCI client requests it.

## Build and verify

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
./build/pandamizu
```

Enter `uci`, `isready`, `position startpos`, then `go depth 5` on separate
lines. Send `quit` after the engine prints `bestmove`. Set `UCI_Chess960`
before sending a Chess960 position. The defaults are 1 thread, 32 MiB hash,
75 ms move overhead, Neutral style and pondering off.

The differential, protocol and benchmark suites use Python and the pinned
development-only `chess` package.

```sh
python3 -m venv .local/venv
.local/venv/bin/python -m pip install -r tests/requirements.txt
.local/venv/bin/python tests/differential.py build/pandamizu
.local/venv/bin/python tests/protocol.py build/pandamizu .local/protocol
.local/venv/bin/python tests/bench.py build/pandamizu .local/bench
cmp benchmarks/neutral-selected-signature.json .local/bench/signature.json
```

Session 4 retained quiet cutoff history, guarded late-move reductions,
tapered pawn structure, and guarded null move after independent confirmations. See the [handoff](docs/HANDOFF.md) for measured results,
[protocol notes](docs/UCI.md) for UCI coverage, and the
[roadmap](docs/ROADMAP.md) for the remaining qualification stages.
Original engine code is available under the [MIT license](LICENSE).
