"""Harita ve yakınsama grafikleri."""
import folium
import matplotlib.pyplot as plt


def route_map(names, coords, tour, line):
    """OpenStreetMap üzerinde numaralı duraklar ve rota."""
    m = folium.Map(tiles="OpenStreetMap")
    folium.PolyLine(line, color="#d62728", weight=4, opacity=0.8).add_to(m)
    for order, idx in enumerate(tour, start=1):
        icon = folium.DivIcon(
            icon_size=(26, 26), icon_anchor=(13, 13),
            html=f'<div style="background:{"#2ca02c" if order == 1 else "#1f77b4"};'
                 'color:white;border-radius:50%;width:26px;height:26px;'
                 f'line-height:26px;text-align:center;font-weight:bold">{order}</div>')
        folium.Marker(coords[idx], icon=icon, tooltip=f"{order}. {names[idx]}").add_to(m)
    m.fit_bounds(coords)
    return m


def convergence_figure(history):
    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.plot(range(1, len(history) + 1), history)
    ax.set_xlabel("İterasyon")
    ax.set_ylabel("En kısa mesafe (km)")
    ax.set_title("ACO yakınsama grafiği")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig
