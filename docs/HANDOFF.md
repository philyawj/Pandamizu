# Session 1 handoff • 2 December 2026

**Session 1 research is complete. The owner approved the initial development direction and will review and merge the research PR before starting Session 2 in a fresh Codex session.** Actual session model `gpt-6.2-astra`, effort `high`, confirmed in this thread's turn metadata. Matches the charter schedule. Work began on main at d4e981557252cacebe54361e3a5456569abe543f, already one local commit ahead of origin/main. Deliverable is eight new documents. The research branch includes that existing charter commit and the eight Session 1 documents. Engine implementation begins in the owner’s next session.

## Approved decisions

| Owner decision | Approved direction and remaining decisions |
| --- | --- |
| Architecture and roadmap | C++20/CMake, original 1T bitboards/PVS, neutral HCE, staged tactical generation and asynchronous UCI. Build Chess960, history and ponder ownership into the foundation. Defer NNUE until a budgeted compatibility or training proposal earns review. |
| Project license | MIT covers original Pandamizu code. Keep external engines as study material/test processes. Any third-party code, training data or weight redistribution gets an independent provenance and obligations review. |
| Resource limits | The ceilings are 200 total CPU-hours, 148 active host wall-hours and 10,656 games across S2–6, at most two games concurrently on M2. S2 ceiling alone is 12 CPU-hours, 10 host-hours, 256 games. No Pi tournament capacity is assumed. Leave unused budget unspent. Stop as soon as the preregistered decision or plateau rule is reached, or at the first applicable cap. |
| Provisional evidence thresholds | The minimum worthwhile late gain is +10 Elo. Stop after three unsuccessful high-priority strength trials. Require ≥55% plus adjusted lower bound above even against each panda. Zen requires an independent −20 Elo noninferiority margin and a measurable risk-aware style shift. Report inconclusive results with their uncertainty and retain the last validated baseline. |
| Default mode and deployment | Develop Neutral first, qualify Zen separately. Decide playing default after the matched style/strength comparison. Initial 1T, Hash 32 MiB and ponder off. Confirm eventual Pi model/RAM, access, cooling and shared vs dedicated use before native qualification; these need not delay the M2 foundation. |

Principal risks are history-dependent draws leaking through TT scores, Chess960 castling ambiguities, stale output or incorrect clocks on ponderhit, an underpowered style test, and a cache/thermal profile on Pi that differs from M2. Top-engine strength, a numerical absolute rating and both panda leads are unestablished. A default-size Arasan network plus the default TT already stresses a small process budget. The project can reach a credible finite-budget plateau with HCE and still have significant unexplored neural upside.

## Evidence and reproducibility

Read [research and pinned sources](RESEARCH.md), [architecture](ARCHITECTURE.md), [staged roadmap](ROADMAP.md), [match design and allocations](BENCHMARKING.md), [Zen criteria](PERSONALITY.md), [protocol/fixture matrix](UCI.md) and [experiment register](EXPERIMENTS.md). Source inspection included all fourteen engines, fastchess, fishtest, python-chess, lichess-bot and the Bot API schema. Only small public source/metadata files were fetched for inspection. No network binaries were fetched. The local wrapper checkout and its installed python-chess sources were inspected without reading a private client configuration.

Read-only inventory and source identity commands (run from repository root):

```sh
cat AGENTS.md
git status --short --branch
git log -3 --oneline
git -C ../Pandafish rev-parse 'v1.0^{}'
git -C ../Pandatran rev-parse 'v1.0^{}'
git -C ../Pandatran log --oneline --first-parent -17
git -C ../Pandafish log --oneline --first-parent -15
git -C ../Pandatran diff --stat be79ccd44fe89756647182ce1f85f72c1d5f5420 v1.0 -- src app fpm.toml
git -C ../Pandatran diff --stat v1.0 HEAD -- src app fpm.toml
shasum -a 256 ../Pandatran/.local/checkpoint-10/{engine/*,primary.pgn,longer.pgn}
```

Pandafish v1.0 resolves to 27a34937c2aaee23d6e22bf60cee9b0075c16ad6. Pandatran v1.0 resolves to 54c1551b95ebe9780078a90d17fbc896c64731f9. Checkpoint 10's measured engine is the step 9 staged build; the diff through v1.0 on src/app/fpm.toml is empty. The later tree changed src/uci_input.F90 for Windows. Mac opponent digests are in [Benchmarking](BENCHMARKING.md). PGN SHA-256 values are a0575d5f60569d4550dd23edddb543f87f58402799630d9396796a77be962919 (primary) and d1b6cff757a6e1f3cc487e033d1f01574310814ec98a4aefcfdc5c2c57be3eae (longer). All four hashes matched the historical report.

Remote inspection used `gh api repos/OWNER/REPO/commits/HEAD --jq .sha`, `gh api 'repos/OWNER/REPO/git/trees/SHA?recursive=1' --jq '.tree[].path'`, repository metadata/license files, tag lists and the latest five commit messages at each pin. Selected files were retrieved with `curl -fsSL https://raw.githubusercontent.com/OWNER/REPO/SHA/PATH`. Substitute the exact owner, SHA and file from the linked matrix to reproduce. For external performance claims, read the referenced commit message/test record. We did not build or run the reference engines. Arasan network size/blob identity was checked via the GitHub contents API without downloading weights.

**Independent PGN replay.** A first pairing check assumed adjacent PGNs and failed on the concurrent output order. Grouping by starting EPD and color reproduces both archived distributions. This is also the proposed runner audit. Exact successful command:

```sh
../lichess-bot/venv/bin/python - <<'PY'
from pathlib import Path
from collections import Counter, defaultdict
import chess, chess.pgn
root = Path('../Pandatran/.local/checkpoint-10')
for lane in ('primary', 'longer'):
    pairs, wdl, bins = defaultdict(dict), Counter(), Counter()
    plies = 0
    with (root / (lane+'.pgn')).open() as f:
        while (g := chess.pgn.read_game(f)):
            assert not g.errors
            b = g.board()
            opening = b.epd()
            color = g.headers['White'] == 'Pandatran'
            for move in g.mainline_moves():
                assert move in b.legal_moves
                b.push(move)
                plies += 1
            result = g.headers['Result']
            assert b.result(claim_draw=True) == result
            points = {'1-0':2, '0-1':0, '1/2-1/2':1}[result]
            points = points if color else 2-points
            assert color not in pairs[opening]
            pairs[opening][color] = points
            wdl[points] += 1
    assert set(pairs) == set((root/(lane+'.epd')).read_text().splitlines())
    for game_pair in pairs.values():
        assert len(game_pair) == 2
        bins[sum(game_pair.values())] += 1
    print(lane, len(pairs), plies, [wdl[i] for i in (2,1,0)], [bins[i] for i in range(5)])
PY
```

| Lane | Opening pairs | Legal plies | W/D/L from Pandatran | Pair bins (0 to 2 points) |
| --- | ---: | ---: | --- | --- |
| Primary | 64 | 14,683 | 89/19/20 | 0, 5, 16, 12, 31 |
| Longer | 40 | 10,950 | 61/14/5 | 0, 0, 6, 12, 22 |

All final game results agreed with the local chess 1.11.2 oracle with claims enabled. Intervals in the research report are from the original opening-pair analysis. Session 1 used zero match games, zero training or tournament CPU-hours and no Pi time. Small source inspections, hashing and replay are research overhead; aggregate CPU/wall time for those commands was not metered. Accepted/rejected/inconclusive **Pandamizu** experiments: none. No known implementation defects can yet be assessed.

## Next checkpoint

Documentation QA checked the eight required filenames, every relative document link, code-fence balance, trailing whitespace and the pinned source-matrix paths against the Git trees. Final worktree inspection used `git status --short -uall` and showed only the eight new Markdown files in docs/.

The owner will review and merge the Session 1 PR, then initiate Session 2 in a fresh Sol High context. Re-read the charter, roadmap and handoff. First pin test tools and opponents, set aside held-out families, and freeze the correctness protocol before writing board/search code. Report changes and stop after the S2 gate. Hardware availability, production wrapper pin, NNUE rights/compute and the eventual Zen default are deferred decisions.

## PR-ready summary

**Suggested title:** Document Pandamizu’s architecture and bounded strength-testing plan

* Establishes a source-pinned comparison of both predecessor engines, nine charter references and three additional C++ engines; independently replays the two archived panda confirmation matches.
* Specifies a portable HCE-first engine, a separate measurable Zen policy, real ponder transitions, complete UCI/Chess960 qualification and a token-free bot configuration.
* Defines five implementation stages, statistical promotion criteria, independent opponents, approved compute ceilings, provisional strength and personality criteria, and plateau rules. Records the owner’s MIT license choice for original code.
* Validation scope is documentation, source, artifact identity and historical game replay. Engine builds, new strength runs, Pi qualification and live deployment belong to subsequent approved work.
