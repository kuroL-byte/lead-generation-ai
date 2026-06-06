from abc import ABC, abstractmethod
from datetime import datetime

class CalendarProvider(ABC):
    @abstractmethod
    def create_site_visit_event(
        self, *, title: str, start_time: datetime, notes: str | None = None
    ) -> str:
        raise NotImplementedError


class MockCalendarProvider(CalendarProvider):
    def create_site_visit_event(
        self, *, title: str, start_time: datetime, notes: str | None = None
    ) -> str:
        return f"mock-calendar-{abs(hash((title, start_time.isoformat()))) % 1000000}"


def get_calendar_provider() -> CalendarProvider:
    return MockCalendarProvider()
