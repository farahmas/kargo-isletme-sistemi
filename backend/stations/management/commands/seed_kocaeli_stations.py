# -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand
from stations.models import Station


class Command(BaseCommand):
    help = "Kocaeli ilce merkezleri + Kocaeli Universitesi (Umuttepe) istasyonlarini ekler/gunceller."

    def handle(self, *args, **options):
        stations = [
            ("Basiskele", 40.7167, 29.9333),
            ("Cayirova", 40.8230, 29.3720),
            ("Darica", 40.7570, 29.3850),
            ("Derince", 40.7570, 29.8310),
            ("Dilovasi", 40.7920, 29.5350),
            ("Gebze", 40.8028, 29.4307),
            ("Golcuk", 40.7153, 29.8194),
            ("Izmit", 40.7667, 29.9167),
            ("Kandira", 41.0700, 30.1520),
            ("Karamursel", 40.6910, 29.6150),
            ("Kartepe", 40.7560, 30.0236),
            ("Korfez", 40.7660, 29.7830),
            ("Kocaeli Universitesi (Umuttepe)", 40.8230, 29.9210),
        ]

        yeni = 0
        guncellenen = 0

        for name, lat, lon in stations:
            _, created = Station.objects.update_or_create(
                name=name,
                defaults={"latitude": lat, "longitude": lon, "is_active": True},
            )
            if created:
                yeni += 1
            else:
                guncellenen += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed tamam. Yeni: {yeni}, Guncellenen: {guncellenen}, Toplam: {Station.objects.count()}"
            )
        )


