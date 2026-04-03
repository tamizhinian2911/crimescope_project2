from django.core.management.base import BaseCommand
from data_pipeline.load_dataset import load_dataset


class Command(BaseCommand):
    help = 'Load Chicago Crime CSV into MySQL and MongoDB'

    def add_arguments(self, parser):
        parser.add_argument('--csv',  type=str, default='data_pipeline/chicago_crime.csv')
        parser.add_argument('--rows', type=int, default=50000)

    def handle(self, *args, **kwargs):
        load_dataset(kwargs['csv'], max_rows=kwargs['rows'])
        self.stdout.write(self.style.SUCCESS('Dataset loaded into MySQL + MongoDB!'))