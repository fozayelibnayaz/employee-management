#!/usr/bin/env python3
import argparse
import sys
import logging
from database import DatabaseManager
from employee import Employee

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_employee_from_args(args) -> Employee:
    return Employee(
        id=None,
        full_name=args.full_name,
        email=args.email,
        department=args.department,
        position=args.position,
        salary=args.salary,
        joining_date=args.joining_date
    )


def display_employees(employees: list[Employee]) -> None:
    if not employees:
        print("No employees found.")
        return

    print(f"\n{'ID':<6} {'Full Name':<25} {'Email':<30} {'Department':<18} {'Position':<20} {'Salary':>12} {'Joining Date':<12}")
    print("-" * 135)
    for emp in employees:
        print(f"{emp.id:<6} {emp.full_name:<25} {emp.email:<30} {emp.department:<18} {emp.position:<20} {emp.salary:>12,.2f} {emp.joining_date:<12}")
    print()


def add_employee_command(args, db: DatabaseManager) -> None:
    try:
        employee = create_employee_from_args(args)
        emp_id = db.add_employee(employee)
        print(f"Employee added successfully with ID: {emp_id}")
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)


def view_employees_command(args, db: DatabaseManager) -> None:
    employees = db.get_all_employees()

    # Pagination support
    if args.page is not None and args.limit is not None:
        start = (args.page - 1) * args.limit
        end = start + args.limit
        employees = employees[start:end]

    display_employees(employees)


def search_employees_command(args, db: DatabaseManager) -> None:
    employees = db.search_employees(args.query)
    display_employees(employees)


def update_employee_command(args, db: DatabaseManager) -> None:
    employee = db.get_employee_by_id(args.id)
    if not employee:
        print(f"Employee with ID {args.id} not found.")
        sys.exit(1)

    try:
        if args.full_name:
            employee.full_name = args.full_name
        if args.email:
            employee.email = args.email
        if args.department:
            employee.department = args.department
        if args.position:
            employee.position = args.position
        if args.salary is not None:
            employee.salary = args.salary
        if args.joining_date:
            employee.joining_date = args.joining_date

        employee._validate()
        if db.update_employee(employee):
            print(f"Employee {args.id} updated successfully.")
        else:
            print("Update failed.")
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)


def delete_employee_command(args, db: DatabaseManager) -> None:
    employee = db.get_employee_by_id(args.id)
    if not employee:
        print(f"Employee with ID {args.id} not found.")
        sys.exit(1)

    print(f"Employee to delete: {employee.full_name} ({employee.email})")
    confirmation = input("Are you sure you want to delete this employee? (y/N): ").strip().lower()
    if confirmation == 'y':
        if db.delete_employee(args.id):
            print("Employee deleted successfully.")
        else:
            print("Delete failed.")
    else:
        print("Deletion cancelled.")


def export_command(args, db: DatabaseManager) -> None:
    count = db.export_to_csv(args.file)
    print(f"Exported {count} employees to {args.file}")


def import_command(args, db: DatabaseManager) -> None:
    count = db.import_from_csv(args.file)
    print(f"Imported {count} employees from {args.file}")


def main():
    parser = argparse.ArgumentParser(
        description="Employee Management CLI - Professional Employee Record Manager",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a new employee")
    add_parser.add_argument("--full-name", required=True, help="Full name")
    add_parser.add_argument("--email", required=True, help="Email address")
    add_parser.add_argument("--department", required=True, help="Department")
    add_parser.add_argument("--position", required=True, help="Position")
    add_parser.add_argument("--salary", required=True, type=float, help="Salary")
    add_parser.add_argument("--joining-date", required=True, help="Joining date (YYYY-MM-DD)")
    add_parser.set_defaults(func=add_employee_command)

    view_parser = subparsers.add_parser("view", help="View all employees")
    view_parser.add_argument("--page", type=int, help="Page number (for pagination)")
    view_parser.add_argument("--limit", type=int, help="Number of records per page")
    view_parser.set_defaults(func=view_employees_command)

    search_parser = subparsers.add_parser("search", help="Search employees")
    search_parser.add_argument("query", help="Search term (name or email)")
    search_parser.set_defaults(func=search_employees_command)

    update_parser = subparsers.add_parser("update", help="Update an employee")
    update_parser.add_argument("id", type=int, help="Employee ID")
    update_parser.add_argument("--full-name", help="New full name")
    update_parser.add_argument("--email", help="New email")
    update_parser.add_argument("--department", help="New department")
    update_parser.add_argument("--position", help="New position")
    update_parser.add_argument("--salary", type=float, help="New salary")
    update_parser.add_argument("--joining-date", help="New joining date (YYYY-MM-DD)")
    update_parser.set_defaults(func=update_employee_command)

    delete_parser = subparsers.add_parser("delete", help="Delete an employee")
    delete_parser.add_argument("id", type=int, help="Employee ID")
    delete_parser.set_defaults(func=delete_employee_command)

    export_parser = subparsers.add_parser("export", help="Export to CSV")
    export_parser.add_argument("file", help="Output CSV file path")
    export_parser.set_defaults(func=export_command)

    import_parser = subparsers.add_parser("import", help="Import from CSV")
    import_parser.add_argument("file", help="Input CSV file path")
    import_parser.set_defaults(func=import_command)

    args = parser.parse_args()
    db = DatabaseManager()

    try:
        args.func(args, db)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"An unexpected error occurred: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()