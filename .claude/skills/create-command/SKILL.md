---
name: create-command
description: Add a brand-new slash command under `.claude/commands/<name>.md` based on the user's exact request — minimal wording, no inference, no scope creep. If a command with overlapping purpose already exists, stop and redirect to `update-command`. Use when the user asks to add, introduce, or define a new slash command under `.claude/commands/` (typical phrasing — "add a command", "create a slash command", "new /<name> command for ...").
---

# create-command

## Purpose

Create a single new slash command file under [`.claude/commands/`](../../../.claude/commands/) that does not already exist. Refuse overlapping additions — those belong to `update-command`.

## Required Input

- The exact command purpose the user wants, in their own words.
- A command name (kebab-case, no leading slash, no extension). If missing → derive the shortest accurate name from the user's purpose and confirm it back in one line before writing.
- The expected argument (if any) the command accepts.

If the purpose is too vague to compress without losing meaning → ask one focused question, then stop.

## Procedure

### Step 1 — Confirm the command is new
- List every file under [`.claude/commands/`](../../../.claude/commands/).
- Read each file's front-matter `description` and the `# /<name>` heading.
- If any existing command's purpose overlaps with the requested one → STOP. Tell the user to run `update-command` instead. Do not proceed.

### Step 2 — Confirm the command name and path
- Path: [`.claude/commands/<name>.md`](../../../.claude/commands/) — kebab-case `<name>`, exactly one file, no subdirectories.
- If the name collides with an existing file → ask, do not pick.

### Step 3 — Write the command file
Use this exact structure, in this order, with the fewest words that convey the command. Match the tone and bullet style of neighbouring commands (e.g. [`.claude/commands/connect-branch.md`](../../../.claude/commands/connect-branch.md:1)).

```
---
description: <one sentence — what the command does and its safety stance>
---

# /<name>

Argument: <one sentence — what the argument is and a literal example>. Omit this line if the command takes no argument.

## Procedure

1. <numbered, imperative steps — each step is one focused action>

## Hard Prohibitions

- <bullets — what the command must NEVER do, especially destructive operations>
```

- Write generically — never bind the command to a specific feature name, service, or project. Use placeholders (e.g. `<feature_name>`, `<name>`) and general phrasing so it stays reusable when `.claude/` is copied to another project.
- No examples, no rationale, no preamble — unless the user explicitly asked for them.
- Do NOT add sections the user didn't request.

### Step 4 — Create in one pass
- Create exactly one file: [`.claude/commands/<name>.md`](../../../.claude/commands/).
- Do NOT create supporting files (scripts, references, READMEs) unless the user explicitly asked for them.

### Step 5 — Report
Reply in chat with: the new file path, the command name (with leading slash), and the `description` line verbatim. Nothing else.

## Hard Prohibitions

- Do NOT proceed if an overlapping command was found in Step 1 — redirect to `update-command`.
- Do NOT create supporting files alongside the command file unless the user explicitly asked for them.
- Do NOT add sections beyond the structure in Step 3.
- Do NOT extend the command's behavior to cover cases the user didn't mention.
- Do NOT add explanations or rationale into the command itself.
- Do NOT hard-code a specific feature name or project-specific identifier — keep the command general and portable across projects.
- Do NOT include destructive defaults (force flags, mutating remotes, deletes) unless the user explicitly asked for them.
- Do NOT touch any file outside [`.claude/commands/`](../../../.claude/commands/).
- Do NOT delete, rewrite, or reorganize (move between sections, open new sections, or open new files) existing content as part of the new addition unless the user explicitly approved it.

## When to Ask Instead of Acting

- The command name is ambiguous or collides with an existing file.
- The requested purpose overlaps with an existing command in a non-trivial way.
- The user's wording is too vague to compress into a one-sentence `description`.
- The argument contract is unclear (optional vs. required, format, multiplicity).
- The requested purpose would make the command too large or mix unrelated responsibilities — propose splitting into multiple commands and stop.

Ask one focused question, then stop.
