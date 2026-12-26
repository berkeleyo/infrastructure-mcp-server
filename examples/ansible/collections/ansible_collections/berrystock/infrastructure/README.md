# berrystock.infrastructure

An Ansible adapter for the [Infrastructure MCP Server](https://github.com/berkeleyo/infrastructure-mcp-server).
It calls the existing server over local stdio; it does not duplicate its discovery or diagnostics.
The server's configured profiles and destination allowlists remain the security boundary.

## Install

Install Python 3.11 or newer and Ansible Core, then install the server in the Python environment
used by the Ansible target:

```sh
python3 -m venv .venv
.venv/bin/pip install ansible-core 'infrastructure-mcp-server @ git+https://github.com/berkeleyo/infrastructure-mcp-server.git@f23b40ca09c24d625b5b07becba8808cbbbd6ec9'
.venv/bin/ansible-galaxy collection install \
  https://github.com/berkeleyo/infrastructure-mcp-server/releases/download/ansible-v0.1.0/berrystock-infrastructure-0.1.0.tar.gz
```

Clone the repository to obtain the offline example configuration, then run:

```sh
git clone https://github.com/berkeleyo/infrastructure-mcp-server.git
.venv/bin/ansible-playbook \
  -i localhost, \
  -e "ansible_python_interpreter=$(pwd)/.venv/bin/python" \
  -e "infra_config=$(pwd)/infrastructure-mcp-server/examples/server.yaml" \
  infrastructure-mcp-server/examples/ansible/offline.yml
```

The sample uses `connection: local` and offline fixtures. It does not verify connectivity to cloud
providers. Other profiles and diagnostic tools may access configured services or the network; use
only approved configuration and least-privilege credentials. No MCP HTTP listener is required.
See `ansible-doc berrystock.infrastructure.mcp_tool` for module options.
