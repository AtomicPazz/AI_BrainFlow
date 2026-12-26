# Guardrails

## Put each rule at the strongest level that works

1. **Design:** remove the wrong option, so there is one supported way.
2. **Types or schema:** make the bad state fail to compile or save.
3. **Lint, hook or deny rule:** block it, with an error that names the fix.
4. **Test:** fail when the behavior breaks.
5. **Written rule:** only for judgment calls.

Once a mistake has happened twice, move its rule up a level. Prove the new check catches the real past mistake, then delete the prose it replaced. Keep the enforced set small. A preference with exceptions stays as text.

## CLAUDE.md

Keep only what an agent cannot learn by reading the repo: exact check commands, decisions made elsewhere, misleading code and hard limits. Aim for under 200 lines. Move procedures into skills. Use plain sentences with reasons, because emphasis in capitals gets over-applied.

When a decision changes, update CLAUDE.md in the same pull request.

## One check command

Give every repo a `scripts/check.sh` that runs lint, type checks and fast tests. The agent, the commit hook and CI all run that same script.

## Starter settings

Save as `.claude/settings.json`:

```json
{
  "permissions": {
    "deny": [
      "Read(/.env)",
      "Read(/.env.local)",
      "Read(/secrets/**)",
      "Edit(/.claude/hooks/**)",
      "Edit(/.claude/settings*.json)",
      "Edit(/scripts/check.sh)",
      "Bash(git push --force *)",
      "Bash(git reset --hard *)"
    ]
  },
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "bash",
            "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/on-stop.sh"]
          }
        ]
      }
    ]
  }
}
```

Save as `.claude/hooks/on-stop.sh`:

```bash
#!/usr/bin/env bash
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
[ -f scripts/check.sh ] || exit 0
bash scripts/check.sh 1>&2 || exit 2
```

Exit code 2 sends the agent back to work with the output. Deny rules on Bash match the command's text, so a script can still get around them. Protect `main` on GitHub as well: pull request required, CI check required, no force-push.

## Learning from a session

At the end of a long task, list corrections I gave, commands you had to discover and checks you skipped. Keep a lesson if it will hold in six months and would change what an agent does. Propose where each belongs on the list above, and wait for my approval before editing a skill.
