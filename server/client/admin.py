from django.contrib import admin
from client.models import Employee, EmployeeMonthlyPay, BulkReturnRequest


admin.site.register(Employee)
admin.site.register(EmployeeMonthlyPay)
admin.site.register(BulkReturnRequest)
