import sqlite3
import logging
from contextlib import contextmanager
from typing import List, Optional
from employee import Employee

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler('employee_manager.log'), logging.StreamHandler()]
)
logger = logging.getLogger(__name__)


class DatabaseManager:
    def __init__(self, db_path: str = "employees.db"):
        self.db_path = db_path
        self._create_table()

    @contextmanager
    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()

    def _create_table(self) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS employees (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    department TEXT NOT NULL,
                    position TEXT NOT NULL,
                    salary REAL NOT NULL,
                    joining_date TEXT NOT NULL
                )
            """)
            logger.info("Database table ensured to exist")

    def add_employee(self, employee: Employee) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO employees (full_name, email, department, position, salary, joining_date)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                employee.full_name, employee.email, employee.department,
                employee.position, employee.salary, employee.joining_date
            ))
            employee_id = cursor.lastrowid
            logger.info(f"Employee added with ID: {employee_id}")
            return employee_id

    def get_all_employees(self) -> List[Employee]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM employees ORDER BY id")
            rows = cursor.fetchall()
            return [
                Employee(
                    id=row["id"],
                    full_name=row["full_name"],
                    email=row["email"],
                    department=row["department"],
                    position=row["position"],
                    salary=row["salary"],
                    joining_date=row["joining_date"]
                ) for row in rows
            ]

    def search_employees(self, query: str) -> List[Employee]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            search_pattern = f"%{query}%"
            cursor.execute("""
                SELECT * FROM employees 
                WHERE full_name LIKE ? OR email LIKE ?
                ORDER BY id
            """, (search_pattern, search_pattern))
            rows = cursor.fetchall()
            return [
                Employee(
                    id=row["id"],
                    full_name=row["full_name"],
                    email=row["email"],
                    department=row["department"],
                    position=row["position"],
                    salary=row["salary"],
                    joining_date=row["joining_date"]
                ) for row in rows
            ]

    def get_employee_by_id(self, emp_id: int) -> Optional[Employee]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM employees WHERE id = ?", (emp_id,))
            row = cursor.fetchone()
            if row:
                return Employee(
                    id=row["id"],
                    full_name=row["full_name"],
                    email=row["email"],
                    department=row["department"],
                    position=row["position"],
                    salary=row["salary"],
                    joining_date=row["joining_date"]
                )
            return None

    def update_employee(self, employee: Employee) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE employees 
                SET full_name = ?, email = ?, department = ?, position = ?, 
                    salary = ?, joining_date = ?
                WHERE id = ?
            """, (
                employee.full_name, employee.email, employee.department,
                employee.position, employee.salary, employee.joining_date,
                employee.id
            ))
            success = cursor.rowcount > 0
            if success:
                logger.info(f"Employee {employee.id} updated successfully")
            return success

    def delete_employee(self, emp_id: int) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
            success = cursor.rowcount > 0
            if success:
                logger.info(f"Employee {emp_id} deleted successfully")
            return success

    def export_to_csv(self, filepath: str) -> int:
        import csv
        employees = self.get_all_employees()
        if not employees:
            return 0

        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ["id", "full_name", "email", "department", "position", "salary", "joining_date"]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for emp in employees:
                writer.writerow(emp.to_dict())
        logger.info(f"Exported {len(employees)} employees to {filepath}")
        return len(employees)

    def import_from_csv(self, filepath: str) -> int:
        import csv
        from datetime import datetime
        import sqlite3

        count = 0
        skipped = 0
        with open(filepath, 'r', newline='', encoding='utf-8') as csvfile:
            sample = csvfile.read(2048)
            csvfile.seek(0)
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",\t;")
                reader = csv.DictReader(csvfile, dialect=dialect)
            except csv.Error:
                reader = csv.DictReader(csvfile)

            for row in reader:
                try:
                    raw_date = row["joining_date"].strip()
                    for fmt in ("%m/%d/%y", "%m/%d/%Y", "%Y-%m-%d", "%d/%m/%Y"):
                        try:
                            parsed = datetime.strptime(raw_date, fmt)
                            normalized_date = parsed.strftime("%Y-%m-%d")
                            break
                        except ValueError:
                            continue
                    else:
                        raise ValueError(f"Joining date must be in YYYY-MM-DD format (got: {raw_date})")

                    employee = Employee(
                        id=None,
                        full_name=row["full_name"],
                        email=row["email"],
                        department=row["department"],
                        position=row["position"],
                        salary=float(row["salary"]),
                        joining_date=normalized_date
                    )
                    self.add_employee(employee)
                    count += 1
                except (ValueError, KeyError) as e:
                    logger.warning(f"Skipping invalid row: {e}")
                    skipped += 1
                except sqlite3.IntegrityError:
                    logger.warning(f"Skipping duplicate email: {row.get('email', 'unknown')}")
                    skipped += 1
        logger.info(f"Imported {count} employees from {filepath} (skipped {skipped})")
        return count
