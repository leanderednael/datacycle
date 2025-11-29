import datetime

import pytest

from src.queries.dates import build_date_range_filter


def test_year_only_builds_full_year_range():
    """given query is for a year only"""
    attribute = "created_at"
    year = 2023

    """when"""
    result = build_date_range_filter(attribute, year)

    """then"""
    attr_block = result["filter"]["attribute"][attribute]["in"]
    assert attr_block["min"] == "2023-01-01"
    assert attr_block["max"] == "2023-12-31"


@pytest.mark.parametrize(
    "testcase,year,month,expected_min,expected_max",
    [
        (
            "standard month",
            2021,
            11,
            "2021-11-01",
            "2021-11-30",
        ),
        (
            "leap year february",
            2024,
            2,
            "2024-02-01",
            "2024-02-29",
        ),
        (
            "non-leap february",
            2023,
            2,
            "2023-02-01",
            "2023-02-28",
        ),
    ],
)
def test_month_in_year_builds_correct_range(
    testcase, year, month, expected_min, expected_max
):
    """given query is for a specific month in a year"""
    attribute = "timestamp"

    """when"""
    result = build_date_range_filter(attribute, year, month)

    """then"""
    attr_block = result["filter"]["attribute"][attribute]["in"]
    assert attr_block["min"] == expected_min, f"Failed test case: {testcase}"
    assert attr_block["max"] == expected_max, f"Failed test case: {testcase}"


def test_invalid_month_raises_value_error():
    """given month is outside 1..12"""
    attribute = "date"
    year = 2023

    """when / then: ValueError is raised"""
    with pytest.raises(ValueError):
        build_date_range_filter(attribute, year, 0)

    with pytest.raises(ValueError):
        build_date_range_filter(attribute, year, 13)


def test_invalid_year_raises_value_error():
    """given year is outside allowed range (1970..current_year)"""
    attribute = "date"
    current_year = datetime.date.today().year

    """when / then: year too small"""
    with pytest.raises(ValueError):
        build_date_range_filter(attribute, 1969)

    """when / then: year in the future"""
    with pytest.raises(ValueError):
        build_date_range_filter(attribute, current_year + 1)
