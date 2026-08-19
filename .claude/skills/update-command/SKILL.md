---
name: update-command
description: Modify an existing slash command under `.claude/commands/<name>.md` based on the user's exact request — minimal wording, no inference, no scope creep. Updates every existing mention of the subject inside the command for consistency. Use when the user asks to change, tighten, relax, rephrase, extend, or remove behavior of an existing slash command under `.claude/commands/` (typical phrasing — "update the command", "change the /<name> command", "the command should now ...").
---

# update-command

## Purpose

Apply a command change requested by the user to a single existing command file under [`.claude/commands/`](../../../.claude/commands/), updating every mention of the subject inside that file (description, argument line, procedure steps, prohibitions) so the command stays internally consistent.

If the targeted command does not exist → STOP and tell the user to run `create-command` instead. This skill does not create new commands.

## Required Input

- The target command name (with or without leading slash). If missing or ambiguous → list all files under [`.claude/commands/`](../../../.claude/commands/) and ask, do not pick.
- The change the user wants, in their own words. Example: "the /connect-branch command must also report a final summary row count".

If the wording is too vague to compress without losing meaning → ask one focused question, then stop.

## Procedure

### Step 1 — Locate the target command
- Confirm exactly one [`.claude/commands/<name>.md`](../../../.claude/commands/) matches.
- If no match → STOP and redirect to `create-command`.
- If multiple plausible matches → ask, do not pick.

### Step 2 — Find every existing mention
- Read the target command file in full.
- List every section/line that mentions the subject of the change (front-matter `description`, argument line, procedure step, prohibition).

### Step 3 — Decide scope of edits
- For every hit that contradicts or overlaps with the requested change → it MUST be updated for consistency.
- If the subject is absent and the user wants it added → add it in the single most relevant section.
- If two sections seem equally relevant → ask, do not pick.

### Step 4 — Write each addition/modification
- Use the **fewest words** that convey the change.
- Match the bullet style, indentation, and numbering of neighbouring content.
- Keep the front-matter `description` line format intact. Update it only if the user's change affects the command's purpose or safety stance.
- Write generically — never bind the command to a specific feature name, service, or project. Use placeholders (e.g. `<feature_name>`, `<name>`) and general phrasing so it stays reusable when `.claude/` is copied to another project.
- No examples, no rationale, no preamble — unless the user explicitly asked for them.

### Step 5 — Apply in one pass
- Apply all edits to the single target command file together.
- Touch ONLY the lines that mention the subject — do not "harmonize" unrelated sections.
- Do NOT touch any other command.

### Step 6 — Report
Reply in chat with: the file changed, every section touched, and each new/modified bullet verbatim. Nothing else.

## Hard Prohibitions

- Do NOT create a new command — redirect to `create-command`.
- Do NOT modify any command other than the one named by the user.
- Do NOT extend the change to cover cases the user didn't mention.
- Do NOT add corollaries, exceptions, or "while we're at it" edits.
- Do NOT rephrase unrelated sections.
- Do NOT add explanations or rationale into the command itself.
- Do NOT hard-code a specific feature name or project-specific identifier — keep the command general and portable across projects.
- Do NOT introduce destructive defaults (force flags, mutating remotes, deletes) unless the user explicitly asked for them.
- Do NOT delete, rewrite, or reorganize (move between sections, open new sections, or open new files) content unrelated to the requested change unless the user explicitly approved it.

## When to Ask Instead of Acting

- The target command name is missing or matches more than one file.
- The change contradicts an existing prohibition or procedure step in the same command.
- The target section inside the command is ambiguous.
- The wording the user gave is too vague to compress without losing meaning.
- The requested change would make the command too large or mix unrelated responsibilities — propose a reorganization (move between sections, new section, or splitting into a new command) and stop.

Ask one focused question, then stop.
