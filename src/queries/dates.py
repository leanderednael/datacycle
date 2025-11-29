import datetime
from calendar import monthrange
from typing import Optional


def build_date_range_filter(
    attribute: str, year: int, month: Optional[int] = None
) -> dict:
    current_year = datetime.date.today().year
    if year < 1970 or year > current_year:
        raise ValueError(f"year must be between 1970 and {current_year}")

    if month is not None and not (1 <= month <= 12):
        raise ValueError("month must be in 1..12")

    if month is not None:
        start_date = f"{year:04d}-{month:02d}-01"
        end_day = monthrange(year, month)[1]
        end_date = f"{year:04d}-{month:02d}-{end_day:02d}"
    else:
        start_date = f"{year:04d}-01-01"
        end_date = f"{year:04d}-12-31"

    return {
        "filter": {
            "attribute": {
                attribute: {
                    "in": {
                        "min": start_date,
                        "max": end_date,
                    }
                }
            }
        }
    }
