# CLAUDE.md

Read [AGENTS.md](./AGENTS.md) first for the full repository architecture, commands, visual tokens, and security invariants.

## Critical Reminders
- **Build & Test**: Always rebuild `frontend/dist/` (`cd frontend; npm run build; cd ..`) after any frontend change, then verify `python -m unittest discover -s tests -v`. Restart `python app.py` if any `.py` file changed.
- **Sandbox Rule**: Never replace `/api/sandbox` + `/sandbox/{token}` iframe URLs with `blob:` or `srcdoc`. Keep `sandbox="allow-scripts allow-modals"` without `allow-same-origin`.
- **Two Paths**: Keep Locking (`/` / `/lock`), Unlocking (`/unlock` / `/extract`), and terminal `ren`/`mv` instructions aligned across UI and docs.
- **No Unchecked Claims**: Re-run build and unit tests after final edits before reporting results.
