# Pandamizu v1.0

**Chop wood. Carry water. Play chess.**

The first stable release of Pandamizu is an original C++20 UCI engine
for standard chess and Chess960. It uses handcrafted evaluation and
runs offline without NNUE weights. It supports one or two search
threads, configurable hash, MultiPV and genuine UCI pondering. The
shared-host profile uses one thread, 32 MiB hash, one PV, 75 ms engine
overhead, built-in Fixed time management and pondering off.

## Competitive results

The qualified RC1 played these color-reversed, held-out matches on the
Apple M2. The final v1.0 build changes the UCI name and reproduces RC1
and frozen Session 4C fixed-work results. In the primary matches,
Pandamizu used one thread and 32 MiB hash, with pondering off.
Clock notation is base seconds plus increment seconds.

| Opponent and condition | Games | W/D/L | Score | Paired 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Pandafish v1.0, standard 10+0.1 | 384 | 348/18/18 | 92.97% | 90.63–95.18% |
| Pandatran checkpoint 10, standard 10+0.1 | 384 | 274/52/58 | 78.13% | 74.48–81.64% |
| Pandatran checkpoint 10, standard 30+0.3 | 36 | 24/6/6 | 75.00% | 63.89–84.72% |
| Stockfish 19 Skill 7, standard 5+0.05 | 48 | 12/14/22 | 39.58% | 30.21–48.96% |
| Arasan 26.1, configured Elo 2200, standard 5+0.05 | 48 | 24/5/19 | 55.21% | 42.71–67.71% |
| Stockfish 19 Skill 7, Chess960 10+0.1 | 48 | 10/16/22 | 37.50% | 26.04–48.96% |

The primary paired 97.5% intervals were 90.36–95.44% against Pandafish
and 73.96–82.16% against Pandatran. The paired 98.75% intervals were
89.97–95.70% and 73.44–82.55%, respectively. These are head-to-head
scores under the specified match settings.
[Committed results ledger](../benchmarks/session-6/results.json) ·
[Match protocol](BENCHMARKING.md#session-6--v10-release-qualification)

## Download and verify

Download the relevant `.tar.gz` and `SHA256SUMS` from the release page.
Compare the archive digest with the matching line in `SHA256SUMS`
before extracting. For example, on Apple Silicon run the following.

```sh
grep '  pandamizu-v1.0-macos-arm64.tar.gz$' SHA256SUMS | shasum -a 256 -c -
tar -xzf pandamizu-v1.0-macos-arm64.tar.gz
cd pandamizu-v1.0-macos-arm64
printf 'uci\nisready\nquit\n' | ./pandamizu-v1.0-macos-arm64
```

On Linux, substitute the appropriate platform suffix and use
`sha256sum -c -`. The executable reports `id name Pandamizu v1.0`
followed by the options, `uciok` and `readyok`. For GUI play, select the
extracted executable as the engine.
[GitHub release](https://github.com/philyawj/Pandamizu/releases/tag/v1.0) ·
[UCI options](UCI.md#v10-interface)

## Platform compatibility

| Package | Target and runtime | Qualification |
| --- | --- | --- |
| macOS ARM64 | Apple Silicon, minimum macOS 26.6, system libc++ and libSystem | Final binary verified on Apple M2 with macOS 26.6.2. RC1 completed real-clock, cancellation and two-hour sustained tests on the M2. |
| Linux AArch64 | 64-bit Linux, baseline ARMv8-A and static musl/C++ runtime | Reproducible cross-build and static ELF inspection. Intended for compatible Raspberry Pi 4 and Pi 5 systems. Native qualification is pending. |
| Linux x86-64 | 64-bit Linux, baseline x86-64 and static musl/C++ runtime | Reproducible cross-build and static ELF inspection of the release binary. Hosted Ubuntu functional checks exercise a separate native source build. |

The RC1 single-thread M2 timed probe reported about 4.66 million nodes
per second. The default native direct probe measured about 34 MiB peak
RSS. The macOS package retains the qualified 26.6 deployment target.
Linux packages have no dynamic interpreter or glibc requirement.
Native Pi qualification and live Lichess testing are separate future
milestones. [M2 qualification record](HANDOFF.md#session-6-handoff--pandamizu-v10-rc1) ·
[Pi checklist and rollback](DEPLOYMENT.md) ·
[OneZenPanda on Lichess](https://lichess.org/@/OneZenPanda)

## Artifact manifest

The final source is the `v1.0` tag. The version-only build input
commit is `7ac60735ae320a366b48d4ee8f89bdd44b56d3b6`.
Its `src` tree is `083a77d81fa887a77c397b32c9a10c897764d572`;
the final `CMakeLists.txt` blob is
`935c33b05aa1027a83dfb248150cd77a8da932c4`.
Two separate source archives reproduced each executable with the
pinned toolchains. The Linux rebuilds used independent Zig caches.
The normalized archives reproduced byte-for-byte and preserve
executable permissions.

| File | SHA-256 of archive | SHA-256 of executable inside |
| --- | --- | --- |
| `pandamizu-v1.0-macos-arm64.tar.gz` | `49d88ff2affd24336f994791b31e607748d60b519e3cec95210846a68154d512` | `a5212f0859eef84c3438346e23e4fb9a05fcaf373cc9a4a63de8d654d144f3a7` |
| `pandamizu-v1.0-linux-aarch64.tar.gz` | `22c785347834266d57af9a37a608768ace388e5b8f26e0be7abdfc36f49f4563` | `87949a5d77ec7fbd288739d2b0a007c8e360b65a9ad215f5815ec6dcdda334dd` |
| `pandamizu-v1.0-linux-x86_64.tar.gz` | `2a1db74c9e318dfc20fca6c2bcefae2cd95aa3659bc5307cbd30f72ff5118cdc` | `7646ed0ba96018f5f83c304d561bb5561cfb0d5357ba113ecbd6a68659d1bb55` |
| `SHA256SUMS` | `5db5c58b3ada7ff6829493de4f42cdc54883f6a42826070ff995a5f98c7bf6ed` | — |

The fixed-work signature for v1.0, RC1 and Session 4C is
`01fd460943a607a8777a5ff2fb1425a8ecdf3869121320df1842b252851ce125`.
The position and search source files and their compiled macOS objects
match both predecessors byte for byte. The final handshake exposes
the same options as RC1.
[Final verification](HANDOFF.md#session-6b-handoff--pandamizu-v10)

### Historical RC1 artifact manifest

Session 6 qualified source
`49546cfe8dd2a27d693b3b059c94afd940f39202` against the immutable 4C
control `02a206b81d8e11ca99d387a11b819de8dca05c04`.
The original envelope is preserved at `.local/session6/artifacts`.
[RC1 freeze record](../benchmarks/session-6/freeze.json) ·
[Contemporaneous build notes](https://github.com/philyawj/Pandamizu/blob/930e2c2140688f06308827c67b48808e9efdecc9/docs/RELEASE.md)

| RC1 executable | SHA-256 |
| --- | --- |
| `pandamizu-v1.0-rc1-macos-arm64` | `523b82a07a3028ca4d356e2f0e7d140223cf2c391cfc37e0a098c3b9732ae070` |
| `pandamizu-v1.0-rc1-linux-aarch64` | `67f13d9a321284823ae647bb49ba500c8bf79a72da1f7d6cd9dbb2e9af43a04b` |
| `pandamizu-v1.0-rc1-linux-x86_64` | `fd03402d339b0cbd1fd736812f5c30d47441619093991666b3154d98a8f6d1da` |

## Rebuild from frozen source

Start from the release repository with the `v1.0` tag. Use a new
source and build directory on each reproduction. The native release
used AppleClang 21.0.0 (`clang-2100.3.34.2`), macOS SDK 27.0,
CMake 3.30.2, baseline ARM64, C++20, `-O3 -DNDEBUG`,
`-Wall -Wextra -Wpedantic` and the CMake-generated link options.

```sh
mkdir release-source
git archive v1.0 src tests CMakeLists.txt LICENSE | tar -xf - -C release-source
cmake -S release-source -B build-release-arm64 -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET=26.6
cmake --build build-release-arm64 --parallel 2
ctest --test-dir build-release-arm64 --output-on-failure
shasum -a 256 build-release-arm64/pandamizu
```

The Linux builds used the macOS ARM64 Zig 0.15.2 distribution, archive
SHA-256 `3cc2bab367e185cdfb27501c4b30b1b0653c28d9f73df8dc91488e66ece5fa6b`.
Set `zig_0152` to the absolute path of that distribution's executable.
Use fresh `ZIG_GLOBAL_CACHE_DIR` and `ZIG_LOCAL_CACHE_DIR` paths for a
cold reproduction. [Zig 0.15.2 toolchain](https://ziglang.org/download/#release-0.15.2)

```sh
cd release-source
for pandamizu_arch in aarch64 x86_64; do
  "$zig_0152" c++ -target "$pandamizu_arch-linux-musl" -mcpu=baseline \
    -std=c++20 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -pthread -static -s \
    '-DPANDAMIZU_VERSION="1.0"' src/position.cpp src/search.cpp src/uci.cpp \
    -o "../pandamizu-v1.0-linux-$pandamizu_arch"
done
```

## Licensing and provenance

The archives contain the MIT project license and platform instructions.
The Linux archives also include the pinned toolchain notices for musl,
libc++, libc++abi, libunwind and Zig, including the LLVM runtime
exceptions. The macOS executable uses the system-provided libraries.
[Project license](../LICENSE) · [Zig license](https://github.com/ziglang/zig/blob/0.15.2/LICENSE) ·
[musl copyright](https://git.musl-libc.org/cgit/musl/tree/COPYRIGHT) ·
[LLVM runtime licensing](https://llvm.org/LICENSE.txt)

fastchess (MIT), python-chess (GPLv3) and lichess-bot (AGPLv3) are
separate benchmark and integration tools. The release packages contain
only the engine, instructions, license and applicable runtime notices.
The opponent binaries, networks and opening archive remain local
qualification inputs. [Research source matrix](RESEARCH.md#source-matrix) ·
[Opening provenance](BENCHMARKING.md#session-6--v10-release-qualification)
