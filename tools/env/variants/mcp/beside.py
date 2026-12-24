"""The MCP client of the pictures automation-mcp-*: calls of two tokens, some of them refused, and at last an UPDATE that waits
for the user's answer. It stops with the picture, so the UPDATE is never approved."""
import json, time, urllib.request

URL = 'http://127.0.0.1:51003/mcp'


class Client:
    def __init__(self, token):
        self.token, self.session, self.n = token, None, 0
        self.send('initialize', {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'docs', 'version': '1'}})
        self.send('notifications/initialized', None)

    def send(self, method, params):
        msg = {'jsonrpc': '2.0', 'method': method}
        if params is not None:
            self.n += 1
            msg.update(id=self.n, params=params)
        head = {'Authorization': 'Bearer ' + self.token, 'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream'}
        if self.session:
            head['Mcp-Session-Id'] = self.session
        with urllib.request.urlopen(urllib.request.Request(URL, json.dumps(msg).encode(), head), timeout=300) as r:
            self.session = r.headers.get('Mcp-Session-Id') or self.session
            r.read()

    def call(self, tool, **args):
        self.send('tools/call', {'name': tool, 'arguments': args})


for _ in range(100):
    try:
        code = Client('docs-claude-code'); break
    except OSError:
        time.sleep(0.2)
agent, shop = Client('docs-agent'), 'Shop (Postgres)'
start = time.time()
code.call('list_connections')
code.call('open_connection', connection=shop)
code.call('execute_read_query', connection=shop, sql='SELECT status, count(*) FROM orders GROUP BY status')
agent.call('open_connection', connection=shop)
agent.call('execute_read_query', connection=shop, sql='SELECT full_name, country FROM customers ORDER BY signed_up DESC LIMIT 10')
agent.call('execute_read_query', connection=shop, sql="SELECT nextval('invoice_seq')")
agent.call('execute_query', connection='Cache (Redis)', sql='DEL shop:config:currency')
time.sleep(max(0, 6 - (time.time() - start)))  # the workspace is open by then
code.call('execute_query', connection=shop, sql="UPDATE orders SET status = 'shipped' WHERE id = 42")
