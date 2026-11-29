import os
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from app.collection.browser import browser_page


class BrowserIsolationTests(TestCase):
    def test_ephemeral_context_does_not_create_a_profile(self) -> None:
        # Arrange: no profile name means the previous behaviour.
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        environment = {
            "COLLECTION_PROFILE": "",
            "COLLECTION_PROFILE_ROOT": str(root),
        }

        # Act
        with (
            patch.dict(os.environ, environment),
            browser_page() as page,
        ):
            page.set_content("<p>одноразовый запуск</p>")

        # Assert
        self.assertFalse((root / "cian").exists())
