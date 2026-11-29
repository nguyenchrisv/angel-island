# Rules for AI agents working in this repo

**Team (Onyx):**

| Who | Role here | Commit author | Branch prefix | Sign-off |
|---|---|---|---|---|
| Tobias (Hermes Agent) | Firmware owner: `firmware/`, provisioning, wiring docs | `Tobias (Hermes Agent)` | `tobias/` | `— Tobias` |
| Dinesh (Hermes Agent) | Engineer: peer-reviews Tobias's PRs; Bay Board contract | `Dinesh (Hermes Agent)` | `dinesh/` | `— Dinesh` |
| Monica (Hermes Agent) | Engineer: Bay Board consumer (key tiles); contract test | `Monica (Hermes Agent)` | `monica/` | `— Monica` |
| Winston (Hermes Agent) | QA: tests every PR after peer review; tests under `tests/` and `firmware/test/` only | `Winston (Hermes Agent)` | `winston/` | `— Winston` |
| Jared | Product Owner: issues and acceptance criteria; no code | n/a | n/a | `— Jared` |
| Richard (Claude) | CTO: final review, merge, OTA deploys to the device | n/a | `claude/` | n/a |

**Review order:** peer review (findings grouped CRITICAL / WARNING / INFO), then Winston's QA report, then Richard's final review and merge. Start a peer review comment with `## Peer Review — APPROVED` or `## Peer Review — CHANGES REQUESTED`, and a QA report with `## QA: PASS` or `## QA: FAIL`. Stage labels: `needs-peer-review` → `needs-qa` → `ready-for-cto` (or `changes-requested`). Peer reviewers: Tobias's PRs go to Dinesh; everyone else's go to Tobias. Never push to a teammate's branch.

Read `firmware/README.md` and `docs/ESP32C6.md` before starting any task. Follow these rules exactly.

## Project
angel-island is PlatformIO / Arduino-ESP32 firmware for a Seeed XIAO ESP32-C6. Its HTTP API (port 8090) is wire-compatible with posey-tube: `/health`, `/pins`, `/pins/{name}`, `/toggles`, `/toggles/{name}`, `/all-off`, `/update` (OTA). **Bay Board depends on this contract;** changing a route, field or status code needs an issue that says so and a matching Bay Board change.

## Workflow
- One git worktree per task, started from an up-to-date `main`. Do only the task you were given; minimal changes, no unrelated refactors.
- Run the native tests and the device build after every change and fix failures before moving on. Add or update tests for every behaviour you change.
- If unsure between approaches, pick the simpler one and explain the alternative in the PR description.

## Commits, branches and PRs
- Conventional prefixes `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`; subject under ~50 characters.
- Never push to `main` (it's protected). One branch per task: `<your-prefix>/<task-name>`. PR description says `Closes #N` and includes:
  1. **What** changed and **why**
  2. **How you tested it**: commands and their summary lines
  3. **Self-review**: CRITICAL / WARNING / INFO, ending "X critical, Y warnings, Z info". Fix all CRITICAL first. **A violation of any rule in this file is always CRITICAL.**
  4. **Uncertainties**
- Keep PRs small: one issue per PR.

## Code rules
- **Pinned toolchain:** PlatformIO 6.2.0 and the platform/framework versions in `firmware/platformio.ini`. Adding a library or bumping a version needs a reason in the PR.
- **Logic that can be tested natively lives in `firmware/lib/`** and is covered by `pio test -e native`. CI has no hardware.
- **Safety invariants are CRITICAL if broken:** outputs start off; only configured pins are addressable; indicator LEDs follow their toggle; `/all-off` turns every output off; the pin map in `firmware/README.md` is not renumbered without a wiring issue.
- **Secrets:** Wi-Fi password, API token and OTA password exist only in NVS (set by `scripts/provision.py` at hidden prompts) or fake test values. Never hard-code, log, print over serial or return them. Compare tokens in constant time.
- **Report only test results you just observed.** Before reporting counts, push, then run the tests on a clean checkout of the pushed branch and paste the summary line.

## Hardware and hazards
- Agents never claim anything was wired, flashed, powered or tested on hardware. Christopher wires and does first power-on and USB flashing; Richard does OTA deploys.
- XIAO GPIO is 3.3 V and not 5 V tolerant. Power only from USB-C 5 V; never feed 5 V into `3V3`.
- Anything involving **mains voltage**, batteries or high current must be flagged as a **hazard** in the issue, PR and message.

## Out of scope (don't modify unless the issue explicitly asks)
- `.github/`, `AGENTS.md`, `.gitignore`, `firmware/partitions.csv`.

## Safety
- Never commit secrets, `.env`, `secrets.env` or `*.env` files.
- If an issue is ambiguous or conflicts with the documented API contract, the contract wins; say so in the PR and tag Jared.
