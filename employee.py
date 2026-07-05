from dataclasses import dataclass
from datetime import datetime
import re
from typing import Optional


@dataclass
class Employee:
    id: Optional[int]
    full_name: str
    email: str
    department: str
    position: str
    salary: float
    joining_date: str

    EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')

    def __post_init__(self):
        self._validate()

    def _validate(self) -> None:
        if not self.full_name or len(self.full_name.strip()) < 2:
            raise ValueError("Full name must be at least 2 characters long")

        if not self.EMAIL_REGEX.match(self.email):
            raise ValueError("Invalid email format")

        if not self.department or len(self.department.strip()) < 2:
            raise ValueError("Department must be at least 2 characters long")

        if not self.position or len(self.position.strip()) < 2:
            raise ValueError("Position must be at least 2 characters long")

        if self.salary <= 0:
            raise ValueError("Salary must be greater than zero")

        try:
            datetime.strptime(self.joining_date, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Joining date must be in YYYY-MM-DD format")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "department": self.department,
            "position": self.position,
            "salary": self.salary,
            "joining_date": self.joining_date
        }
