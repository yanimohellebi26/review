import os
import tempfile
import uuid
from pathlib import Path

import pytest

# Base SQLite jetable, définie avant le premier import de l'application.
_TMP = Path(tempfile.mkdtemp(prefix="rawview-tests-"))
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP / 'test.db'}"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def reviewer() -> str:
    """Un critique neuf par test : les tests ne se marchent pas dessus."""
    return str(uuid.uuid4())
