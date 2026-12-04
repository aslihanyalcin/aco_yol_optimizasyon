"""Karınca Kolonisi Optimizasyonu (ACO) ile gezgin satıcı problemi."""
import numpy as np


def tour_length(tour, dist):
    """Başlangıca dönüş dahil toplam tur uzunluğu."""
    return sum(dist[tour[i], tour[(i + 1) % len(tour)]] for i in range(len(tour)))


def run_aco(dist, n_ants=30, n_iter=150, alpha=1.0, beta=3.0,
            rho=0.5, q=100.0, start=0, seed=None):
    """
    alpha: feromonun etkisi, beta: yakınlığın etkisi,
    rho: buharlaşma oranı, q: bırakılan feromon miktarı.
    Dönüş: en iyi tur, uzunluğu, her iterasyon sonundaki en iyi uzunluk.
    """
    rng = np.random.default_rng(seed)
    n = len(dist)
    eta = 1.0 / np.maximum(dist, 1e-6)      # sezgisel bilgi: yakın olan çekici
    pheromone = np.ones((n, n))
    best_tour, best_len, history = None, np.inf, []

    for _ in range(n_iter):
        tours = []
        for _ in range(n_ants):
            tour = [start]
            unvisited = [i for i in range(n) if i != start]
            while unvisited:
                i = tour[-1]
                weight = pheromone[i, unvisited] ** alpha * eta[i, unvisited] ** beta
                total = weight.sum()
                prob = weight / total if total > 0 else None
                nxt = int(rng.choice(unvisited, p=prob))
                tour.append(nxt)
                unvisited.remove(nxt)
            length = tour_length(tour, dist)
            tours.append((tour, length))
            if length < best_len:
                best_tour, best_len = tour, length

        pheromone *= (1 - rho)              # buharlaşma
        # Yol mesafesi tek yönler nedeniyle asimetrik olabilir: yalnız i->j güncellenir
        for tour, length in tours + [(best_tour, best_len)]:   # + elit karınca
            for k in range(n):
                pheromone[tour[k], tour[(k + 1) % n]] += q / length
        pheromone = np.maximum(pheromone, 1e-10)
        history.append(float(best_len))

    return best_tour, float(best_len), history
