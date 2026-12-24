from pathlib import Path
from unittest.mock import patch

import pytest
from starlette.testclient import TestClient

from final.v1.AchParser.ach_processor.ach_file_processor import AchFileProcessor
from final.v1.AchParser.app.main import app
from final.v1.AchParser.tests.ach_processor.sql_utils import SqlUtils

DATA_DIR = Path(__file__).resolve().parent / "data"


class TestCompanyBatchSearchApi:
    client: TestClient = TestClient(app)

    @pytest.fixture(autouse=True)
    def mock_client_host(self):
        with patch(
            "fastapi.Request.client",
            new_callable=lambda: type("Client", (), {"host": "127.0.0.1"}),
        ):
            yield

    def get_company_id(self, name: str) -> str:
        companies = self.client.get("/api/v1/companies").json()
        return next(c["company_id"] for c in companies if c["name"] == name)

    def search_batches(self, company_id: str):
        return self.client.get(f"/api/v1/files/batches/search?criteria={company_id}")

    def test_company_without_batches_returns_an_empty_list(self):
        response = self.search_batches(self.get_company_id("ConnectComm Inc."))

        assert response.status_code == 200, response.text
        assert response.json() == []

    def test_company_with_batches_returns_them(self):
        file_name = "ofac_elemental_resources.ach"
        ach_file_id = SqlUtils.create_ach_file_record(file_name, "123456789")
        AchFileProcessor().parse(ach_file_id, DATA_DIR / file_name)

        response = self.search_batches(self.get_company_id("Elemental Resources Inc."))

        assert response.status_code == 200, response.text
        assert len(response.json()) > 0
        assert all(batch["filename"] == file_name for batch in response.json())

class TestBatchSearchCriteria:
    """The sample file has one batch, for Elemental Resources Inc."""

    client: TestClient = TestClient(app)

    @pytest.fixture(autouse=True)
    def mock_client_host(self):
        with patch(
            "fastapi.Request.client",
            new_callable=lambda: type("Client", (), {"host": "127.0.0.1"}),
        ):
            yield

    @pytest.fixture(autouse=True)
    def uploaded_batch(self, empty_tables):
        file_name = "ofac_elemental_resources.ach"
        ach_file_id = SqlUtils.create_ach_file_record(file_name, "123456789")
        AchFileProcessor().parse(ach_file_id, DATA_DIR / file_name)
        response = self.search("459876543")  # by company number
        assert len(response.json()) == 1, response.text
        return response.json()[0]

    def search(self, criteria: str):
        return self.client.get(
            "/api/v1/files/batches/search", params={"criteria": criteria}
        )

    def test_search_by_amount(self, uploaded_batch):
        amount = uploaded_batch["total_credit_entry_dollar_amount"]

        assert self.search(amount).json() == [uploaded_batch]
        assert self.search("9999999.99").json() == []

    def test_search_by_amount_range(self, uploaded_batch):
        amount = uploaded_batch["total_credit_entry_dollar_amount"]

        assert self.search(f"{amount} {amount}").json() == [uploaded_batch]
        assert self.search("9999998.00 9999999.00").json() == []

    def test_search_by_company_name_with_punctuation(self, uploaded_batch):
        assert self.search("Elemental Resources Inc.").json() == [uploaded_batch]
        assert self.search("No Such Company, Inc.").json() == []
