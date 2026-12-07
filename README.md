# Pandamizu

Pandamizu is an original C++20 UCI chess engine for the OneZenPanda project.
It plays standard chess and Chess960 with a tapered handcrafted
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

Session 4B independently confirmed tapered piece mobility. Session
4C retains that evaluator and uses compact sliding attacks for the
same scores and fixed-node search with lower cost on Apple Silicon.
See the [handoff](docs/HANDOFF.md), [protocol results](docs/UCI.md),
and [roadmap](docs/ROADMAP.md) for measured results and qualification.
Original engine code is available under the [MIT license](LICENSE).

Session 5 adds experimental `Style` values `Zen` and `Verify` and
an experimental `Time Policy` value `Adaptive`. Zen and Neutral chose
identical moves on the 240-position style probe. The recommended
configuration remains `Style=Neutral`, `Time Policy=Fixed`, one thread,
32 MiB hash and pondering off. See [personality measurements](docs/PERSONALITY.md)
and the [UCI options](docs/UCI.md#session-5-experimental-options).

Session 5B tests `Style=Zen Eval` for supported piece activity and
`Style=Zen Defense` for resilience around the mover's king. Both missed the
registered activation threshold. Use frozen Session 4C Neutral/Fixed
for competitive play.
[Session 5B evidence](docs/HANDOFF.md) · [UCI details](docs/UCI.md#session-5b-experimental-style-options)

Session 5C adds two opt-in research profiles. `Zen Replies` samples
plausible opposition at the root, and `Zen Lines` compares positional
access over searched continuations. Neither profile established a recognizable playing identity. The independently labelled
corpus, matched-work ablations, and tactical evidence are in the
[Session 5C report](docs/HANDOFF.md). The competitive configuration
continues to use frozen Session 4C Neutral/Fixed.
