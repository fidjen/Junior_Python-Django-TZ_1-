from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random
from core.models import Client, Credit

STATUSES = [s[0] for s in Credit.Status.choices]

class Command(BaseCommand):
    help = "Generate test clients and credits"

    def add_arguments(self, parser):
        parser.add_argument("--clients", type=int, default=10)
        parser.add_argument("--credits", type=int, default=30)

    def handle(self, *args, **options):
        n_clients = options["clients"]
        n_credits = options["credits"]
        clients = []
        for i in range(n_clients):
            c = Client.objects.create(
                full_name=f"Client {i+1}",
                email=f"client{i+1}@example.com",
                phone=f"+38099{1000000 + i}",
            )
            clients.append(c)
        # create credits
        for i in range(n_credits):
            client = random.choice(clients)
            principal = random.randint(1000, 50000)
            status = random.choice(STATUSES)
            issued_at = timezone.now().date() - timedelta(days=random.randint(0, 800))
            Credit.objects.create(client=client, principal=principal, status=status, issued_at=issued_at)
        self.stdout.write(self.style.SUCCESS("Test data generated"))
