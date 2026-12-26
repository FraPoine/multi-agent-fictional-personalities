"""Run client guidance tests using optional local Node, without npm packages."""

from pathlib import Path
import shutil
import subprocess

import pytest


def test_conversation_guidance_javascript():
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node is not installed; run tests/js/conversation_ux.test.cjs locally")
    result = subprocess.run(
        [node, str(Path(__file__).parent / "js/conversation_ux.test.cjs")],
        capture_output=True, text=True, timeout=15,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "JavaScript assertions passed" in result.stdout
