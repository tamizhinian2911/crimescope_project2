from django.core.management.base import BaseCommand
from analysis.random_forest import train_model, run_predictions


class Command(BaseCommand):
    help = 'Train Random Forest and run predictions'

    def add_arguments(self, parser):
        parser.add_argument('--train-only',   action='store_true')
        parser.add_argument('--predict-only', action='store_true')
        parser.add_argument('--limit',        type=int, default=30000)

    def handle(self, *args, **kwargs):
        if not kwargs['predict_only']:
            train_model(limit=kwargs['limit'])
        if not kwargs['train_only']:
            run_predictions(limit=kwargs['limit'])
        self.stdout.write(self.style.SUCCESS('Done!'))