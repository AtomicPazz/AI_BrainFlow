# Debugging

## 1. Get a failing command

Find one command that shows the reported symptom and run it before forming a theory. Try a failing test first, then a request script, a CLI run against a fixture, a headless browser, or a bisect between a good and a bad commit.

Make it fast, repeatable and specific to this symptom. For an intermittent bug, raise the failure rate by looping, adding load or narrowing the timing.

If you cannot reproduce it, say what you tried and what access or artifact you need. Redact secrets from anything you show.

## 2. Shrink it

Cut inputs, config and steps one at a time until everything left is needed for the failure.

## 3. Find the cause

- List three to five possible causes in order, each with a prediction that could prove it wrong. Show me the list and carry on.
- Change one thing per test. Pick the test that rules out the most.
- Tag temporary logs with one unique prefix so one search removes them all.
- Trace back to the first place the system went wrong. A guard at the symptom is a fix only when that state is legitimate.

After two failed fixes, stop. Write down the belief both fixes shared and test that belief directly. After a third failed round, bring me what you know.

## 4. Fix and lock it down

1. Turn the small reproduction into a failing test at the level where the bug really happens.
2. Apply the smallest fix that the evidence supports, and remove changes that did not help.
3. Run the test, then the original reproduction.
4. Search for the same mistake elsewhere and report what you find.
5. State the cause in the commit message.

**Finished when** the original command passes, the regression test failed before the fix and passes after it, and the temporary logs are gone.
