from datetime import datetime
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction

from .call_back import send_callback
from .models import BulkReturnRequest, Employee, EmployeeMonthlyPay
from .serializers import EmployeeMonthlyPaySerializer, EmployeeSerializer

def standard_response(success, message, data="", errors="", http_status=status.HTTP_200_OK, status_code=None):
    """
    Return a unified response.
    - status_code: optional, if not set, will match the HTTP status code.
    """
    if status_code is None:
        status_code = str(http_status) 
    
    return Response(
        {
            "statusCode": status_code,
            "message": message,
            "success": success,
            "data": data,
            "errors": errors
        },
        status=http_status
    )


@api_view(['GET'])
def get_employee_by_nrc(request):
    nrc = request.query_params.get('nrc')
    if not nrc:
        return standard_response(False, "NRC is required", errors={"nrc": "This field is required"}, http_status=status.HTTP_400_BAD_REQUEST)

    try:
        employee = Employee.objects.get(nrc=nrc)
        serializer = EmployeeSerializer(employee)
        return standard_response(True, "Employee found", data=serializer.data)
    except Employee.DoesNotExist:
        return standard_response(False, "Employee not found", errors={"nrc": "Not found"}, http_status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
def submit_monthly_return(request):
    data = request.data
    required_fields = [
        "returnReference", "year", "month", "ssn", "nrc",
        "surname", "firstName", "otherName", "dob",
        "employeeGrossPay", "employerShare", "employeeShare"
    ]

    missing_fields = [f for f in required_fields if f not in data]
    if missing_fields:
        return standard_response(False, "Missing required fields", errors={"fields": missing_fields}, http_status=status.HTTP_400_BAD_REQUEST)

    try:
        dob = datetime.strptime(data["dob"], "%d/%m/%Y").date()
    except ValueError:
        return standard_response(False, "Invalid DOB format (DD/MM/YYYY)", errors={"dob": "Invalid format"}, http_status=status.HTTP_400_BAD_REQUEST)

    try:
        employee = Employee.objects.get(
            ssn=data["ssn"],
            nrc=data["nrc"],
            surname=data["surname"].upper(),
            first_name=data["firstName"].upper(),
            other_name=data["otherName"].upper(),
            dob=dob
        )
    except Employee.DoesNotExist:
        return standard_response(False, "Employee details do not match", errors={"employee": "Not found"}, http_status=status.HTTP_404_NOT_FOUND)

    if EmployeeMonthlyPay.objects.filter(employee=employee, year=data["year"], month=data["month"]).exists():
        return standard_response(False, "Monthly return already submitted", errors={"monthlyReturn": "Duplicate"}, http_status=status.HTTP_409_CONFLICT)

    if EmployeeMonthlyPay.objects.filter(reference_number=data["returnReference"]).exists():
        return standard_response(False, "Return reference number already exists", errors={"reference": "Duplicate"}, http_status=status.HTTP_409_CONFLICT)

    monthly_pay = EmployeeMonthlyPay.objects.create(
        employee=employee,
        reference_number=data["returnReference"],
        year=data["year"],
        month=data["month"],
        employee_gross_pay=data["employeeGrossPay"],
        employer_share=data["employerShare"],
        employee_share=data["employeeShare"],
    )

    serializer = EmployeeMonthlyPaySerializer(monthly_pay)
    return standard_response(True, "Return received successfully", data=serializer.data, status_code="201", http_status=status.HTTP_201_CREATED)

@api_view(['GET'])
def get_return_status(request):
    reference = request.query_params.get("reference")
    if not reference:
        return standard_response(False, "Reference is required", errors={"reference": "Missing"}, http_status=status.HTTP_400_BAD_REQUEST)

    single = EmployeeMonthlyPay.objects.filter(reference_number=reference).first()
    if single:
        serializer = EmployeeMonthlyPaySerializer(single)
        return standard_response(True, "Return found", data=serializer.data)

    bulk = BulkReturnRequest.objects.filter(reference_number=reference).first()
    if bulk:
        monthly_returns = EmployeeMonthlyPay.objects.filter(reference_number__startswith=reference)
        serializer = EmployeeMonthlyPaySerializer(monthly_returns, many=True)
        return standard_response(True, "Bulk returns found", data=serializer.data)

    return standard_response(False, "Reference not found", errors={"reference": "Not found"}, http_status=status.HTTP_404_NOT_FOUND)

@api_view(["POST"])
@transaction.atomic
def submit_bulk_returns(request):
    payload = request.data

    return_reference = payload.get("returnReference")
    callback_url = payload.get("requestCallBackUrl")
    returns = payload.get("returns", [])

    if not return_reference or not callback_url or not returns:
        return standard_response(False, "Invalid bulk payload", errors={"payload": "Missing required fields"}, http_status=status.HTTP_400_BAD_REQUEST)

    if BulkReturnRequest.objects.filter(reference_number=return_reference).exists():
        return standard_response(False, "Bulk return reference already exists", errors={"reference": "Duplicate"}, http_status=status.HTTP_409_CONFLICT)

    bulk_request = BulkReturnRequest.objects.create(
        reference_number=return_reference,
        callback_url=callback_url,
        status="PENDING"
    )

    results = []
    success_count = 0

    for item in returns:
        try:
            dob = datetime.strptime(item["dob"], "%d/%m/%Y").date()
            employee = Employee.objects.get(
                ssn=item["ssn"],
                nrc=item["nrc"],
                surname=item["surname"].upper(),
                first_name=item["firstName"].upper(),
                dob=dob
            )

            if EmployeeMonthlyPay.objects.filter(employee=employee, year=item["year"], month=item["month"]).exists():
                results.append({"ssn": item["ssn"], "status": "FAILED", "reason": "Duplicate monthly return"})
                continue

            EmployeeMonthlyPay.objects.create(
                employee=employee,
                reference_number=f"{return_reference}-{item['ssn']}",
                year=item["year"],
                month=item["month"],
                employee_gross_pay=item["employeeGrossPay"],
                employer_share=item["employerShare"],
                employee_share=item["employeeShare"]
            )
            results.append({"ssn": item["ssn"], "status": "SUCCESS"})
            success_count += 1

        except Employee.DoesNotExist:
            results.append({"ssn": item.get("ssn"), "status": "FAILED", "reason": "Employee not found"})
        except Exception as e:
            results.append({"ssn": item.get("ssn"), "status": "FAILED", "reason": str(e)})

    if success_count == 0:
        bulk_request.status = "FAILED"
    else:
        bulk_request.status = "SUCCESS" if success_count == len(results) else "PARTIAL_SUCCESS"
    bulk_request.save()

    send_callback(bulk_request, results)

    return standard_response(
        True,
        "Returns processed. Check callback or query status for results",
        status_code="202",
        http_status=status.HTTP_202_ACCEPTED
    )
