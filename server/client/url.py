from server.urls import path
from .views import get_employee_by_nrc, get_return_status, submit_bulk_returns, submit_monthly_return
urlpatterns = [
    path('kyc/', get_employee_by_nrc),
    path("returns/", submit_monthly_return),
    path("returns/bulky", submit_bulk_returns),
    path("returns/by-reference/", get_return_status),
]