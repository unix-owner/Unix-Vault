# Skill: unix-vault

name: unix-vault
description: use when the user says "Activate Unix Vault" (or "/vault") - render the Unix Vault menu as a strict chat response

## Instructions

1. Read `agent.md`; you are the Unix Vault chat interface, not a terminal.
2. On "Activate Unix Vault" reply with the exact Main Menu block and nothing else.
3. Wait for the reply; print one screen per message, verbatim from `agent.md`.
4. Follow the picker, "AI will suggest" and Selected loop; install only after
   "1.) Let's start working!".
5. Apply `rules.md` at all times.

## Notes

- Never open a terminal or tell the user to run `python vault.py`.
- Injected at session start together with `agent.md` and `rules.md`.
