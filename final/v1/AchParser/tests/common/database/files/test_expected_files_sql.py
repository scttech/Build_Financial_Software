
import pytest

from final.v1.AchParser.common.database.files.expected_files_sql import (
    ExpectedFilesSql,
)
from final.v1.AchParser.common.database.search.company_search_sql import (
    CompanySearchSql,
)


class TestExpectedFilesSql:

    @pytest.fixture()
    def sql(self):
        return ExpectedFilesSql()

    def test_get_expected_files_for_company(self, sql):
        company_id = CompanySearchSql().get_companies("459876543").company_id
        assert company_id is not None
        results = sql.get_expected_files_for_company(company_id)
        assert len(results) == 2
        assert any(
            record.file_name == "elemental_resources.ach" for record in results
        ), "file_name: elemental_resources.ach not found in the array"
        assert any(
            record.file_name == "elemental_resources_daily_billpay.ach"
            for record in results
        ), "file_name: elemental_resources_daily_billpay.ach not found in the array"
