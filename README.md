# Pandamizu

**Chop wood. Carry water. Play chess.**

Pandamizu is an original, lightweight C++20 UCI chess engine for standard
chess and Chess960. *Mizu* (水) means water in Japanese and reflects the
project's inspiration: patience, adaptability and quiet strength.

The engine combines handcrafted evaluation with iterative deepening,
principal variation search and quiescence. It supports one or two search
threads, configurable hash, MultiPV analysis and genuine UCI pondering.
Its compact attack tables keep the memory footprint small. The executable
runs offline with no NNUE weights, opening books or other runtime data.
[Engine architecture](docs/ARCHITECTURE.md#v10-release) ·
[Personality research](docs/PERSONALITY.md)

## Download or build

v1.0 binaries are available for Apple Silicon macOS, Linux AArch64 and
Linux x86-64. The macOS package targets 26.6 and was verified on an Apple
M2 running macOS 26.6.2. Both Linux binaries are static cross-builds.
Hosted Ubuntu x86-64 checks exercise a native source build. Raspberry Pi
4 and 5 are intended Linux AArch64 targets, with native qualification
still ahead. [Download Pandamizu v1.0](https://github.com/philyawj/Pandamizu/releases/tag/v1.0) ·
[Checksums, build details and platform coverage](docs/RELEASE.md)

For a source build, use CMake 3.20 or newer and a C++20 compiler with
thread support.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
printf 'uci\nisready\nquit\n' | build/pandamizu
```

Select the executable in a UCI GUI or run it interactively. Send
`position startpos` and `go depth 6`, then wait for `bestmove`.
[UCI commands and option ranges](docs/UCI.md#v10-interface)

## Shared-host settings

Use one search thread, 32 MiB hash, 75 ms engine move overhead, one PV
and pondering off. v1.0 plays the Neutral profile with built-in Fixed
time management. The credential-free lichess-bot example uses one
concurrent game. Live deployment through OneZenPanda is a future
milestone. [Deployment and rollback](docs/DEPLOYMENT.md) ·
[Example configuration](examples/lichess-bot.yml)

## Qualification

On an Apple M2 at 10+0.1, the behavior-equivalent RC1 scored 92.97%
against Pandafish v1.0 and 78.13% against Pandatran checkpoint 10, with
384 held-out games per opponent. The native RC1 probe reported about
4.66 million nodes per second on one thread and about 34 MiB peak RSS
in the default direct probe. Zen personality research is deferred for
v1.0. [Match conditions and paired intervals](docs/RELEASE.md#competitive-results) ·
[Qualification record](docs/HANDOFF.md#session-6-handoff--pandamizu-v10-rc1)

## License

Pandamizu is MIT-licensed. The Linux archives also carry the notices
for their bundled runtimes. [MIT license](LICENSE) ·
[Runtime and benchmark provenance](docs/RELEASE.md#licensing-and-provenance)
