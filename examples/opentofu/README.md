# OpenTofu inventory data source

This module uses the external provider and the existing Infrastructure MCP Server over local
stdio to read an authorized discovery profile. It does not create infrastructure or expose an
HTTP endpoint. The bundled demo uses offline fixture inventory, not live cloud resources.

## Run the offline example

Install OpenTofu, Git and Python 3.11 or newer. From a clone of this repository:

```sh
python3 -m venv .venv
.venv/bin/pip install 'infrastructure-mcp-server @ git+https://github.com/berkeleyo/infrastructure-mcp-server.git@f23b40ca09c24d625b5b07becba8808cbbbd6ec9'
cd examples/opentofu/demo
tofu init
tofu plan -var "python=$(pwd)/../../../.venv/bin/python"
```

The expected `fixture_resource_count` is four. The external provider is downloaded during
initialization; the demo requires no cloud credentials or paid resources. OpenTofu invokes the
local Python program during refresh and planning, so Python and the server must be available
where OpenTofu runs.

For another configuration, use the module in `examples/opentofu` and pass an absolute
`config_file`, an authorized `profile`, and the `python` executable. Live profiles may make
network requests and require least-privilege credentials. Review the server's profile and
destination allowlists before use.

To consume the module directly from Git:

```hcl
module "infrastructure" {
  source = "git::https://github.com/berkeleyo/infrastructure-mcp-server.git//examples/opentofu?ref=main"

  python      = "/absolute/path/to/venv/bin/python"
  config_file = "/absolute/path/to/server.yaml"
  profile     = "portfolio_offline"
}
```

Pin `ref` to a reviewed commit in production. This Git source is not an OpenTofu Registry
listing.

**State privacy:** inventory can contain sensitive infrastructure details. OpenTofu's
`sensitive` marking hides the module output in normal CLI displays but does not encrypt state or
plan files. Secure those files and any backend; the example does not configure a remote backend.
The external provider is an integration escape hatch rather than a first-class provider, and
its local runtime dependency makes it unsuitable for environments without that runtime.
