from rest_framework import serializers
from .models import Employee, EmployeeMonthlyPay

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = ['ssn', 'nrc', 'first_name', 'other_name', 'surname', 'dob']



class EmployeeMonthlyPaySerializer(serializers.ModelSerializer):
    returnReference = serializers.CharField(source="reference_number")
    employeeGrossPay = serializers.DecimalField(
        source="employee_gross_pay", max_digits=12, decimal_places=2
    )
    employerShare = serializers.DecimalField(
        source="employer_share", max_digits=12, decimal_places=2
    )
    employeeShare = serializers.DecimalField(
        source="employee_share", max_digits=12, decimal_places=2
    )

    class Meta:
        model = EmployeeMonthlyPay
        fields = [
            "returnReference",
            "year",
            "month",
            "employeeGrossPay",
            "employerShare",
            "employeeShare",
        ]
