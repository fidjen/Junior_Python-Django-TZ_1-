from datetime import timedelta
from core.models import Client
from django.utils.timezone import now
from rest_framework.views import APIView
from .serializers import ClientSerializer
from django.db.models import Count, Sum, Avg, Max, Q
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from rest_framework.authentication import TokenAuthentication


class ClientsPagination(PageNumberPagination):
    page_size = 4
    page_size_query_param = 'page_size'
    max_page_size = 100


class ClientsAPIView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [TokenAuthentication]
    pagination_class = ClientsPagination

    def get(self, request):
        period_days = int(request.GET.get("period_days", 365))
        min_credits = int(request.GET.get("min_credits", 0))
        min_total = float(request.GET.get("min_total", 0))
        status_in = request.GET.get("status_in")

        since_date = now().date() - timedelta(days=period_days)
        credits_filter = Q(credits__issued_at__gte=since_date)

        if status_in:
            statuses = [s.strip() for s in status_in.split(",") if s.strip()]
            credits_filter &= Q(credits__status__in=statuses)

        qs = Client.objects.annotate(
            credits_count=Count("credits", filter=credits_filter),
            total_principal=Sum("credits__principal", filter=credits_filter),
            last_credit_at=Max("credits__issued_at", filter=credits_filter),
            avg_principal=Avg("credits__principal", filter=credits_filter),
        ).filter(credits_count__gt=min_credits)

        if min_total > 0:
            qs = qs.filter(total_principal__gte=min_total)

        qs = qs.order_by("-total_principal", "-last_credit_at")

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        serializer = ClientSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)
