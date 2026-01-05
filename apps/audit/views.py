from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework import filters as drf_filters
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend

from .models import AuditLog
from .serializers import AuditLogSerializer
from .filters import AuditLogFilter


class AuditLogPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class AuditLogListView(ListAPIView):

    permission_classes = [IsAuthenticated]
    serializer_class = AuditLogSerializer
    queryset = AuditLog.objects.all()
    filterset_class = AuditLogFilter
    filter_backends = [DjangoFilterBackend, drf_filters.OrderingFilter]
    ordering_fields = ["created_at", "email", "event"]
    pagination_class = AuditLogPagination

    def dispatch(self, request, *args, **kwargs):

        if "from" in request.GET or "to" in request.GET:
            params = request.GET.copy()
            if "from" in params:
                params["from_date"] = params.pop("from")
            if "to" in params:
                params["to_date"] = params.pop("to")
            request.GET = params
        return super().dispatch(request, *args, **kwargs)