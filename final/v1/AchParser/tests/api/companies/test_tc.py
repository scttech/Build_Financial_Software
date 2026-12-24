"""
Simple test to check if the test database is up and running
"""



from final.v1.AchParser.tests.ach_processor.sql_utils import SqlUtils


def test_postgresql():
    with SqlUtils().get_db() as conn:
        result = conn.execute("SELECT COUNT(*) FROM companies")
        record = result.fetchone()[0]
        assert record == 10
