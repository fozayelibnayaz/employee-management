# Employee Management CLI

Professional command-line application for managing employee records using SQLite.

## Features

- Add, view, search, update, and delete employees
- Full SQLite database with automatic schema creation
- Robust validation and error handling
- CSV import/export support
- Clean, modular OOP design
- Comprehensive logging
- Pagination support
- Unit tests
- Docker support

## Requirements

- Python 3.10 or higher

## Installation

```bash
git clone https://github.com/fozayelibnayaz/employee-management.git
cd employee_management
```

No external packages required.

## How to Run

```bash
python3 app.py --help
```

## Example Commands

### Add Employee
```bash
python3 app.py add \
  --full-name "John Doe" \
  --email "john.doe@company.com" \
  --department "Engineering" \
  --position "Senior Software Engineer" \
  --salary 95000 \
  --joining-date 2024-03-15
```

### View All Employees
```bash
python3 app.py view
```

### View with Pagination
```bash
python3 app.py view --page 1 --limit 10
```

### Search Employees
```bash
python3 app.py search "john"
python3 app.py search "engineering"
```

### Update Employee
```bash
python3 app.py update 1 --salary 105000 --position "Lead Engineer"
```

### Delete Employee
```bash
python3 app.py delete 1
```

### Export to CSV
```bash
python3 app.py export employees_backup.csv
```

### Import from CSV
```bash
python3 app.py import new_employees.csv
```

## Unit Tests

```bash
python3 -m unittest discover -s tests
```

## Docker Support

Build and run:

```bash
docker build -t employee-manager .
docker run --rm employee-manager
```

## Project Structure

```
employee_management/
├── employee.py          # Domain model with validation
├── database.py          # SQLite repository & CRUD + CSV
├── app.py               # CLI entrypoint using argparse
├── Dockerfile           # Docker support
├── requirements.txt
├── README.md
├── tests/
│   └── test_employee.py # Unit tests
└── employees.db         # Auto-generated
```

## Python Version

Python 3.10+

## Logging

Application logs are written to `employee_manager.log`.

## Author

Junior Python Developer Assessment - Production Quality Submission