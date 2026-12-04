"""Streamlit arayüzü. Çalıştırma: streamlit run main.py"""
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from config import ACO_DEFAULTS as D
from core.ant_algorithm import run_aco
from core.matrix_utils import distance_matrix, get_coordinates, route_geometry
from data.coordinates import PLACES
from visual.plotting import convergence_figure, route_map

st.set_page_config(page_title="İstanbul Tur Rotası", layout="wide")
st.title("İstanbul Tarihi Mekanlar: ACO ile En Kısa Tur")


@st.cache_data(show_spinner="OpenStreetMap'ten veriler alınıyor (yaklaşık 20 sn)...")
def load_data():
    coords, fallback = get_coordinates(PLACES)
    matrix, source = distance_matrix(coords)
    return coords, fallback, matrix, source


@st.cache_data
def load_line(points):
    return route_geometry(points)


names = [p[0] for p in PLACES]
coords, fallback, dist, source = load_data()

if fallback:
    st.warning("Yedek (yaklaşık) koordinat kullanılan mekanlar: " + ", ".join(fallback))
if not source.startswith("OSRM"):
    st.warning("OSRM'e ulaşılamadı; mesafeler kuş uçuşu hesaplandı.")
if (fallback or not source.startswith("OSRM")) and st.button("Verileri yeniden al"):
    load_data.clear()
    st.rerun()

with st.sidebar:
    st.header("ACO parametreleri")
    n_ants = st.slider("Karınca sayısı", 5, 100, D["n_ants"])
    n_iter = st.slider("İterasyon sayısı", 10, 500, D["n_iter"])
    alpha = st.slider("α (feromon etkisi)", 0.1, 5.0, D["alpha"])
    beta = st.slider("β (mesafe etkisi)", 0.1, 8.0, D["beta"])
    rho = st.slider("Buharlaşma oranı", 0.05, 0.95, D["rho"])
    start = st.selectbox("Başlangıç noktası", range(len(names)), format_func=names.__getitem__)
    run = st.button("Algoritmayı başlat", type="primary")

with st.expander("Mekanlar ve koordinatlar"):
    st.dataframe(pd.DataFrame(coords, index=names, columns=["Enlem", "Boylam"]))
with st.expander(f"Mesafe matrisi (km) - {source}"):
    st.dataframe(pd.DataFrame(dist, index=names, columns=names).round(2))

if run:
    with st.spinner("Karıncalar yol arıyor..."):
        st.session_state.result = run_aco(dist, n_ants, n_iter, alpha, beta,
                                          rho, D["q"], start)

if "result" not in st.session_state:
    st.info("Parametreleri seçip 'Algoritmayı başlat' düğmesine basın.")
    st.stop()

tour, length, history = st.session_state.result
closed = tour + [tour[0]]
st.metric("Toplam tur mesafesi", f"{length:.2f} km")

left, right = st.columns([3, 2])
with left:
    line = load_line(tuple(coords[i] for i in closed))
    st_folium(route_map(names, coords, tour, line), height=550,
              use_container_width=True, returned_objects=[])
with right:
    st.subheader("Gezi sırası")
    st.dataframe(pd.DataFrame({
        "Durak": [names[i] for i in closed],
        "Önceki duraktan (km)": [0.0] + [round(dist[a, b], 2) for a, b in zip(closed, closed[1:])],
    }), hide_index=True)

st.pyplot(convergence_figure(history))
