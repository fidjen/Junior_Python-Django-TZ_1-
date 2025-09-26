from .models import Client
from rest_framework import serializers


class ClientSerializer(serializers.ModelSerializer):
    credits_count = serializers.IntegerField(read_only=True)
    total_principal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    last_credit_at = serializers.DateField(read_only=True)
    avg_principal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = Client
        fields = (
            'full_name',
            'credits_count',
            'total_principal',
            'last_credit_at',
            'avg_principal',
        )
