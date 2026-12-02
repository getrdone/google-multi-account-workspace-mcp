"""Print client configuration for one workspace-mcp server per Google service.

Usage:
  make_config.py FORMAT [--root DIR] [--python EXE] [--url-base URL] [--first-port N]
                        [--client-secret PATH] [--services gmail drive ...] [--read-only]

FORMAT:
  claude    Claude Code "mcpServers" JSON (stdio, or HTTP with --url-base)
  codex     Codex config.toml tables (stdio, or HTTP with --url-base)
  router    "backends" JSON for a local MCP router that speaks stdio to each server
  freebuff  FreeBuff agent "mcpServers" JSON (needs --url-base)

Every server runs run_service.py with --tools <service>, its own OAuth callback port,
and the same client secret, so one sign-in per Google account serves all of them.
"""
import argparse
import json
from pathlib import Path

SERVICES = ['gmail', 'drive', 'docs', 'sheets', 'slides', 'calendar', 'forms', 'tasks', 'contacts', 'chat']
HERE = Path(__file__).resolve().parent


def servers(args):
    python = args.python or str(HERE / '.venv' / 'Scripts' / 'python.exe')
    for i, service in enumerate(args.services):
        command = [python, '-X', 'utf8', str(Path(args.root) / 'run_service.py'), '--tools', service]
        if args.read_only:
            command.append('--read-only')
        env = {
            'PYTHONUTF8': '1',
            'WORKSPACE_MCP_TRANSPORT': 'stdio',
            'WORKSPACE_MCP_PORT': str(args.first_port + i),
            'GOOGLE_CLIENT_SECRET_PATH': args.client_secret,
            'OAUTHLIB_INSECURE_TRANSPORT': '1',  # the sign-in callback is plain http://localhost
        }
        url = f'{args.url_base.rstrip("/")}/google-{service}' if args.url_base else None
        yield f'google-{service}', service, command, env, url


def toml_value(value):
    if isinstance(value, list):
        return '[' + ', '.join(toml_value(v) for v in value) + ']'
    if isinstance(value, dict):
        return '{ ' + ', '.join(f'{k} = {toml_value(v)}' for k, v in value.items()) + ' }'
    return json.dumps(value)


def render(args):
    items = list(servers(args))
    if args.format == 'claude':
        return json.dumps({'mcpServers': {
            name: {'type': 'http', 'url': url} if url else {'type': 'stdio', 'command': cmd[0], 'args': cmd[1:], 'env': env}
            for name, _, cmd, env, url in items}}, indent=2)
    if args.format == 'codex':
        blocks = []
        for name, _, cmd, env, url in items:
            body = {'url': url} if url else {'command': cmd[0], 'args': cmd[1:], 'env': env}
            body['tool_timeout_sec'] = 600.0
            blocks.append(f'[mcp_servers.{name.replace("-", "_")}]\n' + '\n'.join(f'{k} = {toml_value(v)}' for k, v in body.items()))
        return '\n\n'.join(blocks)
    if args.format == 'router':
        return json.dumps({'backends': {
            name: {'label': f'Google {svc.title()}', 'command': cmd, 'env': env, 'idle_stop_minutes': 20, 'call_timeout': 600}
            for name, svc, cmd, env, url in items}}, indent=1)
    if not args.url_base:
        raise SystemExit('freebuff needs --url-base: FreeBuff agents reach servers over HTTP.')
    return json.dumps({'mcpServers': {name: {'type': 'http', 'url': url} for name, _, _, _, url in items}}, indent=2)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('format', choices=['claude', 'codex', 'router', 'freebuff'])
    parser.add_argument('--root', default=str(HERE), help='folder that holds run_service.py')
    parser.add_argument('--python', help='Python that has workspace-mcp installed (default: .venv beside this file)')
    parser.add_argument('--url-base', help='router address, e.g. http://127.0.0.1:47321/mcp; omit for stdio')
    parser.add_argument('--first-port', type=int, default=8101, help='OAuth callback port of the first service')
    parser.add_argument('--client-secret', default=str(Path.home() / '.google_workspace_mcp' / 'client_secret.json'))
    parser.add_argument('--services', nargs='+', default=SERVICES, choices=SERVICES)
    parser.add_argument('--read-only', action='store_true', help='request read-only scopes and hide write tools')
    print(render(parser.parse_args(argv)))


if __name__ == '__main__':
    main()
