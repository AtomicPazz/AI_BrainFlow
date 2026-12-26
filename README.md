# AI BrainFlow: how I build with Claude

My working style and development process, written as skills that Claude can load. It combines Anthropic's guidance, ideas from four engineers I follow, and what has held up in my own projects.

**Contents:** [Install](#install) · [Skills](#the-skills) · [How I work](#how-i-work) · [The loop](#the-loop) · [Agents](#agents) · [Rules and what enforces them](#rules-and-what-enforces-them) · [Working efficiently](#working-efficiently) · [Lint](#lint-the-skills) · [Where the experts disagree](#where-the-experts-disagree) · [Sources](#sources)

## Install

**Claude Code on Linux, macOS or WSL2**

```bash
git clone https://github.com/AtomicPazz/AI_BrainFlow
mkdir -p ~/.claude/skills
cp -r AI_BrainFlow/skills/* ~/.claude/skills/
```

**Claude Code on Windows (PowerShell)**

```powershell
git clone https://github.com/AtomicPazz/AI_BrainFlow
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse -Force AI_BrainFlow\skills\* "$HOME\.claude\skills\"
```

To update, run `git pull` in the folder and copy again.

Claude decides when to load a skill, so it can miss. Type `/how-i-work` to load it yourself, or add this line to `~/.claude/CLAUDE.md`:

```markdown
Load the how-i-work skill before planning, building, fixing or reviewing code.
```

## The skills

| Skill | What it does |
| --- | --- |
| [how-i-work](skills/how-i-work/SKILL.md) | The main skill: communication, decisions, the build loop and code rules. It opens one of the guides below when a step needs it. |
| [lint-skills](skills/lint-skills/SKILL.md) | Checks every skill with a script, then does a judgment pass. |

| Guide | Covers |
| --- | --- |
| [Planning](skills/how-i-work/references/planning.md) | Interviewing, specs, tickets |
| [Building](skills/how-i-work/references/building.md) | Tests, slices, local models, experiments |
| [Debugging](skills/how-i-work/references/debugging.md) | Reproduce, shrink, find the cause, lock it down |
| [Reviewing](skills/how-i-work/references/reviewing.md) | Review order, findings, pull requests |
| [Orchestrating](skills/how-i-work/references/orchestrating.md) | Subagents, unattended runs, handoffs |
| [Guardrails](skills/how-i-work/references/guardrails.md) | Hooks, deny rules, CLAUDE.md, learning from mistakes |

## How I work

- I direct and decide. Claude plans, builds, verifies and reports.
- I often dictate, often from a phone. Claude turns that into a short brief, then does the work in the same reply.
- Results first, in bullets and short paragraphs.
- Questions come as pop-ups with a recommended answer.
- Claude looks up facts, tests what an experiment can settle, and goes ahead with reversible work. It asks me about scope, cost and product choices, and stops before anything hard to undo.
- I approve ticket lists, phase-gate demonstrations and hard-to-reverse decisions.

## The loop

| Step | What happens | Finished when |
| --- | --- | --- |
| 1. Frame | Goal, limits and the check that proves it | The check is something a command or person can run |
| 2. Ticket | Spec, acceptance tests, files in scope | A stranger could build from it |
| 3. Test | Written from the spec | It fails for the right reason |
| 4. Build | One thin slice through every layer | The whole requirement is covered by the smallest diff |
| 5. Prove | Run the check and use the real thing | The output is shown |
| 6. Review | A fresh reviewer sees the diff and ticket only | Every finding is fixed or answered |
| 7. Ship | One pull request per ticket | CI is green and the review is approved |
| 8. Learn | Repeated mistakes become checks | The check catches the original mistake |

Small changes need only steps 4 and 5. Sign-in, permissions, customer data, migrations and CI need all eight.

## Agents

- An orchestrator (Fable) plans, assigns and integrates. It writes no feature code.
- Builders (Opus) own one ticket each, in their own clone or worktree.
- The reviewer is read-only and never sees the builder's reasoning.
- At most three run at once, and two never edit the same files.
- "Tests pass" from an agent is a claim until the orchestrator reruns them.

## Rules and what enforces them

A written instruction can be skipped. A rule that cannot bend belongs in the strongest place that works: design, then types, then a lint, hook or deny rule, then a test, with prose last.

| Rule | Enforced by |
| --- | --- |
| Skills are well formed, linked and free of known secret formats | `lint_skills.py` in CI, in this repo |
| No explanatory comments in skill scripts | `lint_skills.py` in CI, in this repo |
| Agent cannot finish while checks fail | Stop hook ([starter](skills/how-i-work/references/guardrails.md#starter-settings)) |
| Agent cannot read `.env` or edit its own checks | Deny rules (same starter) |
| Nothing merges without review and green CI | GitHub branch protection, set per repo |
| Smallest diff, honest reporting, scope | Judgment, checked in review |

## Working efficiently

- Start a fresh session for each unrelated task.
- After two failed corrections, start over with a better prompt.
- After two fixes fail on the same idea, test the idea itself.
- Give every repo one check command, shared by the agent, the hook and CI.
- Keep CLAUDE.md short. Procedures go in skills, which load only when needed.
- Use medium effort for clear work and raise it for risky work.
- Before an unattended run, settle five things: what done means, how it checks itself, what it may touch, what stops it and who signs off.

## Lint the skills

```bash
python3 skills/lint-skills/scripts/lint_skills.py --strict skills
python3 -m unittest discover -s tests
```

The linter needs Python 3.10 or newer and no packages. It checks names, descriptions, links, length, unlinked guides, Windows-style paths, secrets, shouted words and code comments. The same two commands run on every push.

## Where the experts disagree

| Question | One view | Another view | What I do |
| --- | --- | --- | --- |
| How much to build? | Garry Tan: cover everything | Karpathy-inspired guidelines: the minimum | Cover the whole requirement with the smallest diff, and nothing beyond it |
| When to ask? | poteto: keep moving on reversible work | Matt Pocock: interview until nothing is assumed | Interview before the build, then keep moving. Stop for anything hard to undo |
| When to use subagents? | poteto: delegate most code work | Anthropic: they cost tokens and don't give a smarter answer | Up to three, for parallel tickets and independent review |
| Tests first? | Matt Pocock: one test at a time | My projects: tests come from the spec, not the code | Both: acceptance tests are agreed in the ticket, then written one slice at a time |
| Comments in code? | Common practice: explain why | poteto: strip them before review | None. Reasons live in commits and specs |

## Sources

Everything here is written in my own words. These are the places the ideas came from, read on 26 December 2026.

**Anthropic**

- [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices): short CLAUDE.md, a check to run, enforced rules, unattended runs
- [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices): size limits, descriptions, one-level references
- [Skills in Claude Code](https://code.claude.com/docs/en/skills) and [hooks](https://code.claude.com/docs/en/hooks): field and exit-code details
- claude.dev: [rethinking best practices](https://claude.dev/blog/rethinking-claude-code-best-practices/), [verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/), [code review](https://claude.dev/blog/solving-code-review-at-anthropic/), [Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/), [multi-agent teams](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/)

**Engineers**

- **Garry Tan**, [gstack](https://github.com/garrytan/gstack): the user decides, attack the premise, idempotent operations, honest gates, recovery before speed
- **Matt Pocock**, [skills](https://github.com/mattpocock/skills): interviewing in rounds, thin slices, feedback loop before theory, separate spec and standards reviews, writing for agents
- **Andrej Karpathy**, [autoresearch](https://github.com/karpathy/autoresearch): baseline first, one fixed metric, keep or discard, simplicity as a win. The [Karpathy-inspired guidelines](https://github.com/multica-ai/andrej-karpathy-skills) were written by others from his public comments
- **Lauren Tan (poteto)**, [pstack](https://github.com/cursor/plugins/tree/main/pstack): fix a mistake at the strongest level, proof over writeups, no comments, a personal mode skill
