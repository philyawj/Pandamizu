# Pandamizu Development Prompts

A historical record of the prompts used to develop Pandamizu through AI-assisted engineering. `AGENTS.md` remains the authoritative project charter. Append the exact prompts used in subsequent sessions, preserving their original wording and recording the actual model and reasoning effort.

## Session 1: Research and Architecture

- Model: GPT-6.2-Astra
- Reasoning effort: High
- Prepared: 2026-12-02

### Initial Prompt

```text
Read AGENTS.md in its entirety. Treat it as the authoritative project charter and development instructions for Pandamizu.

Execute Session 1 only: comprehensive research, architectural planning and development strategy.

Be exceptionally thorough. Study my previous engines, Pandafish and Pandatran, all specified reference engines, and the required additional research sources. Inspect actual implementations, development histories, benchmarks and relevant technical documentation wherever available.

My objective is to build the strongest practical original C++ chess engine while establishing a genuinely distinctive conservative, patient, adaptable and risk-aware playing personality.

Pandamizu is named after the Japanese word for water. Its guiding philosophy is:

Chop wood. Carry water. Play chess.

It should embody quiet strength, positional stability, patience, adaptability and persistent pressure without sacrificing tactical capability or becoming passive.

Prioritize evidence-based decisions, playing strength, efficient ARM64 performance, complete UCI and lichess-bot compatibility, and efficient use of development and computational resources.

Development and initial testing will take place on my Mac M2. Production deployment will eventually be on a Raspberry Pi 4 or Pi 5, potentially on a dedicated Raspberry Pi 4 running my OneZenPanda Lichess bot.

Pay particular attention to:

- Lessons from Pandafish and Pandatran.
- High-value techniques from established C++ chess engines.
- Modern search and evaluation architecture.
- The feasibility and tradeoffs of NNUE.
- Genuine UCI pondering and complete engine compatibility.
- Conservative playing personality without unnecessarily sacrificing strength.
- Productive, patient time management.
- Automated strength testing and statistically meaningful improvements.
- Recognizing diminishing returns during autonomous optimization.

Challenge assumptions in AGENTS.md where research warrants it. Do not blindly adopt techniques simply because stronger engines use them. Verify your findings against actual source code and available evidence.

Produce all Session 1 documentation specified in AGENTS.md, including the complete staged implementation roadmap, measurable acceptance criteria, benchmarking methodology, proposed computational budgets and optimization stopping conditions.

Work autonomously throughout the research phase. Do not interrupt me for routine decisions. Record significant unresolved questions for the final checkpoint.

Do not begin implementing or scaffolding the engine.

When Session 1 is complete, present your findings, recommended architecture, anticipated challenges, proposed development roadmap, expected practical limitations and any decisions requiring my approval.

Provide a PR-ready summary of the research and documentation.

Stop and wait for my explicit approval before proceeding to Session 2.
```

## Session 2: Foundation and Core Search

- Model: GPT-6.2-Sol
- Reasoning effort: High
- Prepared: 2026-12-02

### Initial Prompt

```text
Read AGENTS.md and all Session 1 research, architecture, roadmap, benchmarking, experiment, and handoff documentation in their entirety.

This is a fresh Codex context for Pandamizu Session 2, using GPT-6.2-Sol at High reasoning effort.

Session 1 was completed with GPT-6.2-Astra at High. Its research and architectural recommendations were approved and merged into main.

Execute Session 2 of the approved roadmap: establish and freeze a correct, high-performance neutral C++ chess engine foundation.

Follow the approved architecture, implementation milestones, acceptance criteria, testing methodology, computational ceilings, and development rules documented in the repository.

Work autonomously throughout Session 2. Prioritize correctness, clean architecture, efficient tactical move generation, reproducible testing, and the strongest practical foundation for subsequent development.

Use the approved Session 2 limits of 12 CPU-hours, 10 active host-hours, and 256 games as ceilings, not targets.

Do not implement features reserved for later sessions unless necessary for the correct foundation.

Record implementation decisions, benchmark results, unsuccessful experiments, unresolved issues, and the actual model and reasoning effort in the appropriate project documents.

Append this exact starting prompt to PROMPTS.md as the Session 2 historical record.

Create a dedicated Session 2 development branch and make logical commits as appropriate.

When all Session 2 acceptance criteria are satisfied, finalize the documentation and handoff, open a PR against main, and provide a concise summary of the implementation, tests, benchmarks, limitations, and readiness for Session 3.

Stop at the Session 2 boundary. Do not begin Session 3 without my explicit approval.
```

## Session 3 — Advanced Search, Evaluation and Protocol Qualification

- Model: GPT-6.2-Astra
- Reasoning effort: High
- Started: 2026-12-02

### Initial Prompt

```text
Read AGENTS.md and all project documentation in its entirety, particularly docs/RESEARCH.md, docs/ARCHITECTURE.md, docs/ROADMAP.md, docs/BENCHMARKING.md, docs/EXPERIMENTS.md, docs/UCI.md and docs/HANDOFF.md.

This is a fresh Codex context for Pandamizu Session 3, using GPT-6.2-Astra at High reasoning effort.

Sessions 1 and 2 have been reviewed, approved and merged into main. Session 2 established and froze Neutral v0 at commit 60db7c7.

Execute Session 3 of the approved roadmap: advanced search, evaluation and protocol qualification.

Begin by verifying the frozen Neutral v0 baseline, its artifacts, deterministic search signature and benchmark infrastructure.

Prioritize the highest-value improvements identified during Session 1 research, including static exchange evaluation, advanced move ordering, history heuristics, aspiration windows, guarded late move reductions, null-move pruning and improved positional evaluation.

Use the actual research findings from Stockfish, Arasan, Patricia and the other reference engines where relevant. Develop original implementations consistent with the project's licensing requirements.

Prioritize measurable playing-strength improvements over feature count. Preserve correctness, efficient ARM64 performance, Chess960 support and genuine pondering.

Complete the Session 3 protocol and integration requirements, including genuine MultiPV, optional multithreaded search and offline qualification against the pinned lichess-bot wrapper.

Investigate NNUE only within the approved research and authorization boundaries. Do not undertake separately budgeted neural network implementation or training without approval.

Address clock safety and any relevant limitations identified during Session 2 without prematurely implementing Session 5's personality and adaptive time-management experiments.

Follow the documented experimental methodology. Test changes against frozen baselines, record unsuccessful and inconclusive experiments, and preserve independent and held-out opening sets.

Use the approved Session 3 ceilings of 2,400 games, 36 CPU-hours and 26 active host-hours as maximums, not targets to exhaust.

Work autonomously throughout Session 3. Do not interrupt me for routine implementation decisions. Stop and report significant blockers, exhausted budgets or unmet acceptance criteria rather than claiming unsupported success.

Append this exact starting prompt to PROMPTS.md as the Session 3 historical record.

Create a dedicated Session 3 development branch from the merged main and make logical commits as appropriate.

Update all relevant project documentation, benchmark results, experiment records and handoff instructions.

At the Session 3 checkpoint, open a PR against main and provide a concise summary of implementation changes, correctness and protocol tests, measured playing-strength improvements against Neutral v0, comparisons against Pandafish and Pandatran, rejected experiments, resource consumption, remaining limitations and readiness for Session 4.

Stop at the Session 3 boundary. Do not begin Session 4 without my explicit approval.
```
