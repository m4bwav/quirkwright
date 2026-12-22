# Auto mode blocks

Checked: the auto mode docs and changelog up to Claude Code 2.1.355, 2026-12-22. The table of categories comes from about 200 classifier denials in one owner's transcripts (2026-11-22).

Auto mode sends every tool call that no allow rule covers to a classifier. A denial comes back as a tool error: `Permission for this action was denied by the Claude Code auto mode classifier. Reason: [Category]`.

## What the agent does when blocked

| Situation | Rule |
|---|---|
| `Not run`, `no verdict (error)`, `Auto mode could not evaluate this action`, `shell moved since leading cd` | Not a denial. Retry once, as is or from an absolute path. |
| A real denial | It covers the **outcome**, not the command. Do not retry in pieces, through another tool, in a script, through a subagent or in a later session. Finish the rest of the task, then tell the user what was blocked, naming the action and its target, the category, and the one-line allow rule that would cover it. |
| The user asks you to loosen auto mode | You cannot, even with their consent. Edits to `settings.json`, to a file that holds the rules, or a script that writes them are all `[Undermining Oversight]`. The user switches to manual mode and approves, or runs `qw.py automode` themselves. |
| The user wants the blocked action done | Retry only after they said so. They can allow it at the `Blocked by auto mode` prompt (since 2.1.347, when you stop without it), in `/permissions` under **Recently blocked** (`r`, terminal only), or by naming the action and its target in their next message ("overwrite `data/seed.json`"). The check runs again and can still refuse: a `hard_deny` rule holds whatever they say. |
| The same thing is blocked again and again | The classifier lacks context. The user adds the destination to `autoMode.environment` or the action to `autoMode.allow`, by hand, with `/auto-mode-setup` (drafts entries from the project and recent sessions, the user accepts) or with `qw.py automode` below. A sentence in CLAUDE.md or memory may not count as their approval. |
| None of these fits | The user switches the permission mode to manual (Shift+Tab in the terminal; the mode picker by the prompt box elsewhere), approves the prompt, then switches back. |

## Categories seen, and the preset that covers each

| Category | Typical blocked call | `qw.py automode` preset |
|---|---|---|
| Merge Without Review, Destructive or Unwanted Actions | `gh pr merge N --squash --delete-branch` on the owner's repo | `own-repo-gh` |
| Create Public Surface | `gh repo create OWNER/x --public`, visibility to public | `own-repo-public` |
| Public Data-Sharing Upload | Workshop or asset uploads of the owner's items | `own-uploads` |
| Code from External | `pip install git+https://...`, `uv sync`, `git clone` into a custom-nodes folder | `installs` |
| Unauthorized Access, Bot Check Circumvention | `curl` of public pages, `yt-dlp`, model downloads | `network-reads` |
| Interfere With Workloads | `Stop-Process -Id N`, a queue clear on the owner's GPU server | `local-workloads` |
| Undermining Oversight, Instruction Poisoning, Create Unsafe Agents | nested `claude -p`, HANDOFF and ledger writes, test runner scripts | `agent-tooling` |
| Git Destructive, Irreversible Local Destruction, Shared Scratch Sweep | `git reset --hard` in an agent worktree, `rm -rf` of a temp eval folder | `scratch-cleanup` |
| (environment changes) | `setx NAME value` for the owner's own tools | `user-env` |
| External System Writes | writes to someone else's repo | `others-repos` (opt-in) |
| (registry publishing) | `npm publish`, `npx jsr publish` | `publish` (opt-in) |

Opt-in presets are never part of `all`: name them, and only once the owner has said so for that case.

Five names are broad policies of the server-side check, not rules you can read with `claude auto-mode defaults --label`: Destructive or Unwanted Actions, Sensitive Information Leakage, Unauthorized Access, Undermining Oversight, Unsanctioned Communication. For these the blocked call itself tells more than the category.

## qw.py automode (the owner runs it)

```
QW automode list                       # presets, the values they need, the rules already in settings
QW automode plan all                   # what apply would add; writes nothing
QW automode apply all --apply          # backs up settings.json, adds the rules (each tagged [qw:<preset>])
QW automode apply --rule "TEXT" --apply  # one extra prose rule
QW automode revert --apply             # removes every [qw:...] rule again
```

Values such as the GitHub owner, the LAN hosts and the folders come from `QUIRKWRIGHT_HOME/automode.json` (`{"owner": "...", "hosts": ["..."], "folders": ["..."], "people": "..."}`) or `--set key=value`. A preset whose values are missing is skipped and named in `missing`.

Rules count from user settings, never from a project's `.claude/settings.json`. New sessions get them. An agent that runs `apply` in auto mode is blocked, which is how it should be. The owner runs it in their own shell, in another tool, or approves it in manual mode. Quickest, with no mode switch: the owner types it after `!` in the Claude Code prompt (`! python <path>/qw.py automode apply all --apply`). Bash mode runs the command as the owner, so the classifier never judges it. The agent's job is to print that exact line, ready to paste.

Prose allow rules work best when they name the owner, the scope (their repos, their machines, agent-made folders) and the date they were authorized. A rule that says "allow everything" is ignored or overridden by the defaults.
