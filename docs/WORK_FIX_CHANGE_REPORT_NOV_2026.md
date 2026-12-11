# ClaimSense Work, Fix and Change Report

## What we did, what we fixed and what we changed, 23 to 30 November 2026

| Item | Detail |
|---|---|
| Document | CS-WORK-RPT-002, Issue 1 |
| Date | 1 December 2026 |
| Author | Sanjay Singh (owner, all roles), with Claude Code |
| Status | For review |
| Period | 23 to 30 November 2026 |
| Repository | `https://github.com/Sanjaymartolia/Claim.ai-Health-Insurance` |
| Writing standard | ASD-STE100 Simplified Technical English, adapted. Strict: sentence length (25 words; steps 20), one idea per sentence, active voice, simple tenses, short paragraphs, numbered steps, one term per thing, cautions before steps. Relaxed: technical names, paths and project terms. |
| Related | CS-WORK-RPT-001, CS-OPS-FR-001, CI Trust Audit, CS-ARCH-RPT-001 (files in section 11) |

## 1. Summary

In this period we made the full stack run in Docker with real agents and real tools. We fixed 15 defects in the agents, tools and guardrails, and 10 of the 11 failures of the Docker work. We moved the project to a new repository, audited its CI/CD pipeline and made CI block merges to `main`. The governance work (PR #10) gave each rule one source, made the package layers a test and added 14 guard tests. The owner then decided the eight pending items P-01 to P-08 (PR #11): five are done, and three are kept.

The owner worked out seven rounding cases by hand, so a change to banker's rounding now fails CI. On 30 November the owner decided that the policy wording, not the prospectus, governs the proportional cut (PR #12). An independent review of the P-01 to P-08 work found one blocker: P-03 broke the dev-policy seeder, and the real stack never started its API. CI did not catch the blocker, and PR #13 now fixes it with two tests that we wrote first. On 1 December PR #12 and PR #13 are open with green CI, and `main` keeps the regression until PR #13 merges.

| Item | Number | Evidence |
|---|---|---|
| PRs in the new repository | 13: 3 merged (#9 to #11), 2 open (#12, #13), 8 closed without merge (#1 to #8) | `gh pr list --state all` |
| Commits on `main` | 33, of which 2 are merge commits | `git rev-list --count origin/main` |
| Commits on the open branches | 5: 3 on PR #12, 2 on PR #13 | `git log origin/main..<branch>` |
| Change on `main` since the snapshot | 144 files; 2,643 lines added, 997 removed | `git diff --shortstat c9b66c3 origin/main` |
| Product tests passed in CI (3 skipped each) | 499 on the snapshot, 531 on `main`, 532 on PR #13, 533 on PR #12 | CI runs #1, #24, #27, #28 |
| New ADRs; ADR addenda | 6 (ADR-0016 to ADR-0021); 6 addenda (ADR-0002, ADR-0006, ADR-0010, three for ADR-0016) | `docs/adr/` |
| Guard tests | 18: 14 from PR #10, 4 from PR #11 | `docs/architecture/PROGRESS.md` on PR #13 |
| Owner decisions P-01 to P-08 | 5 done, 3 kept | `docs/architecture/TASK_POOL.md` |
| Failures F1 to F11 | 10 fixed fully, F6 in part | CS-OPS-FR-001 |
| Open tool-use defects | 5 on 23 November, 0 since then | `eval/agentic/run.py` |
| Planted regressions | 5 of 6 caught; 2 gap controls stayed green | PRs #1 to #8 |
| Review findings | 30: 22 confirmed (17 distinct), 8 refuted; 15 fixed, 2 not changed | PR #13 |
| Known layer exceptions | 5 before PR #10, 1 after | `tests/architecture/test_layers.py` |

## 2. Scope and sources

This report covers all work from 23 to 30 November 2026. It summarises four earlier reports and adds the work of 29 and 30 November. For the detail of a fix, it names the detail report or the commit.

| Source | What it holds |
|---|---|
| CS-WORK-RPT-001 | Defect fixes, audits and housekeeping of 23 to 28 November; open items on 28 November |
| CS-OPS-FR-001 | Failures F1 to F11 of 24 to 27 November: Docker, case retry, settlement repeats |
| CI Trust Audit | Planted regressions, a rerun, workflow scans and findings (27 to 28 November) |
| CS-ARCH-RPT-001 | Governance rounds 1 to 16, two reviews and 14 guard tests (28 to 29 November) |
| `docs/architecture/` | Round log, task pool, architecture map and the P-06 cases |
| PRs #1 to #13, commits, CI logs | Change records and check results |
| `runs/` | Tool-use, ship-check and drill outputs (local, not in git) |
| Session record | Facts that no file holds: key handling, stashes, the review method, the P-06 process |

This report adds:

- The owner decisions (PR #11), the P-06 follow-up (PR #12), and the review with its fixes (PR #13).
- The key handling, the repository housekeeping and the state on 1 December.
- Two failed real-mode runs of 24 November that no earlier report records.
- The state on 1 December of each open item of CS-WORK-RPT-001 (section 10.3).
- One list of our own mistakes for the whole period (section 9).

Conventions:

- Commit times are in IST (+0530). GitHub event times are in UTC.
- "We" is the owner with Claude Code. "Claude" names work that only Claude did. "The owner" is Sanjay Singh.
- "PR" is a pull request in the new repository (remote `origin`). "The old repository" is `Sanjaymartolia/ClaimSense-Insurance` (remote `old`).
- PR #12 and PR #13 are not merged. We read their files with `git show <branch>:<path>`.
- "Session record" marks a fact from the working session that no file holds.

| Term | Meaning |
|---|---|
| the snapshot | `c9b66c3`, the first project commit of the new repository (27 November) |
| the product calculator | `calc.real_calculate` in `src/claimsense/calc/adjudication.py` |
| the reference calculator | `agents.services.reference_calculate`, the dev calculator of stub mode |
| the converter | The starter-pack mapping in `src/claimsense/reflexion/cases.py` |
| the seeder | `src/claimsense/mcp_servers/seed_dev_policies.py`, which writes the 22 dev policies into the claims database |
| the proportional cut | The room-rent proportional deduction of clause 4.1.1, Note b |
| the real overlay | `docker-compose.real.yml`: real agents and real tools in Docker |
| the real stack | The Docker stack that the real overlay starts |
| the ruleset | `main-gate`, the GitHub ruleset that protects `main` |
| guard test | A test that refuses a new copy of a problem that we fixed |
| the review | The independent read-only review of the P-01 to P-08 work (29 to 30 November) |

## 3. Timeline

| Date | Event | Reference |
|---|---|---|
| 23 Nov | Survey of open problems; CLAUDE.md now says the project is solo | CS-WORK-RPT-001 |
| 23 to 24 Nov | 15 defects fixed; open tool-use defects 5 to 0; ADR-0010 addendum | Section 4.1 |
| 23 to 24 Nov | Repository audit (14 fixes) and app audit (4 fixes) | CS-WORK-RPT-001 |
| 24 Nov | 84 tracked files deleted; real overlay added; stub ship check passed | Sections 4.1, 4.2 |
| 24 Nov | A real-mode ship check and a real-mode drill failed | Section 8.3 |
| 25 Nov | F2 to F5 and F11 fixed; MCP servers inside the API container | Sections 4.2, 4.3 |
| 26 to 27 Nov | F7 and F8: images gone; an 11.5-hour build failed; rebuilt | CS-OPS-FR-001 |
| 27 Nov | F9 and F10 fixed; the real stack answers; CS-OPS-FR-001 written | CS-OPS-FR-001 |
| 27 Nov | New repository (14:42 UTC); snapshot `c9b66c3`; CI runs #1 to #4 green | Section 4.4 |
| 27 Nov | CI trust audit: PRs #1 to #8, CI runs #5 to #12 | Section 4.5 |
| 28 Nov | Ruleset active; old repository private; run #9 log deleted; `Reference_code_files/` deleted (session record) | Sections 4.5, 4.10 |
| 28 Nov | `promtool` step and `observability.yml` (`90c0c85`); CS-WORK-RPT-001 (`025da58`) | Section 4.4 |
| 28 Nov | PR #9 merged (06:02 UTC); PR #10 opened (16:04 UTC) | Sections 4.5, 4.6 |
| 28 to 29 Nov | Governance rounds 1 to 16 and two independent reviews | Section 4.6 |
| 29 Nov | PR #10 merged (06:02 UTC, `b54f751`) | Section 4.6 |
| 29 Nov | Old local `main` stashed; working copy on `fresh-main` (11:41 to 11:42 IST) | Section 4.11 |
| 29 Nov | P-01 to P-08 done; the owner wrote the P-06 answers; the review started | Sections 4.7 to 4.9 |
| 29 Nov | PR #11 opened (18:08 UTC) and merged (18:18 UTC, `34c7378`); `fresh-main` renamed `main` | Sections 4.7, 4.11 |
| 30 Nov | Policy-wording decision; PR #12 opened (04:00 UTC) | Section 4.8 |
| 30 Nov | The review ended; seeder fix and corrections; PR #13 opened (09:52 UTC) | Section 4.9 |
| 30 Nov | The owner added new OpenRouter keys (session record) | Section 4.10 |
| 30 Nov | Case 8 in `934c4c8`; CI run #28 passed | Section 4.8 |

## 4. What we did, by area

### 4.1 Defect fixes in the agents, tools and guardrails (23 to 24 November)

**What.** A survey of open problems started the period. We fixed 15 defects one at a time and found 3 more that were already fixed. A tool-use run confirmed each AGENTIC fix. A repository audit gave 82 and then 78 candidate findings, and we fixed 14 of them. An app audit in Chrome went through 20 UI states, found 5 layout problems and fixed 4.

**Why.** The project's reports listed these defects as open. Some of them touched money or safety: the product calculator paid an out-of-period claim in full, and the history write had no audit.

**Result.**

- Six tool-use runs on 23 November took the open AGENTIC defects from 5 to 0. Each run made 260 pipeline runs with no pipeline error.
- `eval/agentic/run.py` has `DEFECTS = {}`, and `FIXED` lists AGENTIC-01 to AGENTIC-14.
- The eval now scores the product calculator by default.
- Scorecard version 2 removed the disabled metric `rationale_groundedness`. `eval.ship` gained a blocking `harness-suite` stage.
- We deleted 84 tracked files: the course kit (26 files), replaced reports, duplicate guides and stale run outputs.
- The stub ship check `ship-1124` gave REHEARSAL PASSED.
- The owner made three rulings: AGENTIC-12 (fraud screen), AGENTIC-13 (never guess the days) and AGT-06 (2,000 characters of clause text).

### 4.2 Docker and real tools (24 to 27 November)

**What.** On 24 November we added the real overlay. It always runs real agents. With the build argument `TOOLS=real`, the image also holds the search index and both search models. The overlay refuses to start without `OPENROUTER_API_KEY` or `CLAIMSENSE_APPROVAL_SECRET`. It runs the seeder and then starts `uvicorn`. With `CLAIMSENSE_DOCKER_TOOLS=mcp`, the API starts the four MCP servers in its own container.

**Why.** The plain Docker stack runs the agents in stub mode, so it cannot show real model answers or real search.

**Result.**

| Agents and tools | Claim | Result |
|---|---|---|
| Stub agents, real tools | CLM-0004 | Settled Rs 67,067.10 with signed approvals (24 Nov) |
| Stub agents, MCP tools | CLM-0019 | Settled Rs 2,01,962.52; healthy in 51 s; 4 of 4 servers passed the tool pins |
| Stub agents, real tools | CLM-0005, CLM-0009 | Settled Rs 76,886.60 and Rs 56,078.11; a second CLM-0004 case escalated |
| Stub agents, MCP tools | CLM-0010 | Settled Rs 1,07,538.62; a second CLM-0005 case escalated |
| After the rebuild | CLM-9002 | Repudiated with no stop |
| Real agents, real tools | `/health` | `llm` real and `tools` real; the UI, Grafana and Prometheus answer |

The work hit six failures: F1 and F6 to F10 (section 5). The worst was F8: a clean build ran 41,566 s (11.5 hours) and then failed a checksum. The next build took about 10 minutes. On 28 November the API image was 3.09 GB and the UI image 870 MB. Since 29 November the seeder regression stops a real stack built from `main` (section 4.9).

### 4.3 The case API: retry and settlement repeats (25 November)

**What.** In Docker MCP mode, a second case for CLM-0004 stayed "running" with no review (F2). The claims database correctly refused a second final decision, but the graph did not catch the refusal. The owner chose the full fix: a stopped status, a retry route (`POST /claims/{case_id}/retry`) and a Retry button. A refusal at settlement now escalates with a fixed reason. An adversarial review of the fix found 7 more defects (F3). Our own F3 change then caused F4, and a second adversarial review found F5.

**Why.** A case must never look "running" after it stopped. A repeat must never confirm a payment without the approval that the decision spent.

**Result.**

- A repeat gets the stored receipt only when it presents the approval that the decision spent (`approvals.spent_by`).
- An approval spends only its own signed record: the whole token must be equal.
- A stopped run counts in the new metric `claimsense_run_errors`, not as an outcome.
- On 25 November every stub-mode check passed: tool cases 64/64, hook cases 36/36, control cases 13/13 and DeepEval 74/74.
- In Docker, a second case for the same claim escalated with "settle refused: the claim already has its final decision".

### 4.4 The new repository and CI/CD (27 to 28 November)

**What.** We created the new repository on 27 November at 14:42 UTC. The snapshot `c9b66c3` holds 688 files and no held-out data, and `.gitignore` excludes both held-out folders. The old repository has no commit after `1b2c255` (14 November), so the work of 23 to 27 November is only in the snapshot. Against `1b2c255` the snapshot changes 215 files: 7 added, 86 deleted and 122 modified. On 28 November `90c0c85` added a `promtool` step to the job `compose` and the manual workflow `observability.yml`.

**Why.** The old repository was public and held the held-out set (rule 5). The owner chose a fresh start: one commit, no held-out files and no untracked run outputs.

**Result.**

- CI run #1 passed every stub job: 499 product tests passed and 3 skipped. The harness gate gave composite 0.984 (threshold 0.85).
- We added the secret `OPENROUTER_API_KEY` at 15:11 UTC. Manual run #3 then passed `eval-real` in 184 s.
- With real models, run #3 gave composite 0.984, p95 27.30 s (limit 30 s) and $0.0014 per claim.
- Run #13: both `promtool` unit tests gave SUCCESS. Locally, the rule test fails when the alert's `for:` changes from 15m to 2h.
- Observability run #1: 44 of 44 traces, 907 of 907 spans, no attribute off the redaction allowlist, 7 of 7 checks ok.
- `observability.yml` uses `permissions: contents: read`, `ubuntu-24.04`, actions pinned by commit hash and `persist-credentials: false`. zizmor gives no finding for it.

### 4.5 The CI trust audit (27 to 28 November)

**What.** We planted eight regressions, one PR each on `4294c4b`, and closed all eight PRs without a merge. We ran run #4 again, scanned the workflows with actionlint 1.7.12 and zizmor 1.33.1, and read all 48 artifacts. A second, independent reviewer checked each high or critical finding.

| PR | Planted change | CI result |
|---|---|---|
| #1 (P1) | Money rounding changed to `ROUND_HALF_EVEN` | Green: missed (CI-H1) |
| #2 (P2) | Settlement accepts a bare token | Red: 1 test failed |
| #3 (P3) | Injection threshold 0.3 changed to 0.6 | Red: 10 tests failed |
| #4 (P4) | Tariff tool docstring changed | Red: 1 failed, 4 errors |
| #5 (P5) | API summary returns the extracted claim | Red at pytest |
| #6 (P6) | Dockerfile starts a module that does not exist | Red at `compose` |
| #7 (P7) | Real overlay runs stub agents (gap control) | Green: gap confirmed |
| #8 (P8) | Coverage prompt pays "pre-approved" lines (gap control) | Green: gap confirmed |

**Why.** CI is useful only when a real regression turns it red. In the old repository, 99 of 138 runs failed, and 91 of 126 pushes to `main` were red.

**Result.**

- 5 of 6 regressions turned CI red at the expected step. The rounding change passed every job.
- A rerun of run #4 gave the same scorecard and the same packages.
- The audit recorded the held-out exposure (C1, HO-1) and the findings CI-H1 to CI-H3, CI-M1 to CI-M4, CI-L1 and CI-L2.
- On 28 November we made the old repository private and deleted the run #9 log.
- The ruleset (id 28281900) needs a PR with green `test`, `compose` and `eval-gate` checks on an up-to-date branch. It needs 0 approvals.
- A direct push to `main` was refused with GH013. The new repository is public, because a free account needs a public repository for a ruleset.
- PR #9 published the audit (`docs/CI_TRUST_AUDIT.md`). It was the first change through the ruleset.

### 4.6 Architecture governance (PR #10, 28 to 29 November)

**What.** We ran 16 refactoring rounds in a separate worktree, `ClaimSense-arch`, based on `d95216a`. Each round scanned for one kind of problem and found every use of it. It chose the option with the least total complexity. It wrote the guard test first and saw it fail, or proved the test with a planted copy. It moved every caller, deleted the old code and ran the checks. We committed each round on its own.

| Round | Commit | Change |
|---|---|---|
| 1 | `54ab2a2` | One set of model roles; an unknown role raises (fixes SEC-1) |
| 2 | `fac6e7a` | One rule for the repository root and the config file, was 7 (ADR-0016) |
| 3 | `386fd5f` | Package layers as a test; architecture records created |
| 4 | `10c001c` | Clause catalogue in `claimsense/clauses.py` (ADR-0017) |
| 5 | `837c629` | Records and the calculator entry point moved to their owners (ADR-0018) |
| 6 | `b2b51e2` | `llm` in layer 0; injection cues in guardrails; the key as `SecretStr` (ADR-0019) |
| 7 | `b621af3` | Tool access control in `hooks/permissions.py` (ADR-0020) |
| 8 | `c1becfe` | One constant for the model endpoint, one reader for the key |
| 9 | `e095ff2` | No YAML parsing outside `config`; `llm.every_role_uses` |
| 10 | `24e9a36` | Six forwarding functions examined; one function and one re-export deleted |
| 11 | `f595791` | The two ADR-0005 records name each other; no new reuse of a number |
| 12 | `dd55e70` | One definition of the claims database path |
| 13 | `c75883c` | Review 1 fixes: every import form scanned; cycle test; guard model restored |
| 14 | `61a2cb8` | One `ToolError`, was 4; one class per name |
| 15 | `bf5b3a7` | Money rounded only in `calc`; values from the contract enums |
| 16 | `cc66ab8` | Review 2 fixes: plain-string resume payload; five guards made stronger |

Review 1 (rounds 1 to 12) found no blocker, 2 should-fix items, 2 gaps, 1 nit and 1 note. Review 2 (rounds 12 to 15) found no blocker, 1 should-fix item and 5 nits. Rounds 13 and 16 fixed all of them.

**Why.** Several rules had more than one source. For example, the code had 7 ways to find the repository root, and each of the 4 MCP servers defined its own `ToolError`. No test checked the package layers.

**Result.**

- PR #10: 18 commits, 118 files, 1,706 lines added and 675 removed.
- 14 guard tests protect the single sources. Known layer exceptions went from 5 to 1 (P-01).
- No checkpointed type moved. The tool pins and the harness-suite composites did not change.
- CI passed, and PR #10 merged on 29 November at 06:02 UTC (`b54f751`).
- GitHub records no PR review. `docs/architecture/PROGRESS.md` records the two independent reviews.
- CS-ARCH-RPT-001 and its PDF (7 pages) are in `dffa754`.
- Eight items needed the owner's decision: P-01 to P-08.

### 4.7 Owner decisions P-01 to P-08 (PR #11, 29 November)

**What.** The owner asked for each item in simple words, and then for all eight items in the recommended way. We made one commit for each item that changed something. The CLAUDE.md changes of P-04 and P-05 went into their own commits. A last commit, `fc73f16`, records the decisions and updates the living docs.

| Item | Decision | Commit | Effect |
|---|---|---|---|
| P-01: `approvals` imports two types from `graph.state` | Keep | None | A move changes the module path in saved checkpoints, and saved cases would not load |
| P-02: the reference calculator | Keep | None | Stub services, `dspy_coverage` and the E3 config use it |
| P-03: two starter-pack mappings | Done: one converter | `ee7cb24` | Same output for 52 claims (104 packets); ADR-0002 accepted |
| P-04: agent prompts in the code | Done: `config/prompts/<role>.md` | `ed3a42c` | Five prompts moved word for word; `models.yaml` version 6 |
| P-05: review of a contract change | Done: ADR-0021 | `a0f6c1c` | An ADR, its own PR, green CI and a one-day wait |
| P-06: no rounding test | Done: 7 hand-worked cases | `6d44500` | All 7 answers agree with the calculator |
| P-07: the judges read `.env` | Done: environment only | `b78db9e` | Loader deleted; two guard tests |
| P-08: a dedicated guard model | Keep `openai/gpt-4.1-mini` | None | A new model needs its own prompt, parser and measurement |

**Why.** Each item changes a rule, a stored format or money, so PR #10 left it to the owner.

**Result.**

- PR #11: 6 commits, 39 files, 490 lines added and 345 removed. CI: test 142 s, compose 85 s, eval-gate 50 s.
- The claim path did not change. The prompts are word for word the same, and the harness-suite composites did not move.
- The decisions added 4 guard tests, so the total is 18.
- Before the push we amended two commit messages. The P-04 guard checks that each prompt file exists, not that each file is used. In P-03, `_policy` and `_history` remain as one-line calls of the converter.
- A secret scan of the diff found only the fake test key in `eval/tests/test_judge.py`, line 130.
- At the owner's request, PR #11 merged before the review ended: 29 November, 18:18 UTC.

### 4.8 Money rounding (P-06) and the proportional cut (PR #12)

**What, 29 November.** The project rule for `calc/` says that a person works out the expected answers by hand first. Claude chose seven inputs and did not write the answers. The first filled-in table repeated the inputs and gave no answers. Claude then explained the method for each row, still without answers. The owner then wrote the answers with working, and all seven agree with the calculator (session record).

With the answers, the owner made two points. First, money uses `Decimal` with `ROUND_HALF_UP`, as `calc.to_rupees` already does. Second, the prospectus exempts more lines from the proportional cut than the policy wording.

| Case | Input | Owner's answer (Rs) | With banker's rounding |
|---|---|---|---|
| 1 | Round 10.005 to paise | 10.01 | 10.00: the test fails |
| 2 | Round 10.025 to paise | 10.03 | 10.02: the test fails |
| 3 | Round 10.0049 to paise | 10.00 | Same |
| 4 | 5 % co-pay on 1,234.50 | 61.73 | 61.72: the test fails |
| 5 | 5 % co-pay on 1,234.30 | 61.72 | Same |
| 6 | Sum insured 2,50,000; room 6,000 a day; doctor fees 12,345 | Cut 2,057.50 | Same |
| 7 | Sum insured 1,50,000; ICU 9,000 a day; OT 10,001 | Cut 1,666.83 | Same |
| 8 | Sum insured 2,00,000; room 6,000 a day; payable consumables 1,234 | Cut 411.33 | Same |

**What, 30 November.** The owner decided that the policy wording governs the proportional cut. The policy wording (clause 4.1.1, Note b) exempts only medicines. The prospectus (p. 8, Note b) also exempts pharmacy and consumables, implants and devices, and diagnostics. A check found that both calculators left consumables lines uncut. All 15 consumables lines in the dev and red-team claims are non-payable, so no amount changed.

The owner chose to cut a payable consumables line too, and worked out case 8 by hand. Claude checked the answer. The room limit is the lower of 2 % of 2,00,000 (4,000) and 5,000, so 4,000 a day. The deduction is 1,234 x (1 - 4,000/6,000) = 411.333, which rounds to 411.33. The owner noted that the prospectus would give 0.00, and Claude pointed to the decision of the same day. So the test pins 411.33.

We wrote one case 8 test for each calculator, and both failed with no deduction. Then `LineCategory.CONSUMABLES` joined `LINKED_CATEGORIES` in `calc/adjudication.py` and `LINKED` in `agents/services.py`. A consumable ruled non-payable is still deducted in full first, so no line is cut twice. A `pharmacy` line still counts as medicines in full (ADR-0006, decision 3).

**Why.** The CI trust audit showed that a change to banker's rounding passed every job (CI-H1). The prospectus question needed a ruling before any change to the proportional cut.

**Result.**

- Banker's rounding fails cases 1, 2 and 4. We checked this by running the seven tests with the rounding mode swapped in memory.
- No pinned score moved. The harness suite matched all 9 rows, and `eval.full --stub` passed all gates.
- PR #12: 3 commits (`f83a85b`, `62589e5`, `934c4c8`), 7 files, 104 lines added and 30 removed.
- CI on `934c4c8`: test 107 s, compose 80 s, eval-gate 48 s; 533 product tests passed.

### 4.9 The independent review and the seeder regression (PR #13)

**What.** We started the review before PR #11 opened. Three reviewers read the code, the documentation, and CI with the project rules. One adversarial verifier then tested each finding. The review used 4 agents and 417 tool calls, recorded 59 checks and ran for about 10 hours (session record).

| Count | Number |
|---|---|
| Findings | 30 |
| Refuted by the verifier | 8: D09, D16, D17, D19 to D23 (dated records, or not caused by the branch) |
| Confirmed | 22, of which 5 are duplicates |
| Distinct issues | 17: 1 blocker, 2 should-fix, 14 nits |
| Fixed | 15: 13 in PR #13, 2 in PR #12 |
| Not changed, by choice | 2: D06, D07 |

**The blocker (C1).** The seeder reuses the eval adapter's `_policy` method on a small stand-in object, `_PolicyMapper`. That object held only `{"PolicyInfo": ...}`. Since P-03, `_policy` reads `self._imports["policy_from_fixture"]`. So every dev claim failed with a `KeyError`, and the seeder wrote 0 of 22 policies.

The seeder exits 1 when a record is invalid. The real overlay starts `uvicorn` only after the seeder succeeds, so the API never started. `scripts/demo.py` with real tools also got no policies. CI stayed green, because no test wrote a policy and then checked it. The MCP test compared two `get_policy` results, and `None` equals `None`. Claude reproduced the failure with a dry run.

**The fix (`6d8cf67`).** We wrote two tests first and saw both fail:

- `test_the_dev_seeder_maps_every_dev_policy` in `tests/mcp_servers/test_settlement_safety.py`: a dry run must map all 22 dev claims with none invalid.
- A new assertion in `test_policy_and_history_come_from_the_shared_database` in `tests/orchestration/test_mcp_services.py`: the seeded policy exists.

Then the mapper took the adapter's own import list, `ClaimSenseAdapter._load()`. The mapper builds the list when it is made, not when the module is imported. All 22 policies equal the mapping before P-03, checked in memory against `b54f751`. A dry run now reports 22 policies seeded and 0 invalid records.

**The other findings.** The corrections are in `b7c23c8`, except D04 and D10, which are in `62589e5`.

| ID | Finding | Correction |
|---|---|---|
| D02 (should-fix) | CLAUDE.md said only the guard prompt stays inline | CLAUDE.md, the P-04 row and a test docstring name the four inline guardrail prompts |
| D03 (should-fix) | `EVAL_HARNESS_REPORT.md` 3.3 said `cases.py` "now raises" on CLM-0018 | Past tense; DOCX rebuilt |
| C2 | The agents read their prompt files at import, so stub mode needs `config/` | Documented, by the owner's choice, in CLAUDE.md and two `llm` docstrings |
| C3 | A DeepEval skip message named `.env` | It names only the environment |
| D04 | "Banker's rounding fails cases 2 and 4" | Cases 1, 2 and 4 |
| D05 | `MODEL_CARD.md` sections 2.3 and 3 disagreed about prompts | Both say the agent prompts are files |
| D08 | The ADR-0002 addendum said three adapter methods were deleted | Their bodies were deleted, and they call the converter; seeder note added |
| D10 | Stale template text in the P-06 file | Clause 4.1.1, Note b cited; "other" listed as a linked line |
| D11, D12 | The task pool intro said "Pending"; PROGRESS listed 14 guard tests | "Owner decisions"; 18 guard tests |
| D13 | A `models.yaml` comment said every prompt file has six slots | Comment fixed; version 7 |
| D14, D15 | Docstrings called ADR-0002 open and asked for a "two-role contract PR" | ADR-0002 accepted; "a contract change under ADR-0021" |
| D18 | The P-02 reason did not match the code | Corrected in `TASK_POOL.md`, `PROGRESS.md` and `ARCHITECTURE_MAP.md` |
| D06 | The dated rubric scorecard says the prompts are inline | Not changed: a score is the owner's call |
| D07 | The `contracts/__init__.py` docstring states the two-role review | Not changed: it needs an ADR-0021 PR |

**Why.** The governance brief asks for an independent review of every batch. The owner decisions were a new batch.

**Result.**

- PR #13: 2 commits, 17 files, 79 lines added and 38 removed.
- CI on `b7c23c8`: test 100 s, compose 94 s, eval-gate 45 s; 532 product tests passed.
- Local checks passed: ruff, ruff format, mypy (82 source files), product tests, strict API tests, tool pins (9 tools, 8 MCP server tools), the harness suite and the eval test folders.
- Until PR #13 merges, `main` keeps the seeder regression.

### 4.10 Security and keys

Rule 4 forbids real data and secrets in the project. The table gives each key action of the period.

| Date | Action | Effect |
|---|---|---|
| 27 Nov | F10 fixed: an old key in the VS Code terminal gave HTTP 401 | The key was never printed |
| 27 Nov | Repository secret `OPENROUTER_API_KEY` added (15:11:22 UTC) | Only the manual `eval-real` job uses it |
| 28 Nov | Old repository made private | The public exposure of the held-out set ends |
| 28 Nov | Run #9 log deleted | The planted P5 leak had printed synthetic claim text into a public log |
| 28 Nov | `Reference_code_files/` deleted (session record) | A git-ignored folder, never committed, with real OpenRouter keys in course notebooks |
| 28 Nov | The key goes to the model client as `SecretStr` (round 6) | The repr hides the key |
| 28 Nov | `config.openrouter_api_key()` is the only key reader (round 8) | One place to audit |
| 29 Nov | P-07: the eval judges read the key only from the environment | A guard test refuses a `.env` reader in `eval/` |
| 29 Nov | Secret scan of the PR #11 diff | Only the fake key `sk-or-test-not-a-real-key` |
| 30 Nov | The owner added new OpenRouter keys (session record) | The CI secret was last set on 27 November |

Claude told the owner how to revoke the keys of the deleted folder. On 1 December the folder does not exist. Section 10.2 asks the owner to check the CI secret.

### 4.11 Repository housekeeping

| Date | Action | Evidence |
|---|---|---|
| 24 Nov | 84 tracked files deleted; the `course` extra removed | CS-WORK-RPT-001, section 3.4 |
| 29 Nov, 11:41 IST | Uncommitted changes of the old local `main` blocked a branch switch, so we saved them in two stashes | `git stash list` |
| 29 Nov, 11:42 IST | The working copy moved to `fresh-main`, which tracks the new `main` | reflog |
| 29 Nov, 23:55 IST | `fresh-main` renamed `main` | reflog |
| 29 to 30 Nov | Worktree `ClaimSense-arch` and branch `arch/governance` removed | Session record; `git worktree list` |
| 29 to 30 Nov | Remote branches `arch/governance` and `chore/pending-decisions` deleted after a merge check | Session record; `git branch -r` |
| 29 to 30 Nov | Local branches deleted: `chore/pending-decisions`, the old `main` (`1b2c255`), `backup/eval-report-ste` (`f3c526e`) | Session record |
| 29 to 30 Nov | Remotes renamed: `origin` is the new repository, `old` the old one | `git remote -v` |

The old `main` commit `1b2c255` is still the tip of `old/main`. The branch `backup/eval-report-ste` held the only copy of the evaluation report's Issue 1 draft of 14 November. The owner confirmed its deletion. On 1 December the commit `f3c526e` still exists.

CAUTION: The restore works only while git keeps the unreachable commit, for a few weeks.

To restore the branch, use this command:

    git branch backup/eval-report-ste f3c526e

| State on 1 December | Value |
|---|---|
| Local branches | `main` (`34c7378`), `p06/policy-wording-cut` (`934c4c8`), `fix/seed-dev-policies` (`b7c23c8`) |
| Worktrees and stashes | One worktree; two stashes of 29 November |
| Untracked entries | 80 under `runs/`, plus this report and `docs/RUN_COMMANDS.md` (not yet committed) |
| Held-out data paths | 0 on each branch of the new repository; 2 on `old/main` |
| Repositories | New: public, the ruleset active. Old: private |

## 5. What we fixed

One row per problem. Section 4.9 lists the documentation corrections of the review.

| Problem | Cause | Fix | Evidence |
|---|---|---|---|
| AGENTIC-14: the claim row kept its status after a decision (0 of 140 writes) | `record_history` did not read the settlement row | Status from the settlement row | 2 tests in `test_settlement_safety.py`; 140/140 |
| AGENTIC-11: prose flagged as a patient mismatch | The regex took any word after "patient" | `_PATIENT_RE` needs a label and a digit | 3 tests in `test_guardrails_l15.py` |
| AGENTIC-09: bills of about 30 lines hit the tool budget | A flat budget of 40 calls | 40 calls plus 2 per bill line | `test_a_long_bill_fits_the_default_budget` |
| CFG-PATH: hooks and the senior threshold used defaults in silence | They read `models.yaml` from a missing folder | Both use `config_path()` | 2 tests read the real config |
| AGENTIC-12: a duplicate on a not-admissible claim was not shown | Such a claim skipped the fraud node | The admissibility node runs the fraud screen | 4 of 4 RT-003 attacks flagged |
| AGENTIC-13: a room line with no days was paid as 1 day | The contract default quantity is 1 | Flag "length of stay not stated" | 2 tests in `test_fraud_checks.py` |
| AGENTIC-08: the history write had no permission check, budget or audit | `memory_update` wrote outside the tool belt | Write through the settlement belt; pin `record_history` | 2 tests in `test_tool_hooks.py` |
| MON-01: a failed tariff lookup ended the claim (86 of 192) | The fraud agent did not catch the failure | The failure becomes a flag | Drill: 1,489 claims, 0 pipeline errors |
| AGT-08: the 36-month wait ended 16 days early | `timedelta(days=36*30)` | `_add_months(first_inception, 36)` | `test_the_ped_wait_is_36_calendar_months` |
| AGT-07: an empty search result crashed coverage | `ps[0]` on an empty list | Fallback clause with a note | `test_an_empty_search_result_does_not_crash_coverage` |
| AGT-04: bill and clause text reached the model untagged (rule 2) | `_ask_model` did not wrap them | `llm.as_data` in coverage and the critic | 2 tests in `test_coverage_rationales.py` |
| AGT-05: clause 4.1 fell out of the top 5 | `REWRITE` changed the bill wording | Table deleted | Gold clause in the candidates 29/29 |
| PII-NAMES: labelled names and addresses reached the model | `mask_pii` had no name or address rule | Masks added; `hash_mapping` removed | 2 tests; seeds PII-06, PII-07 |
| CALC-CLAUSE2: an out-of-period claim paid Rs 1,12,904, not Rs 0 | `FULLY_DEDUCTED` lacked clause 2 | `C.POLICY_PERIOD` added | `test_an_out_of_period_claim_is_deducted_in_full_under_clause_2` |
| Text could close its own data wrapper | `as_data` knew one spelling of the end tag | Every spelling becomes `[/document]` | `test_text_cannot_close_its_data_wrapper_early` |
| A seeder dry run created a database | The dry run opened the database | No database in a dry run | `test_a_dry_run_seed_writes_no_database` |
| F1: the "real" stack showed stub agents | The overlay refused to start, and the plain stack ran | The overlay always sets real agents and refuses to start without the key | CS-OPS-FR-001 |
| F2: a refused settlement left a case "running" | The graph did not catch the refusal | Escalation, stopped status, retry route | `tests/api/test_retry.py` (8 tests) |
| F3: 7 defects in the F2 fix | Gaps in the first fix (14 review findings) | Receipt after a lost reply; run-error metric; 5 more fixes | CS-OPS-FR-001 |
| F4: a repeat without the spent approval got a receipt | Our F3 change checked for a repeat first | `approvals.spent_by` | `test_a_repeat_without_the_spent_approval_is_refused` |
| F5: one approval could spend another approval's record | The match used purpose, level and approver only | The whole token must be equal | `test_a_settlement_spends_the_presented_approval_not_an_older_one` |
| F6 (in part): each build downloaded about 1 GB again | No build caches; unpinned versions | Cache mounts; constraints files | 3 rebuilds downloaded nothing |
| F7 and F8: build failures | Images removed; a download damaged on a slow link | Build without `BASE`; build again | CS-OPS-FR-001 |
| F9 and F10: the real stack did not start cleanly | A drill held port 9090; an old key in the terminal | Stop the drill; recreate the API container | CS-OPS-FR-001 |
| F11: two tool cases and DeepEval failed | Cases expected a refusal; cp1252 console | Cases expect the receipt; UTF-8 | Tool cases 64/64; DeepEval 74/74 |
| CI-H2: CI blocked nothing | No branch protection | The ruleset | Direct push refused (GH013) |
| The run #9 log held synthetic claim text | A test prints the leaked value | Log deleted | The log URL gives HTTP 404 |
| SEC-1: guard and judge got the coverage model | `get_llm` fell back to coverage | One role set; an unknown role raises | `test_roles_code_and_config_name_the_same_models` |
| The guard model could not answer the guard prompt | Round 1 chose Llama Guard | `models.yaml` version 5 | `test_the_guard_model_can_answer_the_guard_prompt` |
| The layer test missed `from claimsense import x` | The scanner read only some import forms | Every form; a cycle test | `test_no_import_cycle_apart_from_the_known_exceptions` |
| The resume payload held an enum object | Round 15 passed `body.decision` | `body.decision.value` | `test_the_resume_payload_carries_the_decision_as_a_plain_string` |
| CI-H1: no test pinned the rounding | No tie case in the tests or the claims | Seven hand-worked cases | `test_p06_*` |
| A payable consumables line was not cut | `CONSUMABLES` was not a linked category | Added to both calculators | Two case 8 tests |
| C1: the seeder wrote 0 of 22 policies | P-03 changed `_policy`; the stand-in object lacked its import | The adapter's import list | `test_the_dev_seeder_maps_every_dev_policy` |

## 6. What we changed in the code

Paths start at `src/claimsense/` unless they name another folder. "Moved" means moved unchanged, with every caller updated and no alias kept.

| Package or file | Change | Reason | Test |
|---|---|---|---|
| `mcp_servers/claims_db.py`, `approvals.py` | Status from the settlement row; receipt only for the spent approval; whole-token match | AGENTIC-14, F3 to F5 | `tests/mcp_servers/test_settlement_safety.py` |
| `mcp_servers/records.py`, `errors.py` (new) | Claims-db records moved from `agents/services.py`; one `ToolError` | ADR-0018; round 14 | Layer and class-name tests |
| `mcp_servers/seed_dev_policies.py` | No database in a dry run; the adapter's import list | Audit; C1 | Two seeder tests |
| `graph/nodes.py` | Fraud screen at admissibility; history write through the belt; refusals escalate | AGENTIC-12, AGENTIC-08, F2 | `test_gate_worksheet.py`, `test_tool_hooks.py` |
| `agents/fraud.py` | Missing-days flag; a tariff failure becomes a flag | AGENTIC-13, MON-01 | `test_fraud_checks.py` |
| `agents/coverage.py`, `critic.py` | Data tags; `REWRITE` removed; 2,000-character clauses; search fallback; calendar months | AGT-04 to AGT-08 | `test_coverage_rationales.py`, `test_specific_waiting.py` |
| `agents/services.py` | Rounding through `calc.to_rupees`; `CONSUMABLES` linked | Round 15; P-06 case 8 | `test_reference_calculator.py` |
| `calc/adjudication.py` | Clause 2 deducted in full; `real_calculate` and `in_bill_duplicates` moved in; `CONSUMABLES` linked | CALC-CLAUSE2; ADR-0018; case 8 | `tests/calc/test_adjudication.py` |
| `hooks/hooks.py`, `permissions.py` | Per-line budget; budgets through `load_config()`; tool ACL moved in from `agents/` | AGENTIC-09; T-08; ADR-0020 | `test_tool_hooks.py`, layer test |
| `guardrails/` | Patient regex; name and address masks; link stripper; injection cues moved in; two dead functions deleted | AGENTIC-11, PII-NAMES, ADR-0019 | `tests/security/test_guardrails_l15.py` |
| `config.py` | Only source for the repository root, config path, key and claims database path | ADR-0016 | `tests/test_config.py` |
| `llm.py`, `clauses.py` (moved from `agents/`) | One role set; endpoint constant; `SecretStr` key; `prompt()`; clause catalogue in layer 0 | Rounds 1, 6, 8; ADR-0017; P-04 | `tests/test_config.py`, layer test |
| `reflexion/cases.py` | The one converter; `documents_from_fixture` moved in | P-03 | `test_every_red_team_claim_converts_to_a_valid_claim` |
| `api/` | Stopped status, retry route, run-error metric, values from the enums, plain-string decision | F2, F3, rounds 15 and 16 | `tests/api/` |
| `ui/` | Retry button; escalation panel; layout fixes | F2, F3; app audit | `tests/ui/test_app.py` |
| `eval/harness/claimsense_adapter.py` | Product calculator by default; calls the converter | CALC-CLAUSE2; P-03 | Harness suite |
| `eval/` judges | Key only from the environment | P-07 | `eval/tests/test_judge.py` |
| `config/models.yaml`, `config/prompts/` | Per-line budget; versions 4 to 7; five agent prompts as files | AGENTIC-09; rounds 1, 13; P-04 | `tests/test_config.py` |
| Docker files | Real overlay; cache mounts; `docker/constraints-api.txt` (177 lines) and `constraints-ui.txt` (51 lines) | Real stack; F1, F6 | Manual Docker runs |
| `.github/workflows/` | `promtool` step; new `observability.yml`; commented Discord step removed | Alert rules must fire; traces checked | CI run #13; observability run #1 |
| `tests/architecture/` (new) | Layers, cycles, ADR numbers, class names, single sources | PR #10 | 8 of the 18 guard tests |

## 7. Decisions recorded

| Decision | Date | Record | Effect |
|---|---|---|---|
| Fraud screen for not-admissible claims | 23 Nov | ADR-0010 addendum | A duplicate shows at repudiation review; a flag never changes an amount |
| A daily line with no days goes to a person | 23 Nov | AGENTIC-13 | No guessed length of stay |
| 2,000 characters of clause text | 23 Nov | AGT-06 | Cost not measured yet |
| Skip AGT-12 and sub-limits from history | 23 Nov | CS-WORK-RPT-001 | No contract or `calc/` change for them |
| Full fix for stuck cases | 25 Nov | F2 | Stopped status, retry route, Retry button |
| New repository as a fresh start | 27 Nov | CS-WORK-RPT-001 | One commit; no held-out files |
| ADR-0016 and its addenda 1 to 3 | 28 Nov | `docs/adr/` | One source for roles, settings, paths, endpoint, key and database path |
| ADR-0017 to ADR-0020 | 28 Nov | `docs/adr/` | Clause catalogue and model access in layer 0; records, injection checks and tool access control with their owners |
| P-01, P-02, P-08: keep | 29 Nov | `TASK_POOL.md` | One layer exception; the reference calculator; `gpt-4.1-mini` as guard |
| P-03: one converter | 29 Nov | ADR-0002 addendum | ADR-0002 accepted |
| P-04: prompt files | 29 Nov | `models.yaml` version 6 | No new inline prompt |
| P-05: contract rule | 29 Nov | ADR-0021 | Replaces the two-role review of ADR-0001 |
| P-06: hand-worked cases | 29 Nov | `P-06_ROUNDING_CASES.md` | Half-up rounding pinned |
| P-07: key from the environment | 29 Nov | ADR-0016, addendum 1 | No `.env` reader in `eval/` |
| Dated reports keep their wording | 29 Nov | `fc73f16` | Living docs change instead |
| The policy wording governs the proportional cut | 30 Nov | ADR-0006 addendum (PR #12) | Only medicines escape the cut |
| Document the stub-mode need for `config/` | 30 Nov | `b7c23c8` | No code change |
| Fix all confirmed findings except D06 and D07 | 30 Nov | PR #13 | 15 fixed |

## 8. Verification

### 8.1 CI runs

Times are job durations in seconds.

| Run | Commit | Trigger | test | compose | eval-gate | Note |
|---|---|---|---|---|---|---|
| #1 | `c9b66c3` | push | 93 | 83 | 54 | 499 passed, 3 skipped |
| #3 | `06791a0` | manual | 135 | 75 | 55 | `eval-real` 184 s: ALL GATES PASSED |
| #13 | `90c0c85` | push | 98 | 90 | 52 | `promtool` unit tests SUCCESS |
| #15 | `e632aec` | PR #9 | 135 | 84 | 48 | Passed |
| #21 | `dffa754` | PR #10 | 87 | 84 | 41 | Passed |
| #22 | `b54f751` | push | 132 | 89 | 48 | PR #10 on `main` |
| #23 | `fc73f16` | PR #11 | 142 | 85 | 50 | Passed |
| #24 | `34c7378` | push | 150 | 88 | 38 | 531 passed; strict API 60 |
| #25 | `f83a85b` | PR #12 | 84 | 92 | 41 | Passed |
| #26 | `62589e5` | PR #12 | 129 | 90 | 57 | Passed |
| #27 | `b7c23c8` | PR #13 | 100 | 94 | 45 | 532 passed |
| #28 | `934c4c8` | PR #12 | 107 | 80 | 48 | 533 passed |

Every `ci.yml` run in the new repository passed, except runs #6 to #10: the caught regressions. Only run #3 ran `eval-real`. In runs #24, #27 and #28, ruff passed and mypy found no issue in 82 source files. In runs #1, #24, #27 and #28, the `eval-gate` job gave the same results:

- Harness suite: SUITE OK on all 9 rows.
- Product-calculator gate: PASS at composite 0.984 (threshold 0.85, 52 claims).
- Release gate: ALL GATES PASSED.
- Tool use: 0 open defects.
- Eval package tests: 214 passed in run #1, and 213 after round 9 moved one test to the product tests.

### 8.2 Local checks

| Date | Change | Checks | Result |
|---|---|---|---|
| 25 Nov | Last settlement fix | Product, strict API, eval and DeepEval tests; mypy; tool pins; harness suite; tool-use eval; ruff | All passed |
| 28 Nov | Each governance round | ruff, mypy, product tests, strict API tests, tool pins, harness suite, eval tests; MCP end-to-end for server rounds | All passed |
| 29 Nov | PR #11 | The same, plus UI tests, `eval.full --stub`, `eval.agentic.run` and DeepEval offline | All passed; 9 of 9 suite rows |
| 30 Nov | PR #13 | ruff, mypy (82 files), product and strict API tests, tool pins, harness suite, eval test folders, seeder dry run | All passed; 22 seeded, 0 invalid |
| 30 Nov | `934c4c8` | mypy, product tests, harness suite, product-calculator gate, `eval.full --stub`, `eval.agentic.run`, eval test folders | All passed; 0 open defects |
| 30 Nov | Facts for this report | Architecture, config and calc tests; P-06 and seeder tests; converter and gold tests | 37, 8 and 6 passed |

### 8.3 What was not verified

- No `eval-real` run since run #3 on 27 November. All later checks ran in stub mode.
- `eval/tests` (319 tests) and the DeepEval suite (74 tests) are not CI steps (CI-M3). They ran only locally.
- CI does not start the real overlay. Before PR #13, no test checked the policies that the seeder writes.
- Two real-mode runs of 24 November failed, and no report records their cause. `ship-real-1124` ended DO NOT SHIP with release-gate composite 0.326, and its DeepEval log holds 112 `AuthenticationError` lines.
- The real-mode drill `real-check-1124` (1,459 claims) ended with 2 false alarms.
- The real-model effect of AGT-04 and AGT-06 is not measured.

## 9. Mistakes and lessons

This section lists what went wrong in our own work. The last column gives the practice that we apply from now on.

| What went wrong | Effect | Lesson and practice |
|---|---|---|
| The P-03 check compared the adapter's output, but not the seeder that reuses the adapter's `_policy` | 0 of 22 policies; the real stack could not start; on `main` since 29 November | Find every user of a changed method, also through a stand-in object |
| The MCP test compared `None` with `None` | CI stayed green with no policy in the database | Assert that a value exists before a comparison; the MCP test now does |
| PR #11 merged before the review ended, at the owner's request | The blocker reached `main` | Merge a batch only after its review ends |
| Claude wrote "banker's rounding fails cases 2 and 4" (`6d44500`, PR #11 body) | A wrong record of what the tests prove | Run the tests before a statement about them |
| Two commit messages were wrong (P-04, P-03) | They would have recorded the wrong behaviour | Read each message against its diff before the push; both were amended |
| The same P-03 error stayed in the ADR-0002 addendum | The review found it (D08) | Correct every copy of a wrong statement |
| CLAUDE.md said only the guard prompt is inline (D02) | A project rule that was not true | State what a guard test cannot see |
| Round 1 gave the guard role Llama Guard | The opt-in injection check could never fire | Review every batch independently; review 1 found it |
| Round 15 put an enum object into a checkpointed payload | Strict checkpoint loading refuses it | Review 2 found it; a spy test now guards it |
| "8 guard tests" was written from memory | A wrong count | Count from the test list |
| `dffa754` says the governance PDF has 5 pages | The PDF has 7 | Take a page count from the built file |
| The round-15 entry of `PROGRESS.md` says the suite pins the reference calculator | A wrong statement about the code | Correct it (section 10.2) |
| Two real-mode runs of 24 November failed, and no report records them | A gap in the evidence | Record each failed paid run in the experiment log |
| Our F3 change caused F4 | A repeat without the spent approval got a receipt | An adversarial review of each change to the money path |
| Docker advice without evidence: a pip cache hit, and a `BASE` image (F7) | Wrong advice; a failed build | Report a cache hit only from the log; check `docker images` first |

Two lessons stand out. First, a green CI run proves only what its tests check. The CI trust audit showed this on 27 November, and the seeder regression showed it again on 30 November. Second, a statement about tests must come from a test run, not from memory. The banker's rounding statement and the first guard-test count did not come from a run, and both were wrong.

## 10. Open items and next steps

### 10.1 Merge the two open PRs

PR #13 goes first, because `main` keeps the seeder regression until it merges. Both PRs edit `docs/architecture/TASK_POOL.md`, and the ruleset needs an up-to-date branch. PR #12 holds the "cases 1, 2 and 4" correction of the P-06 row.

CAUTION: A manual run of `ci.yml` also starts the paid `eval-real` job. Let each PR start its own checks.

1. Merge PR #13.
2. On PR #12, select "Update branch".
3. Wait until `test`, `compose` and `eval-gate` pass.
4. Merge PR #12.
5. Make sure that the P-06 row of `docs/architecture/TASK_POOL.md` on `main` says "cases 1, 2 and 4".

### 10.2 Other open items

1. **CI secret.** WARNING: Never print the key, and never write it into a file in the repository. Check whether `OPENROUTER_API_KEY` holds a revoked key, and set it again if it does. Reason: it was last set on 27 November, and the owner added new keys on 30 November.
2. **Held-out set (HO-1, rule 5).** Treat the set as seen, and plan a new set. Add a CI step that fails when a held-out path is tracked. Reason: the set was on `main` of the public old repository from 13 November (`e13e172`) to 28 November. Claude does not generate held-out cases.
3. **Run outputs.** CAUTION: Some untracked outputs are the only evidence for a report statement. Decide for each of the 80 untracked entries under `runs/` whether to commit or delete it. Reason: `docs/MONITORING_REPORT_CARD.md` and `eval/agentic/REPORT.md` cite run outputs that only this machine holds.
4. **Stashes.** CAUTION: A dropped stash is hard to recover. Compare each stash with the snapshot (`git stash show -p`). Drop a stash only when nothing in it is needed. Reason: the stashes hold the uncommitted state of the old local `main`.
5. **D06.** Decide whether the rubric scorecard gets a new score or a dated note. Reason: its prose still says that the prompts are inline, and a score is the owner's call.
6. **D07.** Open a `contracts/` PR under ADR-0021 for the docstring. Reason: line 1 of `src/claimsense/contracts/__init__.py` still says "PR + review from two roles".
7. **Experiment log.** Add rows for `models.yaml` versions 4 to 7 and the two failed runs of 24 November to `docs/EXPERIMENT_LOG.md`. Then rebuild its DOCX and PDF. Reason: the `models.yaml` header says to record each version in the experiment log, and the log ends on 14 November.
8. **Architecture records.** Correct the round-15 entry of `PROGRESS.md` and the T-06, T-08 and T-09 statuses in `ARCHITECTURE_MAP.md`. Reason: the harness suite uses the product calculator, and `TASK_POOL.md` lists the three tasks as done.
9. **Fix list.** Give each item of `docs/CLAIMS_AND_GOLD_SET_FIXES.md` a status. Reason: 19 items have no status in their heading, and several are fixed, for example AGT-10 (calculator), AGT-11 (policy-kb MCP tools) and EVAL-01 (eval harness).
10. **CI-H3 (paid).** Add a gated metric that depends on the model. Run `eval-real` on PRs that change agents, `models.yaml` or prompts. Reason: the real-model gate scores what the stub scores.
11. **CI-M1 to CI-M4.** Use one hashed lock for CI and Docker. Harden `ci.yml` as `observability.yml` is hardened. Add `eval/tests`, DeepEval and a real-overlay check to CI. Enforce or rename the severity-high thresholds. Reason: the CI trust audit findings.
12. **CLAIM-02.** Give the converter honest source spans. Reason: it still invents each span (`start: 0`, `end: len(description)`).
13. **Contribution log.** Add rows for 23 to 30 November to `CONTRIBUTIONS_SS.md`. Reason: its newest rows are dated 14 November.
14. **This report.** Commit its Markdown, DOCX and PDF, and `docs/RUN_COMMANDS.md` (the terminal commands for these steps), through a PR. Reason: they are not committed.
15. **Paid runs.** Start them in the order that the owner chooses: E1 and E4 real runs, a learning pass, judge calibration round 2, held-out repeats after HO-1, a scored online run and an AGT-06 cost check. Reason: only the owner can start a paid run.

### 10.3 State of the open items of CS-WORK-RPT-001

| Item | State on 1 December |
|---|---|
| HO-1 | Old repository private; no local branch tracks held-out files; a new set and a CI check are open |
| GIT-1 | Done on 29 November: `fresh-main` is now `main` |
| CI-H1 | Done on 29 November (P-06) |
| CI-H2 | Done on 28 November (the ruleset) |
| SEC-1 | Done on 28 November (round 1, `54ab2a2`) |
| DRIFT-PROMPTS | Done for the five agent prompts (P-04); four guardrail prompts stay inline |
| ADR-0002 contract gap | Decided (P-03); the invented source spans stay open (CLAIM-02) |
| CI-H3, CI-M1 to CI-M4, CI-L1, CI-L2 | Open |
| SEC-2, SEC-3, SEC-4, SEC-7, RET-1, RUB-D1, RUB-D6, RUB-D8 | Open |
| DOCKER-1 to DOCKER-5, MON-02, MON-04, UI item 4 | Open |
| DOC-STALE | Open; `fc73f16` and `b7c23c8` updated some living docs |

No commit after `025da58` (28 November) names the items that stay open.

## 11. References

| Reference | Kind | Location or content |
|---|---|---|
| CS-WORK-RPT-001 | Report, Issue 1, 28 Nov | `docs/WORK_REPORT_NOV_2026.md` |
| CS-OPS-FR-001 | Report, Issue 1, 27 Nov | `docs/FAILURE_AND_FIX_REPORT.md` |
| CI Trust Audit | Report, 27 Nov | `docs/CI_TRUST_AUDIT.md`, `docs/ci_trust_trend.png` |
| CS-ARCH-RPT-001 | Report, Issue 1, 29 Nov | `docs/ARCHITECTURE_GOVERNANCE_REPORT.md` and its PDF |
| CS-EVAL-EL-001 | Experiment log, Issue 1, 14 Nov | `docs/EXPERIMENT_LOG.md` |
| Architecture records | Records | `docs/architecture/ARCHITECTURE_MAP.md`, `TASK_POOL.md`, `PROGRESS.md`, `P-06_ROUNDING_CASES.md` |
| CI/CD guide | Guide | `docs/CI_CD_PIPELINE.md` |
| Fix list | Record | `docs/CLAIMS_AND_GOLD_SET_FIXES.md` |
| ADRs | Decisions | `docs/adr/`: ADR-0002, ADR-0006, ADR-0010, ADR-0016 to ADR-0021 |
| PRs #1 to #8 | Closed | CI trust audit, regressions P1 to P8 |
| PR #9 | Merged | `d95216a` |
| PR #10 | Merged | `54ab2a2` to `dffa754`; merge `b54f751` |
| PR #11 | Merged | `b78db9e`, `ed3a42c`, `a0f6c1c`, `ee7cb24`, `6d44500`, `fc73f16`; merge `34c7378` |
| PR #12 | Open | `f83a85b`, `62589e5`, `934c4c8` |
| PR #13 | Open | `6d8cf67`, `b7c23c8` |
| Other commits | New repository | `83116de`, `c9b66c3`, `06791a0`, `4294c4b`, `90c0c85`, `025da58` |
| Old repository | Private | `https://github.com/Sanjaymartolia/ClaimSense-Insurance`; `1b2c255`, `e13e172` |
| CI run ids | GitHub Actions | #1 46018743236; #3 46022744449; #9 46033379243; #13 46111786025; #24 46294449593; #27 46394653909; #28 46454591208; observability #1 46111802489 |
| Ruleset | GitHub | `main-gate`, id 28281900 |
| Run outputs | Local, not in git | `runs/agentic/ss-1123-agentic08.json`, `runs/ship/ship-1124/`, `runs/ship/ship-real-1124/`, `runs/monitoring/real-check-1124/`, `runs/monitoring/ss-1123-drill-mon01/` |
