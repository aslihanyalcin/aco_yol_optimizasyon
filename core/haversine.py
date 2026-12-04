"""İki koordinat arası kuş uçuşu mesafe (yedek yöntem)."""
from math import asin, cos, radians, sin, sqrt


def haversine(a, b):
    """a ve b: (enlem, boylam). Sonuç kilometre."""
    lat1, lon1, lat2, lon2 = map(radians, (*a, *b))
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371.0 * asin(sqrt(h))
