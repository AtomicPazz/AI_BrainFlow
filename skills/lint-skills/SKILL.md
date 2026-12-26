---
name: lint-skills
description: Checks agent skills for broken frontmatter, weak triggers, bad links, excess length, leaked secrets and wording that agents over-apply, then fixes what it finds. Use when creating, editing, reviewing or publishing a SKILL.md, or when the user says "lint my skills".
---

# Lint skills

Needs Python 3.10 or newer and no packages.

1. Run the linter on the folder that holds the skills. The script sits beside this file:

   ```bash
   python scripts/lint_skills.py path/to/skills
   ```

2. Fix every error. Fix each warning or say why it stays. Rerun until it reports no errors.
3. Do the judgment pass below, which the script cannot do.
4. Report the final linter output and the wording you changed.

## Judgment pass

Read each skill once as an agent that has never seen the project:

- **Trigger.** The description says what the skill does and names the situations that should load it, in words the user would really say. Each situation appears once.
- **Earns its place.** Cut any sentence that would not change what a capable model does by default.
- **One home.** Each rule lives in one file. Merge repeats and settle contradictions.
- **Positive wording.** Say what to do. Keep a prohibition for a hard limit.
- **Clear finish.** Each procedure ends on something that can be checked.
- **Right level.** A rule that a script, type or hook could enforce moves out of prose.
- **Safe to publish.** In a public repo, look for employer details, client names, private project details and personal information.

For a new or heavily changed skill, try three real requests in a fresh session: two that should trigger it and one that should not. Compare the results with a session that lacks the skill.
