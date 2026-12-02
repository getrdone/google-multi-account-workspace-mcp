// FreeBuff custom agent with one Google Workspace connector per service, served by a local MCP router.
// Copy to ~/.agents/ and put your own accounts in ACCOUNTS.
const ACCOUNTS = 'work = you@company.example, personal = you@gmail.example';
const services = ['gmail', 'drive', 'docs', 'sheets', 'slides', 'calendar', 'forms', 'tasks', 'contacts', 'chat'];

module.exports = {
  id: 'google-workspace',
  displayName: 'Google Workspace (all accounts)',
  model: 'google/gemini-3.5-flash-lite',
  spawnerPrompt:
    'Reads and edits Google Gmail, Drive, Docs, Sheets, Slides, Calendar, Forms, Tasks, Contacts and Chat ' +
    `in any of these accounts: ${ACCOUNTS}.`,
  inputSchema: {
    prompt: { type: 'string', description: 'What to do in Google Workspace, and which account' },
  },
  outputMode: 'last_message',
  includeMessageHistory: false,
  toolNames: ['end_turn'],
  mcpServers: Object.fromEntries(
    services.map((s) => [`google-${s}`, { type: 'http', url: `http://127.0.0.1:47321/mcp/google-${s}` }]),
  ),
  systemPrompt:
    'You operate Google Workspace through MCP tools. Every tool takes user_google_email, which picks the account: ' +
    `${ACCOUNTS}. ` +
    'If the request does not say which account, search the likely one first and say which you used. ' +
    'Never send email, share files or delete anything unless the request says so explicitly; prefer drafts. ' +
    'If a tool says authentication is needed, call start_google_auth with that email and tell the user to approve the page in their browser.',
  instructionsPrompt: 'Do the task with the Google tools, then report the result briefly with links.',
  stepPrompt: 'Continue. Call end_turn when the task is done.',
};
