from django.db import models
import uuid

class Employee(models.Model):
    ssn = models.CharField(max_length=20, unique=True)
    nrc = models.CharField(max_length=20, unique=True)
    surname = models.CharField(max_length=50)
    first_name = models.CharField(max_length=50)
    other_name = models.CharField(max_length=50, blank=True, null=True)
    dob = models.DateField()

    def __str__(self):
        return f"{self.first_name} {self.surname}"


class EmployeeMonthlyPay(models.Model):
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name="monthly_pays"
    )
    reference_number = models.CharField(max_length=50, unique=True)
    year = models.PositiveIntegerField()
    month = models.CharField(max_length=2)
    employee_gross_pay = models.DecimalField(max_digits=12, decimal_places=2)
    employer_share = models.DecimalField(max_digits=12, decimal_places=2)
    employee_share = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['employee', 'year', 'month'],
                name='unique_employee_monthly_return'
            )
        ]

    def __str__(self):
        return f"{self.employee} - {self.month}/{self.year} - {self.reference_number}"
    
    
class BulkReturnRequest(models.Model):
    reference_number = models.CharField(max_length=50, unique=True)
    callback_url = models.URLField()
    status = models.CharField(
        max_length=20,
        choices=[
            ("RECEIVED", "Received"),
            ("PROCESSED", "Processed"),
            ("FAILED", "Failed")
        ],
        default="RECEIVED"
    )
    created_at = models.DateTimeField(auto_now_add=True)

