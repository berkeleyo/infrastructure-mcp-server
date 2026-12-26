import asyncio
import json
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters


async def discover(config_file: str, profile: str) -> dict:
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "infrastructure_mcp.server"],
        env={"INFRA_MCP_CONFIG": config_file},
    )
    async with Client(params, mode="legacy", read_timeout_seconds=30) as client:
        response = await client.call_tool("discover_infrastructure", {"profile": profile})
    if response.is_error:
        raise RuntimeError(f"MCP tool returned an error: {response.content}")
    result = response.structured_content
    if not isinstance(result, dict) or result.get("ok") is not True:
        raise RuntimeError(f"MCP discovery failed: {result}")
    if not isinstance(result.get("data"), dict):
        raise RuntimeError("MCP discovery returned invalid data")
    return result["data"]


def main() -> None:
    try:
        query = json.load(sys.stdin)
        config_file = query["config_file"]
        profile = query["profile"]
        if not isinstance(config_file, str) or not Path(config_file).is_absolute():
            raise ValueError("config_file must be an absolute path")
        if not isinstance(profile, str) or not profile:
            raise ValueError("profile must be a non-empty string")
        inventory = asyncio.run(discover(config_file, profile))
    except (json.JSONDecodeError, KeyError, TypeError, ValueError, RuntimeError) as exc:
        print(f"Infrastructure discovery failed: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    print(json.dumps({"inventory": json.dumps(inventory)}))


if __name__ == "__main__":
    main()
