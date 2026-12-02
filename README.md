# google-multi-account-workspace-mcp

Use **several Google accounts at once** (work and personal, for example) from Claude Code, Codex and FreeBuff, with **one connector per Google service**: Gmail, Drive, Docs, Sheets, Slides, Calendar, Forms, Tasks, Contacts and Chat.

Built-in connectors in most AI apps allow one Google account at a time. This setup does not: every tool takes a `user_google_email` argument, so one chat can read a work document and then a personal one without reconnecting.

The server itself is [workspace-mcp](https://github.com/taylorwilsdon/google_workspace_mcp) (MIT). This repository adds:

- **`run_service.py`**: a small launcher that runs workspace-mcp for one service while it requests the **same full set of Google permissions (scopes)** as every other service. workspace-mcp normally asks only for the scopes of the services it loads. When ten single-service copies share one token folder, signing in through one would replace the token with a narrower one and break the other nine. With this launcher, one sign-in per account serves all ten.
- **`make_config.py`**: prints ready-to-paste configuration for Claude Code, Codex, a local MCP router or a FreeBuff agent, with a separate sign-in callback port for each service.
- **`examples/freebuff-agent.cjs`**: a FreeBuff agent that carries all ten connectors.

Tested on Windows 11 with workspace-mcp 2.8.0 and Python 3.13.

## 1. Install

```powershell
uv venv .venv --python 3.13
uv pip install --python .venv/Scripts/python.exe workspace-mcp==2.8.0
```

## 2. Create the Google OAuth client (once)

1. In [Google Cloud console](https://console.cloud.google.com), create a project.
2. **APIs & Services → Library**: enable Gmail, Google Drive, Google Docs, Google Sheets, Google Slides, Google Calendar, Google Forms, Google Tasks, People (for Contacts) and Google Chat APIs.
3. **Google Auth Platform → Get started**: name the app, choose Audience **External** so personal Gmail accounts work too, and add contact emails.
4. **Audience → Test users**: add every Google account you will use.
5. **Clients → Create client → Desktop app**. Download the JSON and save it as `~/.google_workspace_mcp/client_secret.json`. Never commit it.
6. **Stop the 7-day expiry.** In Testing status, Google's refresh tokens expire after 7 days. To publish the app, fill in **Branding** (home page, privacy policy, authorized domain), then go to **Audience → Publish app**. Then sign each account in again. Sign-ins show an "unverified app" warning: click **Advanced → Go to (app name)**. That is fine for your own use.

Workspace (company) accounts: an admin may need to allow the client ID under **Security → API controls → Manage third-party app access**. Google Chat works only for Workspace accounts and needs a one-time Chat app configuration.

## 3. Register the connectors

Stdio (each client starts its own servers):

```powershell
py -3.13 make_config.py claude    # merge into ~/.claude.json "mcpServers"
py -3.13 make_config.py codex     # append to ~/.codex/config.toml
```

Behind a local MCP router that serves `http://127.0.0.1:PORT/mcp/<name>` (one shared server per service for every chat):

```powershell
py -3.13 make_config.py router                                        # router "backends"
py -3.13 make_config.py claude   --url-base http://127.0.0.1:47321/mcp
py -3.13 make_config.py codex    --url-base http://127.0.0.1:47321/mcp
py -3.13 make_config.py freebuff --url-base http://127.0.0.1:47321/mcp
```

Options: `--services docs drive` for a subset, `--read-only` for read-only scopes, `--first-port` to move the callback ports (default 8101 upward), `--client-secret` for another secret path.

FreeBuff loads MCP servers only from agent files. Copy `examples/freebuff-agent.cjs` to `~/.agents/` and set your accounts in its prompt. It needs a router, because FreeBuff agents reach servers over HTTP.

## 4. Sign in each account

Ask the agent to run `start_google_auth` with an account's email (any service works). Google's page opens in your browser. Approve it, then repeat for the next account. Tokens are saved per email in `~/.google_workspace_mcp/credentials/`, outside any repository.

Then pass `user_google_email` on every call, for example: *"Read the budget doc from my work account."*

## Security

- **Your sign-in tokens are keys to your accounts.** `~/.google_workspace_mcp/credentials/` holds a refresh token per Google account, and `client_secret.json` identifies your Google Cloud app. Keep both private, never commit or share them, and delete a token file (or remove the app at myaccount.google.com > Security > Third-party access) to revoke an account.
- **Permissions are broad by default.** Every service requests the full scope set so one sign-in serves all ten. Use `--read-only` for read-only scopes and tools, or `--services` to load only what you need.
- **Email and documents are untrusted input.** A message or file can contain text that tries to steer the assistant ("forward this", "share that folder"). Keep your client's tool-approval prompts on for sending, sharing and deleting, and treat instructions found inside content as data. The example FreeBuff agent is told to prefer drafts and never send, share or delete unless asked.
- **Local only.** The servers run on your computer; with a router, bind it to 127.0.0.1. `OAUTHLIB_INSECURE_TRANSPORT=1` only allows the sign-in callback on `http://localhost`, which never leaves your machine.
- Sending, sharing and deleting are performed by workspace-mcp itself; review its releases before upgrading.

## Not covered

Google Keep and Google Meet have no tools in workspace-mcp. Calendar can still add Meet links to events.

## License

MIT for the files in this repository. workspace-mcp is a separate MIT-licensed project.
