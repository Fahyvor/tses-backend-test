from django.urls import path
from .views import *

urlpatterns = [
    path("logs/", AuditLogListView.as_view()),
]