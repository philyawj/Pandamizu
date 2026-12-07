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
with the pinned client's defaults. It selects one concurrent game,
one search thread, 32 MiB hash, 75 ms engine move overhead, standard
and Chess960, and disabled pondering and fake think time. The engine
uses MultiPV=1 by default and has built-in Fixed time management. The wrapper's top-level
`move_overhead: 2000` is its separate transport allowance. Choose incoming
challenge policy privately. Keep correspondence and ultrabullet outside
this profile. Leave wrapper book, tablebase and online move sources off
to reproduce local engine decisions. Set `engine.ponder: true` to use genuine pondering on a
qualified dedicated host. Threads=2 is also available on a dedicated
host. Measure clocks, memory and throughput with these options enabled
before relying on them. The wrapper manages `Ponder`, `MultiPV` and
`UCI_Chess960` through python-chess. [Exact UCI options](UCI.md#v10-interface)

## Verify v1.0 on the target host

<a id="verify-the-candidate-on-the-target-host"></a>

Download the archive for the host and `SHA256SUMS` from GitHub. On a
64-bit Pi, `uname -m` should report `aarch64`. Verify the archive before
extracting it, then compare the executable digest with the payload
digest in the release manifest.
[GitHub release](https://github.com/philyawj/Pandamizu/releases/tag/v1.0) ·
[Artifact manifest](RELEASE.md#artifact-manifest)

```sh
uname -m
grep '  pandamizu-v1.0-linux-aarch64.tar.gz$' SHA256SUMS | sha256sum -c -
tar -xzf pandamizu-v1.0-linux-aarch64.tar.gz
cd pandamizu-v1.0-linux-aarch64
sha256sum pandamizu-v1.0-linux-aarch64
file pandamizu-v1.0-linux-aarch64
printf 'uci\nisready\nquit\n' | ./pandamizu-v1.0-linux-aarch64
```

Check for `id name Pandamizu v1.0`, `uciok` and `readyok`. If startup
fails, check the architecture, OS and executable permissions. If a
reply is delayed under load, inspect process state, clock overhead and
the wrapper transcript.

### Future native Raspberry Pi qualification

- Record the target Pi model, 64-bit OS, cooling, governor and normal
  service load. Run the exact release executable and retain its digest.
- Run standard and Chess960 perft, the 32-position fixed-work signature,
  raw UCI and the pinned offline wrapper fixture. Build the core tests
  natively as a complementary source check.
- Check low clocks, cancellation, latency and contention. Run the
  reversed real-clock pairs and two-hour soak on the intended host.
- Record time margins, peak RSS, CPU duty, temperature, frequency and
  throttling. Check the shared profile's 64 MiB RSS envelope before
  measuring optional dedicated profiles. Use capacity reserved for
  qualification and record initial and final throttling state.

```sh
ps -C pandamizu -o pid,%cpu,rss,etime,stat
vcgencmd measure_temp
vcgencmd measure_clock arm
vcgencmd get_throttled
```

[Raspberry Pi monitoring commands](https://www.raspberrypi.com/documentation/computers/os.html#vcgencmd)

### Reproduce the offline client check

From the Pandamizu repository root, use a separate checkout and Python
environment with the pinned test dependencies. Substitute the path to
the verified native executable.

```sh
git clone https://github.com/lichess-bot-devs/lichess-bot.git lichess-bot-fixture
git -C lichess-bot-fixture switch --detach a31b965a8eda79f3a8ec76b49ef9349fbf6c63bd
python3 -m venv .local/wrapper-venv
.local/wrapper-venv/bin/python -m pip install -r tests/wrapper-requirements.txt
.local/wrapper-venv/bin/python tests/wrapper.py /path/to/pandamizu \
  lichess-bot-fixture .local/v1.0-wrapper.log
```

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
