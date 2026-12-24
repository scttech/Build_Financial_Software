
import pytest

from final.v1.AchParser.app.companies.companies_sql import CompaniesSql


class TestCompaniesSql:

    @pytest.fixture()
    def sql(self):
        return CompaniesSql()

    def test_get_companies(self, sql):
        result = sql.get_all_companies()
        assert len(result) == 10

    def test_get_single_company(self, sql):
        result_all = sql.get_all_companies()
        assert len(result_all) == 10
        result_single = sql.get_company_by_id(result_all[0].company_id)
        assert result_single.company_id in [
            company.company_id for company in result_all
        ]
