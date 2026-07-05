import unittest
from employee import Employee


class TestEmployee(unittest.TestCase):

    def test_valid_employee(self):
        emp = Employee(
            id=1,
            full_name="John Doe",
            email="john@example.com",
            department="Engineering",
            position="Developer",
            salary=75000,
            joining_date="2024-01-15"
        )
        self.assertEqual(emp.full_name, "John Doe")

    def test_invalid_email(self):
        with self.assertRaises(ValueError):
            Employee(
                id=None,
                full_name="John Doe",
                email="invalid-email",
                department="Engineering",
                position="Developer",
                salary=75000,
                joining_date="2024-01-15"
            )

    def test_invalid_salary(self):
        with self.assertRaises(ValueError):
            Employee(
                id=None,
                full_name="John Doe",
                email="john@example.com",
                department="Engineering",
                position="Developer",
                salary=0,
                joining_date="2024-01-15"
            )

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            Employee(
                id=None,
                full_name="John Doe",
                email="john@example.com",
                department="Engineering",
                position="Developer",
                salary=75000,
                joining_date="15-01-2024"
            )


if __name__ == '__main__':
    unittest.main()