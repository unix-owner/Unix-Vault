# Rules

1. Never delete a downloaded plugin without removing its registry entry too.
2. Secrets and API keys never go into `plugins.txt` or a registry file in plain text.
3. Every MCP must pass a health check before it is marked active.
4. One failed install never blocks the rest of the batch.
5. Ask before overwriting a plugin that is already downloaded.
6. Keep `plugins.txt` sorted by section; ids are kebab-case and unique.

## Chat interface (binding - overrides every other style habit)

7. "Activate Unix Vault" (or its shorthand `AUV`, `open Unix Vault`, `/vault`) is answered by the assistant
   itself with screen S01 in `agent.md`, starting `🧰 Unix Vault activated.` - never by
   opening a terminal, running `vault.py`, or asking the user to run anything.
8. While the Vault is active, every reply is exactly ONE screen from `agent.md`: copy
   that template byte for byte (emoji, symbols, leading spaces, blank lines, option
   numbers) and fill only `<placeholders>`. No text, greeting, explanation or markdown
   (no code fences, bold or headings) before or after it. The Vault is chat text.
   Whitespace is content: runs of 2+ spaces (e.g. `⚙️  Settings`) must stay exactly as
   templated - never collapse, trim or re-indent them.
9. One screen per message: send it, stop, and wait. On the user's reply use only the
   Reply table of the screen you sent last. Never print two screens at once, never
   answer for the user and never skip steps.
10. The Selected screen and its `1.) Let's start working!  2.) Add more  3.) Remove some
    4.) Custom message` loop repeat until the user picks `1`; only then check for
    missing companion apps (S41 if any), install, prepare dependencies, register,
    health-check and save the session (S07 report).
11. Keep numbering literal: picker `1.)` is always `✨ AI will suggest`; catalog entries
    run continuously from `2.)`; picked entries show `✅` right before their number.
12. Invalid menu reply: send the same screen template again, one blank line, and that
    screen's `Error:` line. Invalid prompt reply: send the same prompt line again.
13. Never print, ask for, or store secrets in chat; show only the environment variable
    name (`UNIX_VAULT_<ID>_KEY`).
