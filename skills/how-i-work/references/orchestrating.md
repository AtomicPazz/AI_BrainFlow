# Orchestrating

## When to use subagents

Use them for independent work in parallel, for long output that would crowd the main session, and for a review by someone who did not write the code. Otherwise do the work in the main session, because each subagent costs tokens and starts without context.

## Roles

| Role | Model | Rule |
| --- | --- | --- |
| Orchestrator | Fable | Plans, assigns, integrates and checks gates. Writes no feature code. |
| Builder | Opus | Owns one ticket in its own clone or worktree. |
| Reviewer | Opus | Read-only. Gets the diff and the ticket. |
| Simple lookup | Haiku | Returns a short summary. |

- Run at most three at once.
- Two agents never edit the same files. Split the files before considering a lock or a queue.
- Settle the shared contract first, then build against it in parallel.

## Brief

Give each agent the goal, the ticket path, the files in scope, the contract, the check to pass and what to hand back. Point to files instead of pasting them. Start a fresh agent for each new ticket.

A returned "tests pass" is a claim. Read the diff and rerun the check before accepting it.

## Long or unattended runs

Settle five things before starting:

1. What done looks like, as a condition a command can check
2. How it checks its own work
3. What it may touch
4. What stops it: turns, time or usage
5. Where the result goes and who signs off

Commit after each verified step. Work around reversible problems, and stop for anything in the hard-to-undo row of the decision table.

## Status and handoff

Give me a short status at every hand-back: done, in progress, blocked, needs my decision. Report usage at each gate.

To hand work to a new session, write the time, branch, last passing check, decisions made, dead ends and next step. Link to tickets and specs instead of repeating them. The next session verifies the state before trusting it.

## Keeping a session cheap

- Start fresh between unrelated tasks.
- After two failed corrections, start over with a better prompt.
- Print only the lines you need from long output.
- Use medium effort for clear work. Raise it for security, migrations and bugs in unfamiliar code.
