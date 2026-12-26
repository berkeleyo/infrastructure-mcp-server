#!/usr/bin/python

import asyncio
import sys
from pathlib import Path

from ansible.module_utils.basic import AnsibleModule

DOCUMENTATION = r"""
module: mcp_tool
short_description: Call the local Infrastructure MCP Server
description:
  - Calls an existing Infrastructure MCP Server tool over stdio.
  - The target Python environment must have the server and its dependencies installed.
options:
  config_file:
    description: Absolute path to the server configuration on the target.
    type: path
    required: true
  tool:
    description: Name of the MCP tool to call.
    type: str
    required: true
  arguments:
    description: Arguments passed to the selected MCP tool.
    type: dict
    default: {}
  timeout:
    description: Maximum time in seconds to wait for an MCP response.
    type: float
    default: 30
author:
  - berkeleyo
"""

EXAMPLES = r"""
- name: Inspect offline profile readiness
  berrystock.infrastructure.mcp_tool:
    config_file: /path/to/infrastructure-mcp-server/examples/server.yaml
    tool: infrastructure_health
  register: health

- name: Discover offline fixture inventory
  berrystock.infrastructure.mcp_tool:
    config_file: /path/to/infrastructure-mcp-server/examples/server.yaml
    tool: discover_infrastructure
    arguments:
      profile: portfolio_offline
"""

RETURN = r"""
result:
  description: Data returned by the Infrastructure MCP Server.
  returned: success
  type: dict
"""


def main() -> None:
    module = AnsibleModule(
        argument_spec={
            "config_file": {"type": "path", "required": True},
            "tool": {"type": "str", "required": True},
            "arguments": {"type": "dict", "default": {}},
            "timeout": {"type": "float", "default": 30},
        },
        supports_check_mode=True,
    )
    config = module.params["config_file"]
    timeout = module.params["timeout"]
    if not Path(config).is_absolute():
        module.fail_json(msg="config_file must be an absolute path")
    if timeout <= 0:
        module.fail_json(msg="timeout must be positive")

    try:
        from mcp import Client, StdioServerParameters
    except ImportError:
        module.fail_json(msg="Install infrastructure-mcp-server in the target Python environment")

    async def call_tool():
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "infrastructure_mcp.server"],
            env={"INFRA_MCP_CONFIG": config},
        )
        async with Client(params, mode="legacy", read_timeout_seconds=timeout) as client:
            return await client.call_tool(module.params["tool"], module.params["arguments"])

    response = asyncio.run(call_tool())
    if response.is_error:
        module.fail_json(
            msg="MCP tool returned an error",
            content=[item.model_dump(mode="json") for item in response.content],
        )
    result = response.structured_content
    if not isinstance(result, dict) or "ok" not in result:
        module.fail_json(msg="MCP tool returned an invalid structured result")
    if result["ok"] is not True:
        module.fail_json(msg="MCP tool failed", error=result.get("error"))
    module.exit_json(changed=False, result=result["data"])


if __name__ == "__main__":
    main()
