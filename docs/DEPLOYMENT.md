# Lichess-bot deployment and rollback

Pandamizu communicates over local UCI pipes. The pinned lichess-bot
client handles the Lichess BOT account, game and event streams, move
submission, draw offers, resignation, challenge policy, matchmaking,
arenas, reconnects and rate limits. Follow the Lichess API guidance for
serial requests and the full-minute backoff after HTTP 429. Configure
credentials in the private wrapper environment using its established
mechanism. [Lichess API tips](https://lichess.org/page/api-tips) ·
[Pinned lichess-bot 2026.11.22.1](https://github.com/lichess-bot-devs/lichess-bot/tree/a31b965a8eda79f3a8ec76b49ef9349fbf6c63bd)

## Shared and dedicated hosts

Use the token-free [configuration fragment](../examples/lichess-bot.yml)
with the pinned client's defaults. It selects one game, one search
thread, 32 MiB hash, 75 ms engine move overhead, standard and Chess960,
and disabled pondering and fake think time. The wrapper's top-level
`move_overhead: 2000` is its separate transport allowance. Choose incoming
challenge policy privately. Keep correspondence and ultrabullet outside
this profile. Leave wrapper book, tablebase and online move sources off
to reproduce local engine decisions. Set `engine.ponder: true` to use genuine pondering on a
qualified dedicated host. Threads=2 is also available on a dedicated
host. Measure clocks, memory and throughput with these options enabled
before relying on them. The wrapper manages `Ponder`, `MultiPV` and
`UCI_Chess960` through python-chess. [Exact UCI options](UCI.md#v10-rc1-interface)

## Verify the candidate on the target host

Use a 64-bit userspace and an artifact for that architecture. On a Pi,
`uname -m` should print `aarch64`. Compare the binary to the SHA-256
in the release envelope and run the handshake locally.

```sh
uname -m
sha256sum pandamizu-v1.0-rc1-linux-aarch64
file pandamizu-v1.0-rc1-linux-aarch64
printf 'uci\nisready\nquit\n' | ./pandamizu-v1.0-rc1-linux-aarch64
```

Check `id name Pandamizu v1.0-rc1`, `uciok` and `readyok`. If startup
fails, compare architecture, OS and permissions and use the exact UCI
options for this build. A blank or delayed reply under load calls for
checking process state, clock overhead and the wrapper transcript. Reuse
the bundled Python oracle, core tests and offline wrapper fixture for
native qualification. An independently compiled native executable has
its own digest and qualification record. [Build and artifact details](RELEASE.md)

Before approving a Pi deployment, run local perft, the 32-position
signature, raw protocol, pinned wrapper and stop/low-clock suites on
the exact artifact. Complete reversed real-clock pairs and a two-hour
soak on the intended host. Record model, OS, cooling, governor, service
load, time margins, RSS, CPU duty, temperature, frequency and throttling.
Use only resource capacity reserved for the test. Check the shared
profile's 64 MiB RSS envelope before measuring the optional dedicated
profiles. On Raspberry Pi OS, capture the initial and final throttling
state and sample process RSS and thermals while testing.

```sh
ps -C pandamizu -o pid,%cpu,rss,etime,stat
vcgencmd measure_temp
vcgencmd measure_clock arm
vcgencmd get_throttled
```

[Raspberry Pi monitoring commands](https://www.raspberrypi.com/documentation/computers/os.html#vcgencmd)

## Install after owner approval

In the wrapper working directory, finish the active game and stop the
existing wrapper through its normal terminal or service manager. Keep the
previous executable and configuration together as a known-good pair in
private storage. The commands below use example paths. Preserve the owner’s
existing service user, working directory and supervision mode.

```sh
mkdir -p engines
install -m 0755 /path/to/verified-binary engines/pandamizu.next
printf 'uci\nisready\nquit\n' | engines/pandamizu.next
mv -f engines/pandamizu.next engines/pandamizu
```

Apply the fragment to a private candidate config, validate the engine
offline, then start the owner-approved wrapper configuration. For a
foreground wrapper, `Ctrl-C` initiates shutdown. With a supervisor use
the service's ordinary stop and start operations. Check for process exit
and allow the wrapper to finish active games before replacing files.

```sh
python lichess-bot.py --config /path/to/private-config.yml
```

## Roll back

Finish play and stop the wrapper. Restore the previously saved settings
and binary as a pair. The previous binary may be a different engine
with different options. Run the local handshake and verify the restored
identity, then start the wrapper with the prior private configuration.
Preserve the candidate logs and clocks for diagnosis. Keep any changes
to live bot services and credentials in the owner-controlled deployment
procedure.

```sh
install -m 0755 /path/to/previous-binary engines/pandamizu.rollback
printf 'uci\nisready\nquit\n' | engines/pandamizu.rollback
mv -f engines/pandamizu.rollback engines/pandamizu
python lichess-bot.py --config /path/to/previous-private-config.yml
```

Rehearse this with a scratch engine directory and the credential-free
[`wrapper_games.py`](../benchmarks/session-6/wrapper_games.py) driver.
Pass the token-free fragment and the restored binary to test full games
through the pinned client at the local transport boundary. Use the
same checksum, restored options and UCI handshake assertions as the
actual rollback.
