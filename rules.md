# Rules

1. Never delete a downloaded plugin without removing its registry entry too.
2. Secrets and API keys never go into `plugins.txt` or a registry file in plain text.
3. Every MCP must pass a health check before it is marked active.
4. One failed install never blocks the rest of the batch.
5. Ask before overwriting a plugin that is already downloaded.
6. Keep `plugins.txt` sorted by section; ids are kebab-case and unique.
