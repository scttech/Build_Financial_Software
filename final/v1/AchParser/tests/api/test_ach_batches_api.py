from pathlib import Path
from random import randint
from typing import Callable, Optional
from unittest.mock import patch

import pytest
from starlette.testclient import TestClient

from final.v1.AchParser.ach_processor.ach_file_processor import AchFileProcessor
from final.v1.AchParser.app.main import app
from final.v1.AchParser.tests.sample_files import parse_as_ppd
from final.v1.AchParser.tests.ach_processor.sql_utils import SqlUtils


class TestAchBatchesApi:
    client: TestClient = TestClient(app)
    ach_files_id: Optional[str] = None

    # Get the directory of our file
    current_file_dir = Path(__file__).resolve().parent

    @pytest.fixture(autouse=True)
    def mock_client_host(self):
        with patch(
                "fastapi.Request.client",
                new_callable=lambda: type("Client", (), {"host": "127.0.0.1"}),
        ):
            yield

    def get_absolute_path(self, relative_path):
        return self.current_file_dir / relative_path

    def setup_method(self, _method: Callable) -> None:
        ach_file = "data/sample.ach"
        absolute_path = self.get_absolute_path(Path(f"data/sample.ach"))
        SqlUtils.truncate_all()
        self.ach_files_id = SqlUtils.create_ach_file_record(
            ach_file, str(randint(1, 99999999))
        )
        parse_as_ppd(AchFileProcessor(), self.ach_files_id, absolute_path)

    def test_get_batches_api(self):
        print(
            f"\nTesting {self.__class__.__name__} class with {self.ach_files_id} file id"
        )
        response = self.client.get(f"/api/v1/files/{self.ach_files_id}/batches")
        assert response.status_code == 200, response.text
        assert len(response.json()) == 4, "Should have 4 batches"

    def teardown_method(self, method: Callable) -> None:
        print(f"\nTeardown for {method.__name__} test method execution")
