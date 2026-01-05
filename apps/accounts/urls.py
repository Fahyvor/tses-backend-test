from django.urls import path
from .views import *

urlpatterns = [
    path("otp/request/", OTPRequestView.as_view()),
    path("otp/verify/", OTPVerifyView.as_view()),
]