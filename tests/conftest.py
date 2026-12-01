import sys
from pathlib import Path

import pytest

# Make the project root importable so tests can `import server`.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def anyio_backend():
    """Run async tests on asyncio only (anyio's pytest plugin ships with anyio)."""
    return "asyncio"
