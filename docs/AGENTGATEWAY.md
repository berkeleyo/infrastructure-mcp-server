# Local Agentgateway integration

This example connects the existing stdio server to
[Agentgateway](https://agentgateway.dev/docs/standalone/latest/integrations/mcp/servers/stdio/).
It is a local development demonstration, tested with Agentgateway 1.8.1 and the offline inventory.
It does not verify connectivity to cloud providers.

The gateway listens only on IPv4 loopback, requires a bearer key, enables MCP DNS-rebinding
protection, and disables its admin, readiness and metrics listeners. The MCP subprocess receives
only the specified configuration environment variable. Loopback and a shared bearer key are not
multi-user authorization: other local processes with the key can use the tools. HTTP is not encrypted;
do not expose this example remotely or use it for production without a separate security design.
The configured diagnostics can make outbound requests to allowlisted destinations.

## Run

Install this project as described in the README and install the
[Agentgateway binary](https://agentgateway.dev/docs/standalone/latest/documentation/setup/install/binary/).
From the repository root, in a private shell:

```sh
export INFRA_GATEWAY_KEY="$(openssl rand -hex 32)"
export INFRA_GATEWAY_KEY_HASH="$(python3 -c 'import hashlib, os; print(hashlib.sha256(os.environ["INFRA_GATEWAY_KEY"].encode()).hexdigest())')"
export INFRA_GATEWAY_SESSION_KEY="$(openssl rand -hex 32)"
export INFRA_GATEWAY_PORT=43851
export INFRA_MCP_COMMAND="$(pwd)/.venv/bin/infrastructure-mcp-server"
export INFRA_MCP_CONFIG="$(pwd)/examples/server.yaml"
agentgateway -f examples/agentgateway.yaml
```

Connect a local Streamable HTTP MCP client to `http://127.0.0.1:43851/mcp` with
`Authorization: Bearer <INFRA_GATEWAY_KEY>`. Do not put keys in source control or share logs or
shell environments containing them. Choose an unused port if necessary. Stop the gateway when
finished and clear the variables:

```sh
unset INFRA_GATEWAY_KEY INFRA_GATEWAY_KEY_HASH INFRA_GATEWAY_SESSION_KEY
unset INFRA_GATEWAY_PORT INFRA_MCP_COMMAND INFRA_MCP_CONFIG
```

## Verify

The optional test starts and stops its own gateway on an ephemeral loopback port using fresh test
keys. It checks rejection of missing and incorrect keys and an untrusted browser origin, MCP
initialization and tool discovery, and an offline health call. It makes no cloud calls.

```sh
AGENTGATEWAY_BINARY=/absolute/path/to/agentgateway \
  .venv/bin/python -m pytest -q -o addopts='' tests/test_agentgateway.py
```

The normal test suite skips this integration test unless `AGENTGATEWAY_BINARY` is set. The test
does not validate remote deployment, live provider access, or individual user identity.
