# Building

## Before the first edit

- Read the ticket, the contract and the code you will touch.
- State the plan in one or two sentences, with the check for each step.
- If the ticket is wrong or incomplete, stop and say so.

## Tests

- Take expected values from the spec or a worked example. A test that recomputes the answer the way the code does can never fail.
- Test through the public interface, so a refactor leaves the test alone.
- Work one test, one slice at a time. Bulk tests written up front check imagined behavior.
- Include a case that must be refused.
- Prefer an end-to-end test for a user flow, a property test for parsers and calculations, and an old-versus-new comparison for a migration.
- Take a mock's behavior from a recorded response or the real contract.
- Run the tests for what changed as you go, and the full suite once at the end.

## Slices

- Commit each slice that passes its check. Put the reason in the commit message.
- Match the style already in the file.
- Remove what your change orphaned. Mention older dead code without deleting it.
- When a step will be repeated, write the script that does it, so a reviewer can rerun it.
- Use code for math, dates, lookups, permissions and money. Use a model for meaning and judgment.

## Local models

Use my local model through Ollama for AI features in personal projects unless the ticket says otherwise. Put it behind one provider interface, validate its output against a schema, and store the model name, prompt version and input hash with each result.

## Improving a number

For accuracy, speed or cost work, run experiments:

1. Fix the metric, the evaluation set and the time budget. The evaluation is read-only during the run.
2. Record the unchanged baseline first.
3. Change one thing, commit, measure and log the result.
4. Keep it if the number improves by more than run-to-run noise. Otherwise revert it.
5. Keep a simplification that holds the number steady.

Report each number with how it was measured, how many runs, and what caused the change. If you cannot explain it, say so.

**Finished when** every acceptance test passes and you have used the feature the way its user would.
