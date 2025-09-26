from datetime import timedelta
from django.contrib import admin
from .models import Client, Credit
from django.utils.timezone import now
from django.db.models import Sum, Avg, Max
from admin_extra_buttons.api import ExtraButtonsMixin, button


class CreditInline(admin.TabularInline):
    model = Credit
    extra = 0


class TotalPrincipalFilter(admin.SimpleListFilter):
    title = "сумою кредиту"
    parameter_name = 'total_principal'

    def lookups(self, request, model_admin):
        return [
            ('0-50000', '0-50000'),
            ('50000-100000', '50000-100000'),
            ('100000+', '100000+'),
        ]

    def queryset(self, request, queryset):
        queryset = queryset.annotate(total_principal=Sum("credits__principal"))

        if self.value() == '0-50000':
            return queryset.filter(total_principal__lte=50000)
        elif self.value() == '50000-100000':
            return queryset.filter(total_principal__gt=50000, total_principal__lte=100000)
        elif self.value() == '100000+':
            return queryset.filter(total_principal__gt=100000)


class LastCreditAtFilter(admin.SimpleListFilter):
    title = "датою останнього кредиту"
    parameter_name = 'last_credit_at'

    def lookups(self, request, model_admin):
        return [
            ('last_30_days', 'Останні 30 днів'),
            ('last_1_year', 'Останній 1 рік'),
            ('older', 'Більше 1 року'),
        ]

    def queryset(self, request, queryset):
        queryset = queryset.annotate(last_credit_at=Max("credits__issued_at"))

        if self.value() == 'last_30_days':
            since = now().date() - timedelta(days=30)
            return queryset.filter(last_credit_at__gte=since)
        elif self.value() == 'last_1_year':
            since_date = now().date() - timedelta(days=365)
            return queryset.filter(last_credit_at__gte=since_date)
        elif self.value() == 'older':
            since = now().date() - timedelta(days=365)
            return queryset.filter(last_credit_at__lt=since)


@admin.register(Client)
class ClientAdmin(ExtraButtonsMixin, admin.ModelAdmin):
    list_display = ("full_name", "email", "phone",
                    "is_vip", "credits_count", "total_principal",
                    "last_credit_at", "avg_principal")
    search_fields = ("full_name", "email", "phone")
    list_filter = ("is_vip", TotalPrincipalFilter, LastCreditAtFilter, )
    inlines = [CreditInline]
    actions = ["mark_as_vip"]

    @button(label="Перерахувати метрики")
    def recalculate_metrics(self, request):
        #  logic here
        self.message_user(request, 'метрики перераховано')

    @admin.display(description="Кількість кредитів")
    def credits_count(self, client: Client):
        return client.credits.count()

    @admin.display(description="Сума кредитів")
    def total_principal(self, client: Client):
        return client.credits.aggregate(total=Sum("principal"))["total"] or 0

    @admin.display(description="Дата останнього кредиту")
    def last_credit_at(self, client: Client):
        return client.credits.aggregate(last=Max("issued_at"))["last"] or 0

    @admin.display(description="Середня сума кредиту")
    def avg_principal(self, client: Client):
        avg = client.credits.aggregate(avg=Avg("principal"))["avg"] or 0
        return f"{avg:.2f}"

    @admin.action(description="Позначити як VIP")
    def mark_as_vip(self, request, queryset):
        queryset.update(is_vip=True)


admin.site.register(Credit)
