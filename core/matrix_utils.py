"""OpenStreetMap servisleri: Nominatim (koordinat) ve OSRM (yol mesafesi)."""
import time

import numpy as np
import requests

from config import NOMINATIM_URL, OSRM_URL, USER_AGENT
from core.haversine import haversine

HEADERS = {"User-Agent": USER_AGENT}


def get_coordinates(places):
    """Her mekan için (enlem, boylam) alır. Dönüş: koordinatlar, yedeğe düşen adlar."""
    coords, fallback = [], []
    for name, query, lat, lon in places:
        try:
            r = requests.get(NOMINATIM_URL, headers=HEADERS, timeout=10,
                             params={"q": query, "format": "json", "limit": 1})
            r.raise_for_status()
            hit = r.json()[0]
            coords.append((float(hit["lat"]), float(hit["lon"])))
        except (requests.RequestException, IndexError, KeyError, ValueError):
            coords.append((lat, lon))
            fallback.append(name)
        time.sleep(1.1)  # Nominatim kuralı: saniyede en fazla 1 istek
    return coords, fallback


def _osrm_points(coords):
    # OSRM sırası: boylam,enlem
    return ";".join(f"{lon},{lat}" for lat, lon in coords)


def distance_matrix(coords):
    """Sürüş mesafesi matrisi (km). OSRM'e erişilemezse kuş uçuşu kullanılır."""
    try:
        r = requests.get(f"{OSRM_URL}/table/v1/driving/{_osrm_points(coords)}",
                         headers=HEADERS, params={"annotations": "distance"}, timeout=30)
        r.raise_for_status()
        matrix = np.array(r.json()["distances"], dtype=float) / 1000
        if np.isnan(matrix).any():
            raise ValueError("Bazı noktalar arasında yol bulunamadı")
        return matrix, "OSRM sürüş mesafesi"
    except (requests.RequestException, KeyError, ValueError):
        matrix = np.array([[haversine(a, b) for b in coords] for a in coords])
        return matrix, "Kuş uçuşu (yedek)"


def route_geometry(ordered_coords):
    """Sıralı noktalar için gerçek yol çizgisi. Başarısız olursa düz çizgi döner."""
    try:
        r = requests.get(f"{OSRM_URL}/route/v1/driving/{_osrm_points(ordered_coords)}",
                         headers=HEADERS, timeout=30,
                         params={"overview": "full", "geometries": "geojson"})
        r.raise_for_status()
        line = r.json()["routes"][0]["geometry"]["coordinates"]
        return [(lat, lon) for lon, lat in line]
    except (requests.RequestException, KeyError, IndexError, ValueError):
        return list(ordered_coords)
