import hashlib
import json
import os
import secrets
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_agentgateway_offline_integration(tmp_path: Path) -> None:
    binary = os.environ.get("AGENTGATEWAY_BINARY")
    if not binary:
        pytest.skip("Set AGENTGATEWAY_BINARY to run the optional integration test")
    server = Path(sys.executable).parent / "infrastructure-mcp-server"
    assert server.is_file(), f"Install the project first: {server} not found"

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    key = secrets.token_hex(32)
    env = {
        "PATH": os.defpath,
        "INFRA_GATEWAY_KEY_HASH": hashlib.sha256(key.encode()).hexdigest(),
        "INFRA_GATEWAY_SESSION_KEY": secrets.token_hex(32),
        "INFRA_GATEWAY_PORT": str(port),
        "INFRA_MCP_COMMAND": str(server),
        "INFRA_MCP_CONFIG": str(ROOT / "examples/server.yaml"),
    }
    headers = {"Accept": "application/json, text/event-stream"}
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "offline-test", "version": "1"},
        },
    }
    log_path = tmp_path / "agentgateway.log"
    with log_path.open("w") as log:
        process = subprocess.Popen(  # noqa: S603
            [binary, "-f", str(ROOT / "examples/agentgateway.yaml")],
            cwd=ROOT,
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        try:
            with httpx.Client(
                base_url=f"http://127.0.0.1:{port}", headers=headers, trust_env=False, timeout=10
            ) as client:
                for _ in range(100):
                    if process.poll() is not None:
                        pytest.fail(f"agentgateway exited: {log_path.read_text()}")
                    try:
                        response = client.post("/mcp", json=request)
                        break
                    except httpx.ConnectError:
                        time.sleep(0.1)
                else:
                    pytest.fail(f"agentgateway did not start: {log_path.read_text()}")
                assert response.status_code == 401
                assert (
                    client.post(
                        "/mcp", json=request, headers={"Authorization": "Bearer wrong"}
                    ).status_code
                    == 401
                )

                client.headers["Authorization"] = f"Bearer {key}"
                assert (
                    client.post(
                        "/mcp", json=request, headers={"Origin": "https://untrusted.example"}
                    ).status_code
                    == 403
                )
                response = client.post("/mcp", json=request)
                assert response.status_code == 200
                session = response.headers.get("Mcp-Session-Id")
                if session:
                    client.headers["Mcp-Session-Id"] = session

                def result(response: httpx.Response) -> dict:
                    assert response.status_code == 200
                    text = response.text
                    if text.startswith(("event:", "data:")):
                        text = next(
                            line[5:].strip()
                            for line in text.splitlines()
                            if line.startswith("data:")
                        )
                    return json.loads(text)["result"]

                assert "serverInfo" in result(response)
                tools = result(
                    client.post("/mcp", json={"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
                )["tools"]
                assert "infrastructure_health" in {tool["name"] for tool in tools}
                health = result(
                    client.post(
                        "/mcp",
                        json={
                            "jsonrpc": "2.0",
                            "id": 3,
                            "method": "tools/call",
                            "params": {"name": "infrastructure_health", "arguments": {}},
                        },
                    )
                )
                profile = health["structuredContent"]["data"]["profiles"][0]
                assert profile["mode"] == "offline"
                assert profile["connectivity_verified"] is False
        finally:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
