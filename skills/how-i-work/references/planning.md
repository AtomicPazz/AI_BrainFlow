# Planning

## Shape the idea

1. Say the problem in plain sentences before any schema or code. If that is hard, the design is not ready.
2. Test the premise. Check the claim behind the request against something observable, such as a log, a profile or a real user's words.
3. Search for an existing answer: the runtime, the current dependencies, then well-known libraries.
4. Interview me about what is still open. Ask every question that can be answered now in one round, each with a recommended answer. Hold questions that depend on those answers for the next round.
5. Stop when no decision is left silently assumed.

For a new product idea, find the assumption that would kill it and test that first. Agree a dated, measurable stop condition before building.

## Write the spec

Cover these and nothing else:

- **Problem and outcome**, from the user's side
- **Decisions made**, each with its reason
- **Interface or contract** that builders will code against
- **Acceptance tests**, including what should fail
- **Out of scope**
- **Open questions** for me

Record hard-to-reverse decisions in `docs/decisions.md` as context, options, choice and consequence. I approve those before anyone builds on them.

## Split into tickets

- Each ticket is a thin slice that works end to end and can be demonstrated on its own.
- Size it to one fresh session.
- List its blockers, its files in scope and its acceptance tests.
- Do the riskiest slice first.
- For a wide rename or schema change: add the new form, migrate callers in batches that stay green, then delete the old form.

Start the build in a fresh session that reads the spec, so the planning conversation does not crowd it.

**Finished when** I have approved the ticket list and each ticket could be handed to someone who never saw this conversation.
