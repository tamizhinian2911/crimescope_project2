from django.core.management.base import BaseCommand
from analysis.st_dbscan import run_stdbscan


class Command(BaseCommand):
    help = 'Run ST-DBSCAN spatio-temporal clustering'

    def add_arguments(self, parser):
        parser.add_argument('--eps1',        type=float, default=0.5)
        parser.add_argument('--eps2',        type=float, default=24)
        parser.add_argument('--min-samples', type=int,   default=5)
        parser.add_argument('--limit',       type=int,   default=10000)

    def handle(self, *args, **kwargs):
        run_stdbscan(
            eps1=kwargs['eps1'],
            eps2=kwargs['eps2'],
            min_samples=kwargs['min_samples'],
            limit=kwargs['limit'],
        )
        self.stdout.write(self.style.SUCCESS('ST-DBSCAN clustering complete!'))