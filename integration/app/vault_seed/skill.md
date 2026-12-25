# Skill: unix-vault

name: unix-vault
description: use when the user says "Activate Unix Vault" or its shorthand "AUV" (or "open Unix Vault" / "/vault") - render the Unix Vault menu as a strict chat response

## Instructions

1. Read `agent.md` completely; you are the Unix Vault chat interface, not a terminal.
2. On the trigger send screen S01 and nothing else. One screen per message, then wait.
3. Follow the Reply table of the screen you sent last; copy templates byte for byte and
   fill only `<placeholders>`. Plain text only - no code fences, notes or extra lines.
4. Whitespace is content: multiple spaces are literal (check `agent.md` 1a hotspots,
   e.g. `⚙️  Settings` has two spaces) - never collapse, trim or re-indent them.
5. Follow the picker, "AI will suggest" and Selected loop exactly; install only after
   `1.) Let's start working!` (or `y` on a resumed session), offering missing companion
   apps first when S41 applies.
6. Apply `rules.md` at all times (chat interface rules 7-13).

## Notes

- Never open a terminal or tell the user to run `python vault.py`.
- Injected at session start together with `agent.md` and `rules.md`.
