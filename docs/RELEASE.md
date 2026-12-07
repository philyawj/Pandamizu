# Pandamizu v1.0-rc1 release notes and artifacts

Pandamizu v1.0-rc1 brings the qualified Session 4C Neutral engine to a
small, original C++20 UCI executable for standard chess and Chess960.
It provides handcrafted evaluation, fixed clock management, one- or
two-thread search, configurable hash, MultiPV and genuine UCI pondering.
The default is one thread, 32 MiB, one PV, 75 ms overhead and pondering
off. Zen and Adaptive research retain their original source pins and
evidence. [Architecture](ARCHITECTURE.md#v10-release-candidate)

The candidate reports `Pandamizu v1.0-rc1`. The owner controls approval
and publication. A final identity of `Pandamizu v1.0` would require a
version-only rebuild, new checksums and a signature and protocol recheck.
The frozen RC artifact and its tournament evidence remain identifiable.

## Artifact manifest

Source `49546cfe8dd2a27d693b3b059c94afd940f39202`. The project’s
AppleClang native build and each Linux cross-build reproduced from two
separate archives. Additional Linux rebuilds used fresh Zig caches and
matched the frozen artifacts. The four position/search source files match the
Session 4C commit byte for byte. The RC's new UCI identification yields
a different macOS binary with the same 32-position fixed-work signature.
[Full build and reference identities](../benchmarks/session-6/freeze.json)

| File | SHA-256 |
| --- | --- |
| `pandamizu-v1.0-rc1-macos-arm64` | `523b82a07a3028ca4d356e2f0e7d140223cf2c391cfc37e0a098c3b9732ae070` |
| `pandamizu-v1.0-rc1-linux-aarch64` | `67f13d9a321284823ae647bb49ba500c8bf79a72da1f7d6cd9dbb2e9af43a04b` |
| `pandamizu-v1.0-rc1-linux-x86_64` | `fd03402d339b0cbd1fd736812f5c30d47441619093991666b3154d98a8f6d1da` |

The local release envelope is `.local/session6/artifacts`. It contains
the executable files, `SHA256SUMS`, the project license and the notices
for the statically linked Linux runtimes.

## Platform compatibility

| Platform | Instruction set and runtime | Evidence |
| --- | --- | --- |
| Apple Silicon Mac | ARM64, macOS deployment target 26.6. System `libc++.1.dylib` and `libSystem.B.dylib`. | Native build and execution on Apple M2, macOS 26.6.2. See [qualification](HANDOFF.md). |
| Raspberry Pi 4 and Pi 5 | Baseline ARMv8-A AArch64, 64-bit Linux, static musl and C++ runtime. | Cross-build and ELF inspection. Native execution, timing, thermal, clock and soak qualification are outstanding. |
| Linux x86-64 | Baseline x86-64, static musl and C++ runtime. No BMI2 or AVX requirement. | Cross-build and ELF inspection. The separate native CMake build passed the hosted Ubuntu x86-64 checks. |

The Linux artifacts require a compatible 64-bit Linux kernel. They have
no dynamic loader, glibc or external runtime data dependency. An exact
minimum Linux kernel and an OS compatibility list require native testing.
The source uses C++20 standard bit operations and a shift-and-mask
fallback for byte reversal on compilers without the corresponding builtin.
See the [native deployment checklist](DEPLOYMENT.md#verify-the-candidate-on-the-target-host) and the
[hosted x86-64 source-build result](https://github.com/philyawj/Pandamizu/actions/runs/47873019777/job/146817285143).

## Rebuild from frozen source

Run these commands from the repository root. Use a fresh archive and
fresh build directory on each reproduction. The general source build in
the README can use a locally supported Clang or GCC toolchain.

```sh
rc_source=49546cfe8dd2a27d693b3b059c94afd940f39202
mkdir -p rc-source
git archive "$rc_source" src tests CMakeLists.txt LICENSE | tar -xf - -C rc-source
cmake -S rc-source -B build-rc-arm64 -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET=26.6
cmake --build build-rc-arm64 --parallel 2
ctest --test-dir build-rc-arm64 --output-on-failure
shasum -a 256 build-rc-arm64/pandamizu
```

The historical and RC native builds used AppleClang 21.0.0
(`clang-2100.3.34.2`), macOS SDK 27.0 and CMake 3.30.2 with `-O3`,
`-DNDEBUG`, C++20, baseline arm64, `-Wall -Wextra -Wpedantic` and
the CMake-generated native link flags. Check compiler and SDK with
`xcrun clang++ --version` and `xcrun --show-sdk-version`.

The Linux builds used Zig 0.15.2 on the M2. Verify the public macOS
ARM64 toolchain SHA-256 `3cc2bab367e185cdfb27501c4b30b1b0653c28d9f73df8dc91488e66ece5fa6b`,
then point `zig_0152` to that executable. The direct compiler command
uses the same three implementation files as the CMake executable.
[Zig 0.15.2 toolchain checksums](https://ziglang.org/download/#release-0.15.2)

```sh
cd rc-source
for pandamizu_arch in aarch64 x86_64; do
  "$zig_0152" c++ -target "$pandamizu_arch-linux-musl" -mcpu=baseline \
    -std=c++20 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -pthread -static -s \
    '-DPANDAMIZU_VERSION="1.0-rc1"' src/position.cpp src/search.cpp src/uci.cpp \
    -o "../pandamizu-v1.0-rc1-linux-$pandamizu_arch"
done
```

## Licensing and provenance

Original Pandamizu source is MIT-licensed. The Linux binaries statically
link the runtimes in the pinned Zig distribution. Include musl's
`COPYRIGHT`, the LLVM runtime license and exceptions for libc++, libc++abi
and libunwind, and the Zig contributor MIT notice. The envelope includes
the upstream license texts supplied by the toolchain for these components.
[Project license](../LICENSE) · [Zig license](https://github.com/ziglang/zig/blob/0.15.2/LICENSE) ·
[musl copyright](https://git.musl-libc.org/cgit/musl/tree/COPYRIGHT) ·
[LLVM runtime licensing](https://llvm.org/LICENSE.txt)

Benchmark and integration dependencies remain separate. fastchess (MIT)
runs matches, python-chess (GPLv3) independently checks board rules and
protocol, and lichess-bot (AGPLv3) provides the pinned external client.
The predecessor binaries, Stockfish and Arasan, their networks, and the
pinned opening archive are local comparison inputs. Their licenses and
source pins are in the research and benchmark records. None ships in the
release envelope. [Source matrix](RESEARCH.md#source-matrix) ·
[Opening provenance](BENCHMARKING.md#session-6--v10-release-qualification)
