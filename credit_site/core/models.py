from django.db import models


class Client(models.Model):
    full_name = models.CharField(max_length=100, verbose_name="ПІБ")
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, verbose_name="Номер телефону")
    is_vip = models.BooleanField(default=False, verbose_name="VIP")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name


class Credit(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT"
        APPROVED = "APPROVED"
        ACTIVE = "ACTIVE"
        CLOSED = "CLOSED"
        DEFAULTED = "DEFAULTED"

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="credits")
    principal = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices)
    issued_at = models.DateField()

    def __str__(self):
        return f"{self.client.full_name} - {self.principal}"
