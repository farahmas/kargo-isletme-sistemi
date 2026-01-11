from django.db import models
import unicodedata


def to_ascii(s: str) -> str:
    if s is None:
        return s
    tr_map = str.maketrans(
        {
            "ı": "i",
            "İ": "I",
            "ş": "s",
            "Ş": "S",
            "ğ": "g",
            "Ğ": "G",
            "ü": "u",
            "Ü": "U",
            "ö": "o",
            "Ö": "O",
            "ç": "c",
            "Ç": "C",
        }
    )
    s = s.translate(tr_map)
    s = unicodedata.normalize("NFKD", s)
    s = s.encode("ascii", "ignore").decode("ascii")
    return s


class Station(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Istasyon Adi")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, verbose_name="Enlem")
    longitude = models.DecimalField(max_digits=9, decimal_places=6, verbose_name="Boylam")
    is_active = models.BooleanField(default=True, verbose_name="Aktif mi?")

    def save(self, *args, **kwargs):
        self.name = to_ascii(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
    
    

    
