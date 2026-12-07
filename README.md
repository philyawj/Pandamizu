# Pandamizu

**Chop wood. Carry water. Play chess.**

Pandamizu is an original C++20 UCI chess engine for standard chess and
Chess960, developed for the OneZenPanda Lichess bot. *Mizu* (水) means water
in Japanese. It reflects the project's emphasis on patience, adaptability
and steady improvement. The v1.0 release candidate plays the Neutral
profile with Fixed time management. Zen personality research is deferred
and remains available in the project history. [Project research](docs/PERSONALITY.md)

The engine combines iterative deepening, principal variation search and
quiescence with an original handcrafted evaluation. The evaluator uses
tapered material, piece-square, pawn-structure and mobility terms. Its
compact sliding-attack tables and configurable transposition table suit
small hosts. Search needs neither a network connection nor external
weights, books or Python packages.

## Build and run

Use CMake 3.20 or newer and a C++20 compiler with thread support.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
printf 'uci\nisready\nquit\n' | build/pandamizu
```

In a UCI GUI, select `build/pandamizu` as the engine executable. For a
terminal search, run it interactively, send `position startpos` and
`go depth 6`, and wait for `bestmove`. Supported limits include clock,
depth, nodes, mate, movetime, infinite, restricted roots and explicit
ponder. MultiPV returns distinct scored lines. One-thread, single-PV
cold searches with fixed work produce reproducible results.
[Protocol, option ranges and examples](docs/UCI.md#v10-rc1-interface)

## Platform and operating profile

The recommended profile is one search thread, 32 MiB hash, 75 ms engine
move overhead, one PV and pondering disabled. Two-thread search and
genuine ponder are available for optional use. Use the pinned
lichess-bot client with the token-free example. [Deployment and rollback](docs/DEPLOYMENT.md) ·
[Example configuration](examples/lichess-bot.yml)

The M2 macOS build is the native reference. Linux ARM64 and x86-64
artifacts are built with portable baseline instructions. Raspberry Pi 4
and Pi 5 are intended ARM64 targets. Consult the compatibility matrix
for the exact OS, build and execution coverage before deployment.
[Platform matrix and checksums](docs/RELEASE.md)

On the Apple M2, a cold 32-position Release batch at depth six searched
3,176,761 nodes in a median 0.601 s. Results matched frozen Session 4C
in depth, nodes, scores and PVs. Performance depends on positions,
limits, hash and hardware. At 10+0.1 on the same M2, the candidate scored
92.97% against Pandafish v1.0 and 78.13% against Pandatran checkpoint 10
over 384 held-out games per opponent. [Qualification record](docs/HANDOFF.md)

## License

Pandamizu's original source is MIT-licensed. See the release files for
the bundled runtime notices and the other tools used in evaluation and
testing. [MIT license](LICENSE) · [Attribution and builds](docs/RELEASE.md)
