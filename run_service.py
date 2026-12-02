"""Run workspace-mcp for one or more services while requesting one shared scope set.

Usage: run_service.py --tools <service> [workspace-mcp args...]

workspace-mcp normally asks Google only for the scopes of the services it loads.
All router backends share one token file per account, so a sign-in started from
one service would replace the token with a narrower one and break the others.
Keeping the enabled-tools scope list unset makes every backend request the same
full scope set (or the full read-only set with --read-only), while --tools still
limits which tools each backend exposes.
"""
import auth.scopes as scopes

scopes.set_enabled_tools = lambda enabled_tools: None

import main  # noqa: E402  (workspace-mcp entry module)

if __name__ == "__main__":
    main.main()
