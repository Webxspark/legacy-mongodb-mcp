import json
import os
import subprocess
import sys
from importlib.metadata import distribution
from pathlib import Path


def test_distribution_exposes_uvx_console_command():
    dist = distribution("legacy-mongodb-mcp")
    scripts = {
        entry.name: entry.value
        for entry in dist.entry_points
        if entry.group == "console_scripts"
    }

    assert scripts["legacy-mongodb-mcp"] == "legacy_mongodb_mcp.server:main"


def test_installed_command_runs_dry_run_read_only_by_default():
    script_name = "legacy-mongodb-mcp.exe" if os.name == "nt" else "legacy-mongodb-mcp"
    command = Path(sys.executable).with_name(script_name)
    assert command.is_file()
    env = os.environ.copy()
    env["MDB_MCP_CONNECTION_STRING"] = "mongodb://localhost:27017"
    env.pop("MDB_MCP_READ_ONLY", None)
    env.pop("PYTHONPATH", None)

    result = subprocess.run(
        [str(command), "--dry-run"], capture_output=True, text=True, env=env, check=False
    )

    assert result.returncode == 0, result.stderr
    config = json.loads(result.stdout.split("\n\nAvailable tools:", 1)[0])
    assert config["read_only"] is True
