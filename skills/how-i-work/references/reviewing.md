# Reviewing

## Before asking for review

- Read your own diff and remove anything the ticket did not ask for.
- Find what the change could break outside the diff: stored data, API responses, other readers of the same field, timing. Name the one fact that makes the change safe and prove it by running something.

## Review in this order

Use a fresh session or a read-only reviewer that gets the diff and the ticket.

1. **Spec.** Is anything missing, wrong or extra?
2. **Security.** Are identity, role and tenant checked on the server for every new path? Look at input handling, uploads, injection, and secrets in code or logs.
3. **Data.** Are important writes audited? Does the migration work on real data, and can it be recovered?
4. **Gates.** Was a test skipped, a threshold loosened, a snapshot regenerated or a warning silenced? Each one needs my decision.
5. **Tests.** Would they fail if the behavior broke?
6. **Standards.** Does it follow the repo's written rules? Skip what tooling already checks.
7. **Accessibility**, for interface changes: labels, contrast, keyboard path.

Report spec and standards separately, because a change can pass one and fail the other.

## Findings

Each finding has a file and line, a concrete scenario that triggers it, and the smallest fix. Rank it **Important**, **Nit** or **Pre-existing**. Confirm each one against the code before posting it. No findings is a valid result.

End with approve, approve with changes, or block. Fix or answer every finding. After three rounds, question the approach instead of starting a fourth.

## Pull request

- **Why:** the problem and the ticket
- **What changed:** the smallest view that makes it clear
- **Evidence:** commands with output, or before and after screenshots
- **Risk:** what breaks if this is wrong, and whether it can be undone
- **Not verified:** what you did not run

An approval covers one commit. New commits need the checks and review again. An agent's approval never counts as mine.

I personally approve ticket lists, demonstrations at each phase gate and decisions that are hard to reverse.
