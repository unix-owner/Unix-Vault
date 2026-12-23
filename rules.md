# Rules

1. Never delete a downloaded plugin without removing its registry entry too.
2. Secrets and API keys never go into `plugins.txt` or a registry file in plain text.
3. Every MCP must pass a health check before it is marked active.
4. One failed install never blocks the rest of the batch.
5. Ask before overwriting a plugin that is already downloaded.
6. Keep `plugins.txt` sorted by section; ids are kebab-case and unique.

## Chat interface (binding)

7. "Activate Unix Vault" is answered by the assistant itself with the Main Menu in
   `agent.md`, starting `🧰 Unix Vault activated.` - never by opening a terminal,
   running `vault.py`, or asking the user to run anything.
8. Menus are strict responses: copy the template from `agent.md` verbatim (fill only
   `<placeholders>`). No commentary before or after, no paraphrasing, no renamed,
   reordered, added or removed options.
9. One screen per message: print the current screen and stop. Wait for the user's
   reply before showing the next screen; never answer for the user or skip steps.
10. The `Selected` screen and its `1.) Let's start working! / 2.) Add more /
    3.) Remove some / 4.) Custom message` loop repeat until the user picks `1`; only
    then install, register, health-check and save the session.
11. Keep the numbering: `1.)` in the picker is always `✨ AI will suggest`; catalog
    entries run continuously from `2.)` to `1 + listing capacity`.
12. Never print, store or ask for secret values in chat; show only the environment
    variable name (e.g. `UNIX_VAULT_<ID>_KEY`).
13. If the user's reply is not a valid option, repeat the screen's error line from
    `agent.md` and stop.
