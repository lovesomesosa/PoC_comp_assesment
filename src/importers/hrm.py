"""
HRM-источник данных — метаданные о сотрудниках.

В прототипе реализован через фикстуру (data/hrm/employees.json).
В боевой версии подключается к корпоративной HRM/ERP-системе.

Паттерн: тот же BaseImporter с интерфейсом fetch(), что и GitHubImporter/FixtureImporter,
плюс отдельный лёгкий метод get_employee() для прямого lookup без импорта артефактов.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path

from src.importers.base import BaseImporter, SourceData


_DEFAULT_FIXTURE = Path(__file__).parent.parent.parent / "data" / "hrm" / "employees.json"


@dataclass
class HRMRecord:
    """Метаданные одного сотрудника из HRM-системы."""
    employee_id:      str
    full_name:        str
    position:         str
    grade:            str
    department:       str
    team:             str
    manager_id:       str
    manager_name:     str
    hire_date:        str
    github_login:     str
    email:            str
    skills_declared:  list[str] = field(default_factory=list)
    current_project:  str = ""

    @classmethod
    def from_dict(cls, data: dict) -> "HRMRecord":
        return cls(
            employee_id=data.get("employee_id", ""),
            full_name=data.get("full_name", ""),
            position=data.get("position", ""),
            grade=data.get("grade", ""),
            department=data.get("department", ""),
            team=data.get("team", ""),
            manager_id=data.get("manager_id", ""),
            manager_name=data.get("manager_name", ""),
            hire_date=data.get("hire_date", ""),
            github_login=data.get("github_login", ""),
            email=data.get("email", ""),
            skills_declared=data.get("skills_declared", []),
            current_project=data.get("current_project", ""),
        )


class BaseHRMSource:
    """
    Абстрактный интерфейс HRM-источника.
    Позволяет заменить фикстуру на реальную интеграцию без изменения логики агентов.
    """

    def get_employee(self, employee_id: str) -> HRMRecord | None:
        raise NotImplementedError

    def list_employees(self) -> list[HRMRecord]:
        raise NotImplementedError


class HRMFixture(BaseHRMSource):
    """
    HRM-источник на основе JSON-фикстуры (data/hrm/employees.json).

    Используется в прототипе. Загружает данные при инициализации,
    строит индекс по employee_id для O(1) поиска.
    """

    def __init__(self, fixture_path: Path | str | None = None):
        path = Path(fixture_path) if fixture_path else _DEFAULT_FIXTURE
        if not path.exists():
            raise FileNotFoundError(f"HRM-фикстура не найдена: {path}")

        with path.open(encoding="utf-8") as f:
            data = json.load(f)

        self._records: dict[str, HRMRecord] = {}
        for emp in data.get("employees", []):
            rec = HRMRecord.from_dict(emp)
            self._records[rec.employee_id] = rec

    def get_employee(self, employee_id: str) -> HRMRecord | None:
        """Возвращает запись сотрудника по employee_id или None."""
        return self._records.get(employee_id)

    def list_employees(self) -> list[HRMRecord]:
        """Возвращает список всех сотрудников."""
        return list(self._records.values())

    def find_by_github(self, github_login: str) -> HRMRecord | None:
        """Поиск сотрудника по github_login — для связки с git-данными."""
        for rec in self._records.values():
            if rec.github_login == github_login:
                return rec
        return None

    def __repr__(self) -> str:
        return f"HRMFixture(employees={len(self._records)})"
