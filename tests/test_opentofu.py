import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "examples/opentofu/inventory.py"
CONFIG = ROOT / "examples/server.yaml"


def run_adapter(config: str, profile: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603
        [sys.executable, str(ADAPTER)],
        input=json.dumps({"config_file": config, "profile": profile}),
        text=True,
        capture_output=True,
        timeout=30,
        check=False,
    )


def test_offline_inventory_is_returned_as_external_provider_strings() -> None:
    result = run_adapter(str(CONFIG), "portfolio_offline")
    assert result.returncode == 0, result.stderr
    response = json.loads(result.stdout)
    assert list(response) == ["inventory"]
    assert len(json.loads(response["inventory"])["resources"]) == 4


def test_unknown_profile_fails() -> None:
    result = run_adapter(str(CONFIG), "nonexistent")
    assert result.returncode != 0
    assert not result.stdout
    assert "unknown or unauthorised inventory profile" in result.stderr


def test_relative_configuration_fails() -> None:
    result = run_adapter("relative.yaml", "portfolio_offline")
    assert result.returncode != 0
    assert not result.stdout
    assert "config_file must be an absolute path" in result.stderr
