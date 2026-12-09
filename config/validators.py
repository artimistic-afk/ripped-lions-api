from typing import Annotated

from fastapi import Query

MONTH_PATTERN = r"^\d{4}-(0[1-9]|1[0-2])$"

MonthQuery = Annotated[
    str | None,
    Query(pattern=MONTH_PATTERN, description="A month like 2026-12"),
]