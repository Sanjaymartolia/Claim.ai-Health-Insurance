# ClaimSense: terminal commands to run

**For:** the owner, in the VS Code terminal (Windows PowerShell). **Date:** 1 December 2026.
**Full list of every command:** `docs/COMMAND_REFERENCE.md`. This file gives the commands for the
current work, in the order to run them.

Rules for every section:

- Run each command from the repository folder, with the virtual environment active (section 1).
- Free commands set `CLAIMSENSE_LLM=stub`. Paid commands are in section 8 only, and each one has a
  CAUTION.
- No command here prints the OpenRouter key. Never paste the key into a file, a chat or a screenshot.

## 1. Open the project

```powershell
cd C:\Users\HP\OneDrive\Documents\ClaimSense-Insurance
.\.venv\Scripts\Activate.ps1
git switch main
git pull
```

If `Activate.ps1 cannot be loaded`, allow scripts for this terminal only, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## 2. Choose free or paid mode

```powershell
$env:CLAIMSENSE_LLM = "stub"        # free: every agent uses its deterministic fallback
[bool]$env:OPENROUTER_API_KEY       # True: this terminal has the key (it never shows the key)
```

VS Code loads `.env` only into a new terminal. After you change `.env`, open a new terminal. In a
terminal outside VS Code, load the key with these two lines (they do not show the key):

```powershell
$line = Select-String -Path .env -Pattern '^\s*OPENROUTER_API_KEY\s*=' | Select-Object -First 1
$env:OPENROUTER_API_KEY = ($line.Line -split '=', 2)[1].Trim().Trim('"')
```

## 3. Merge the two open pull requests

Skip this section when both PRs are merged (check with `gh pr list --state all --limit 5`).
PR #13 (the seeder fix and the review corrections) and PR #12 (the policy wording governs the cut;
payable consumables are cut) both passed CI. Merge PR #13 first: until it merges, `main` keeps the
seeder bug. Both edit `docs/architecture/TASK_POOL.md` in different rows, so the second one needs
an update first.

```powershell
gh pr checks 13                     # every required check must say "pass"
gh pr merge 13 --merge
gh pr update-branch 12              # brings PR #12 up to date with main
gh pr checks 12 --watch             # wait until CI passes again
gh pr merge 12 --merge
git switch main
git pull
```

If `gh` is not found, use its full path: `& "C:\Program Files\GitHub CLI\gh.exe" pr checks 13`.
If `gh pr update-branch 12` reports a conflict, stop and ask Claude. After both merges, the P-06
row of `docs/architecture/TASK_POOL.md` on `main` must say "cases 1, 2 and 4".

After both merges, delete the two merged branches (`-d` refuses a branch that is not merged):

```powershell
git push origin --delete p06/policy-wording-cut fix/seed-dev-policies
git branch -d p06/policy-wording-cut fix/seed-dev-policies
```

## 4. Check the fixes of 30 November (after both merges)

```powershell
$env:CLAIMSENSE_LLM = "stub"
python -X utf8 -m claimsense.mcp_servers.seed_dev_policies --dry-run
pytest tests/calc/test_adjudication.py tests/orchestration/test_reference_calculator.py -k "p06 or consumable"
pytest tests/mcp_servers/test_settlement_safety.py -k seeder
```

Expected results:

- The dry run prints `policies seeded : 22` and `invalid records : 0`. It writes no database.
- Case 8 passes in both calculators: a payable consumable of Rs 1,234 gets a deduction of
  Rs 411.33.

## 5. Run the free checks (the same checks as CI)

```powershell
$env:CLAIMSENSE_LLM = "stub"
ruff check .
ruff format --check .
mypy
pytest                                  # product tests, about 5 minutes
$env:LANGGRAPH_STRICT_MSGPACK = "true"; pytest tests/api; Remove-Item Env:LANGGRAPH_STRICT_MSGPACK
python -m claimsense.hooks.pins         # tool definitions match their reviewed pins
python -X utf8 -m eval.harness.suite    # expect "SUITE OK: all 9 rows match"
pytest eval/tests -q                    # 319 eval tests
```

Every stage at once, with one verdict (replace `ss-1201` with your initials and the date; use a new
label every time):

```powershell
python -X utf8 -m eval.ship --label ss-1201-stub --stub
```

## 6. Update the CI key (only if you revoked the old key)

The repository secret `OPENROUTER_API_KEY` was last set on 27 November 2026. Only the manual,
paid `eval-real` job uses it.

```powershell
gh secret list                          # shows when each secret was set, never its value
gh secret set OPENROUTER_API_KEY        # paste the new key when it asks; the key is not shown
```

## 7. Run the application (free)

Terminal 1, the case API:

```powershell
$env:CLAIMSENSE_LLM = "stub"
$env:CLAIMSENSE_REVIEWERS = "local-alice=alice:adjudicator,local-bob=bob:senior"
uvicorn claimsense.api.main:app         # http://127.0.0.1:8000; one process, no --workers
```

Terminal 2, the case UI:

```powershell
python -m claimsense.ui                 # http://127.0.0.1:8501; calls the API on port 8000
```

Both in containers (stub agents). Stop with Ctrl+C, then remove the containers:

```powershell
docker compose up --build api ui
docker compose down
```

## 8. Paid runs (real models)

CAUTION: Each command in this section calls OpenRouter models and costs money. A real 4-minute
monitoring drill cost $0.17; the real ship check takes about 40 minutes.

```powershell
Remove-Item Env:CLAIMSENSE_LLM -ErrorAction SilentlyContinue
[bool]$env:OPENROUTER_API_KEY           # must be True
python scripts/run_one.py --list
python scripts/run_one.py CLM-0004      # one claim, real model, node trace
python -X utf8 -m eval.ship --label ss-1201-real
```

The real Docker stack (real agents and real tools). `.env` must hold `OPENROUTER_API_KEY` and
`CLAIMSENSE_APPROVAL_SECRET` (a long random value). Its API starts only after the dev-policy
seeder succeeds, which needs the PR #13 fix:

```powershell
docker compose -f docker-compose.yml -f docker-compose.real.yml up --build
```

The paid CI job `eval-real` runs only when you start the workflow by hand. This also runs every
free job:

```powershell
gh workflow run ci.yml --ref main
gh run list --workflow ci.yml --limit 3
```

## 9. Tidy the working copy (optional)

CAUTION: A dropped stash is hard to get back. Look at a stash before you drop it.

```powershell
git stash list                          # two stashes from the folder switch of 28 November
git stash show -p stash@{1} | more      # look first
git stash drop stash@{1}                # only when you are sure
git status --short runs                 # untracked run outputs (75 entries on 30 November)
```

The Issue 1 draft of the evaluation report (deleted branch `backup/eval-report-ste`) can be
restored for a few weeks only:

```powershell
git branch backup/eval-report-ste f3c526e
```

## 10. Build the documents

Edit the Markdown, then build again. Never edit a generated DOCX, PDF or HTML by hand.

```powershell
python -m eval.tools.build_report_docx  # docs/ClaimSense_Eval_Harness_Report.docx
python scripts/build_pdf.py             # docs/ClaimSense_Technical_Workflow.html and .pdf
python -m eval.tools.build_report_docx --source docs/WORK_FIX_CHANGE_REPORT_NOV_2026.md --target docs/ClaimSense_Work_Fix_Change_Report.docx
```

The PDF of the work report uses the renderer of `scripts/build_pdf.py` with its own title. Ask
Claude to build it again after a change.
