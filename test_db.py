from mcp_server import list_failures, ask_agent

print(list_failures("open")[:300])
print(ask_agent("Which failures are high severity?"))