# Experiment register

Session 1 has zero Pandamizu engine trials. The historical panda measurements and upstream test results are recorded in [Research](RESEARCH.md). The approved ceilings and provisional promotion criteria live in [Benchmarking](BENCHMARKING.md).

## Record one entry before each trial

| Field | Required record |
| --- | --- |
| Identity | ID/date/session, parent commit and binary SHA-256, candidate commit/diff and binary SHA-256, owner of decision |
| Mechanism | Specific observed failure/hotspot, hypothesis, intended population, activation counter, expected tradeoff, alternative explanation |
| Predeclared design | Primary endpoint, direction, minimum worthwhile effect, test type/model, error rates, fixed N or sequential bounds, caps, exclusions, slower/independent checks |
| Inputs | Opponent pins, toolchain/flags, host/CPU/thermals, options/hash/threads, exact clocks, seed, split/family and suite digest, runner argv and build/replay commands |
| Preflight | Legality, make/undo, sanitizer, protocol and tactical results, fixed-node signatures; expected invariants and observed deviations |
| Results | W/D/L, five pair bins, uncertainty or LLR, adverse rows, forfeits/illegal/crashes, fixed-node/time differences, RSS, CPU-hours, wall-hours, games, unused budget |
| Artifacts | PGNs, runner state, stderr/transcripts and manifest paths/hashes; record interruptions, invalid runs, replacements and reasons |
| Disposition | Accepted / rejected / inconclusive / invalid infrastructure / deferred. Justification, retained baseline ID and revert or disable action. Update consecutive unsuccessful trials and spend. |
| Next decision | What evidence would change the outcome, estimated remaining cost and status at next approval gate |

Keep failed entries when revising an experiment. Use a new ID for a changed threshold, reused candidate on fresh starts or a new primary endpoint. Stop for the recorded plateau or resource limit.
