import streamlit as st
import pandas as pd
import numpy as np
import os
import datetime

st.set_page_config(page_title="Simulador Monte Carlo Predictivo Ultra Pro 2026/2027", layout="wide")

ARCH_HISTORIAL = "registro_pronosticos.csv"

# ==============================================================================
# 1. BASE DE DATOS Y FEEDS AUTOMÁTICOS (100% COBERTURA DE EQUIPOS Y NOMBRES REALES)
# ==============================================================================

# Ligas que extraen automáticamente a todos sus equipos en tiempo real desde servidor CSV
LIGAS_AUTO = {
    "🏴󠁧󠁢󠁥󠁮󠁧U+E007F Premier League (2026/27)": "https://www.football-data.co.uk/mmz4281/2627/E0.csv",
    "🇪🇸 LaLiga Española (2026/27)": "https://www.football-data.co.uk/mmz4281/2627/SP1.csv",
    "🇮🇹 Serie A (2026/27)": "https://www.football-data.co.uk/mmz4281/2627/I1.csv",
    "🇩🇪 Bundesliga (2026/27)": "https://www.football-data.co.uk/mmz4281/2627/D1.csv",
    "🇫🇷 Ligue 1 (2026/27)": "https://www.football-data.co.uk/mmz4281/2627/F1.csv"
}
# ==============================================================================
# --- BOTÓN PARA LIMPIAR CACHÉ Y ACTUALIZAR DATOS ---
# ==============================================================================
if st.button("🔄 Limpiar Caché y Actualizar Datos"):
    st.cache_data.clear() # Borra la memoria temporal de Streamlit
    st.success("¡Caché limpiada correctamente! Recargando datos...")
    st.rerun() # Refresca la aplicación al instante


# Base estática completa restaurada al 100%
LIGAS_ESTATICAS = {
    "🇲🇽 Liga MX (2026/27)": {
        "Club America": {"pj": 10, "gf": 1.67, "gc": 0.33, "gf1t": 0.80, "corners": 5.8, "tarjetas": 2.1, "remates_arco": 5.6},
        "Club Tijuana": {"pj": 10, "gf": 1.33, "gc": 0.33, "gf1t": 0.60, "corners": 4.7, "tarjetas": 2.5, "remates_arco": 3.8},
        "Toluca": {"pj": 10, "gf": 2.00, "gc": 1.00, "gf1t": 0.90, "corners": 5.7, "tarjetas": 2.1, "remates_arco": 5.7},
        "UNAM Pumas": {"pj": 10, "gf": 2.33, "gc": 1.67, "gf1t": 1.00, "corners": 5.3, "tarjetas": 2.4, "remates_arco": 4.6},
        "Monterrey": {"pj": 10, "gf": 2.00, "gc": 1.33, "gf1t": 0.85, "corners": 5.6, "tarjetas": 2.2, "remates_arco": 5.8},
        "Cruz Azul": {"pj": 10, "gf": 2.33, "gc": 2.00, "gf1t": 1.10, "corners": 5.9, "tarjetas": 2.0, "remates_arco": 5.3},
        "Queretaro": {"pj": 10, "gf": 1.67, "gc": 1.33, "gf1t": 0.70, "corners": 4.2, "tarjetas": 2.5, "remates_arco": 3.5},
        "Necaxa": {"pj": 10, "gf": 1.67, "gc": 1.67, "gf1t": 0.70, "corners": 4.4, "tarjetas": 2.5, "remates_arco": 3.9},
        "Atlas": {"pj": 10, "gf": 1.33, "gc": 1.33, "gf1t": 0.55, "corners": 4.5, "tarjetas": 2.7, "remates_arco": 4.0},
        "Atlante": {"pj": 10, "gf": 1.67, "gc": 1.67, "gf1t": 0.65, "corners": 4.3, "tarjetas": 2.6, "remates_arco": 3.4},
        "Puebla": {"pj": 10, "gf": 1.00, "gc": 1.00, "gf1t": 0.45, "corners": 4.2, "tarjetas": 2.6, "remates_arco": 3.7},
        "Guadalajara Chivas": {"pj": 10, "gf": 0.67, "gc": 1.00, "gf1t": 0.30, "corners": 5.2, "tarjetas": 2.4, "remates_arco": 4.9},
        "Pachuca": {"pj": 10, "gf": 1.33, "gc": 1.00, "gf1t": 0.60, "corners": 5.5, "tarjetas": 2.2, "remates_arco": 4.5},
        "Club Leon": {"pj": 10, "gf": 1.00, "gc": 1.33, "gf1t": 0.45, "corners": 4.9, "tarjetas": 2.6, "remates_arco": 4.4},
        "Atl San Luis": {"pj": 10, "gf": 1.33, "gc": 1.67, "gf1t": 0.55, "corners": 4.6, "tarjetas": 2.3, "remates_arco": 4.0},
        "Tigres UANL": {"pj": 10, "gf": 1.67, "gc": 2.67, "gf1t": 0.80, "corners": 5.4, "tarjetas": 2.3, "remates_arco": 5.4},
        "Santos Laguna": {"pj": 10, "gf": 0.67, "gc": 2.33, "gf1t": 0.25, "corners": 4.6, "tarjetas": 2.4, "remates_arco": 4.1},
        "Juarez": {"pj": 10, "gf": 0.33, "gc": 2.33, "gf1t": 0.15, "corners": 4.3, "tarjetas": 2.8, "remates_arco": 3.6},
        "Mazatlán FC": {"pj": 10, "gf": 1.10, "gc": 1.60, "gf1t": 0.45, "corners": 4.7, "tarjetas": 2.4, "remates_arco": 3.4}
    },
    "🇺🇸 MLS (Estados Unidos - 30 Equipos)": {
        "Inter Miami": {"pj": 10, "gf": 2.20, "gc": 1.25, "gf1t": 1.05, "corners": 5.0, "tarjetas": 2.0, "remates_arco": 5.8},
        "Los Angeles FC": {"pj": 10, "gf": 1.90, "gc": 1.20, "gf1t": 0.85, "corners": 5.9, "tarjetas": 2.2, "remates_arco": 5.2},
        "LA Galaxy": {"pj": 10, "gf": 1.85, "gc": 1.30, "gf1t": 0.80, "corners": 5.4, "tarjetas": 2.1, "remates_arco": 5.0},
        "Columbus Crew": {"pj": 10, "gf": 2.00, "gc": 1.15, "gf1t": 0.90, "corners": 5.6, "tarjetas": 1.9, "remates_arco": 5.4},
        "Seattle Sounders": {"pj": 10, "gf": 1.60, "gc": 1.10, "gf1t": 0.65, "corners": 5.2, "tarjetas": 2.0, "remates_arco": 4.6},
        "FC Cincinnati": {"pj": 10, "gf": 1.75, "gc": 1.15, "gf1t": 0.75, "corners": 5.3, "tarjetas": 2.0, "remates_arco": 4.8},
        "Atlanta United": {"pj": 10, "gf": 1.65, "gc": 1.35, "gf1t": 0.70, "corners": 5.1, "tarjetas": 2.2, "remates_arco": 4.5},
        "New York City FC": {"pj": 10, "gf": 1.55, "gc": 1.25, "gf1t": 0.65, "corners": 5.2, "tarjetas": 2.1, "remates_arco": 4.4},
        "New York Red Bulls": {"pj": 10, "gf": 1.60, "gc": 1.20, "gf1t": 0.70, "corners": 5.5, "tarjetas": 2.3, "remates_arco": 4.3},
        "Philadelphia Union": {"pj": 10, "gf": 1.70, "gc": 1.25, "gf1t": 0.72, "corners": 5.1, "tarjetas": 2.1, "remates_arco": 4.6},
        "Orlando City": {"pj": 10, "gf": 1.65, "gc": 1.30, "gf1t": 0.68, "corners": 5.0, "tarjetas": 2.0, "remates_arco": 4.5},
        "Nashville SC": {"pj": 10, "gf": 1.40, "gc": 1.15, "gf1t": 0.55, "corners": 4.8, "tarjetas": 1.9, "remates_arco": 4.0},
        "New England Revolution": {"pj": 10, "gf": 1.50, "gc": 1.40, "gf1t": 0.60, "corners": 5.0, "tarjetas": 2.2, "remates_arco": 4.2},
        "Toronto FC": {"pj": 10, "gf": 1.35, "gc": 1.50, "gf1t": 0.55, "corners": 4.6, "tarjetas": 2.1, "remates_arco": 3.9},
        "CF Montréal": {"pj": 10, "gf": 1.40, "gc": 1.45, "gf1t": 0.58, "corners": 4.7, "tarjetas": 2.2, "remates_arco": 4.0},
        "DC United": {"pj": 10, "gf": 1.45, "gc": 1.55, "gf1t": 0.60, "corners": 4.9, "tarjetas": 2.4, "remates_arco": 4.1},
        "Charlotte FC": {"pj": 10, "gf": 1.38, "gc": 1.30, "gf1t": 0.55, "corners": 4.8, "tarjetas": 2.0, "remates_arco": 3.9},
        "Chicago Fire": {"pj": 10, "gf": 1.30, "gc": 1.60, "gf1t": 0.50, "corners": 4.5, "tarjetas": 2.3, "remates_arco": 3.8},
        "St. Louis City SC": {"pj": 10, "gf": 1.55, "gc": 1.45, "gf1t": 0.65, "corners": 5.2, "tarjetas": 2.2, "remates_arco": 4.3},
        "Minnesota United": {"pj": 10, "gf": 1.50, "gc": 1.35, "gf1t": 0.62, "corners": 4.9, "tarjetas": 2.0, "remates_arco": 4.2},
        "Houston Dynamo": {"pj": 10, "gf": 1.42, "gc": 1.30, "gf1t": 0.58, "corners": 4.8, "tarjetas": 2.1, "remates_arco": 4.0},
        "Sporting Kansas City": {"pj": 10, "gf": 1.45, "gc": 1.50, "gf1t": 0.60, "corners": 5.0, "tarjetas": 2.0, "remates_arco": 4.1},
        "Real Salt Lake": {"pj": 10, "gf": 1.60, "gc": 1.35, "gf1t": 0.68, "corners": 5.1, "tarjetas": 2.1, "remates_arco": 4.4},
        "Colorado Rapids": {"pj": 10, "gf": 1.50, "gc": 1.40, "gf1t": 0.62, "corners": 5.0, "tarjetas": 2.0, "remates_arco": 4.2},
        "Portland Timbers": {"pj": 10, "gf": 1.65, "gc": 1.50, "gf1t": 0.70, "corners": 5.3, "tarjetas": 2.2, "remates_arco": 4.5},
        "Vancouver Whitecaps": {"pj": 10, "gf": 1.48, "gc": 1.30, "gf1t": 0.60, "corners": 4.8, "tarjetas": 1.9, "remates_arco": 4.1},
        "San Jose Earthquakes": {"pj": 10, "gf": 1.35, "gc": 1.65, "gf1t": 0.52, "corners": 4.6, "tarjetas": 2.3, "remates_arco": 3.8},
        "Austin FC": {"pj": 10, "gf": 1.30, "gc": 1.40, "gf1t": 0.50, "corners": 4.7, "tarjetas": 2.0, "remates_arco": 3.7},
        "FC Dallas": {"pj": 10, "gf": 1.40, "gc": 1.38, "gf1t": 0.58, "corners": 4.8, "tarjetas": 2.1, "remates_arco": 3.9},
        "San Diego FC": {"pj": 10, "gf": 1.35, "gc": 1.35, "gf1t": 0.55, "corners": 4.6, "tarjetas": 2.0, "remates_arco": 3.8}
    },
    "🇭🇳 Liga Nacional (Honduras 2026/27)": {
        "Real Espana": {"pj": 10, "gf": 2.50, "gc": 0.00, "gf1t": 1.00, "corners": 5.5, "tarjetas": 2.3, "remates_arco": 5.0},
        "Olimpia": {"pj": 10, "gf": 2.50, "gc": 0.50, "gf1t": 1.10, "corners": 5.8, "tarjetas": 2.4, "remates_arco": 5.8},
        "Marathon": {"pj": 10, "gf": 1.00, "gc": 0.50, "gf1t": 0.50, "corners": 4.8, "tarjetas": 2.7, "remates_arco": 4.4},
        "Olancho": {"pj": 10, "gf": 1.00, "gc": 0.50, "gf1t": 0.50, "corners": 4.4, "tarjetas": 2.8, "remates_arco": 3.9},
        "Motagua": {"pj": 10, "gf": 1.50, "gc": 1.00, "gf1t": 0.60, "corners": 5.0, "tarjetas": 2.6, "remates_arco": 5.1},
        "Estrella Roja": {"pj": 10, "gf": 1.00, "gc": 0.50, "gf1t": 0.50, "corners": 4.0, "tarjetas": 2.9, "remates_arco": 3.8},
        "Atletico Independiente": {"pj": 10, "gf": 1.00, "gc": 1.00, "gf1t": 0.40, "corners": 3.9, "tarjetas": 3.0, "remates_arco": 3.5},
        "Genesis": {"pj": 10, "gf": 1.00, "gc": 1.00, "gf1t": 0.40, "corners": 4.1, "tarjetas": 2.8, "remates_arco": 3.6},
        "UPNFM": {"pj": 10, "gf": 0.50, "gc": 1.50, "gf1t": 0.25, "corners": 3.8, "tarjetas": 2.9, "remates_arco": 3.6},
        "Platense": {"pj": 10, "gf": 0.50, "gc": 2.00, "gf1t": 0.20, "corners": 3.7, "tarjetas": 3.1, "remates_arco": 3.7},
        "Choloma": {"pj": 10, "gf": 0.50, "gc": 2.00, "gf1t": 0.20, "corners": 3.6, "tarjetas": 3.2, "remates_arco": 3.3},
        "Juticalpa": {"pj": 10, "gf": 0.50, "gc": 3.00, "gf1t": 0.15, "corners": 3.5, "tarjetas": 3.0, "remates_arco": 3.5},
        "CD Victoria": {"pj": 10, "gf": 1.25, "gc": 1.45, "gf1t": 0.50, "corners": 4.5, "tarjetas": 2.7, "remates_arco": 3.7},
        "Real Sociedad": {"pj": 10, "gf": 1.05, "gc": 1.60, "gf1t": 0.40, "corners": 4.0, "tarjetas": 2.6, "remates_arco": 3.3}
    },
    "🇸🇦 Saudi Professional League (2026/27)": {
        "Al Hilal": {"pj": 10, "gf": 2.30, "gc": 0.80, "gf1t": 1.10, "corners": 6.2, "tarjetas": 1.9, "remates_arco": 7.1},
        "Al Ettifaq": {"pj": 10, "gf": 1.45, "gc": 1.25, "gf1t": 0.60, "corners": 4.8, "tarjetas": 2.3, "remates_arco": 4.3},
        "Al Ittihad": {"pj": 10, "gf": 1.95, "gc": 1.10, "gf1t": 0.90, "corners": 5.6, "tarjetas": 2.4, "remates_arco": 4.8},
        "Al Shabab": {"pj": 10, "gf": 1.50, "gc": 1.30, "gf1t": 0.65, "corners": 4.9, "tarjetas": 2.4, "remates_arco": 3.7},
        "Al Ahli SC": {"pj": 10, "gf": 1.85, "gc": 1.15, "gf1t": 0.85, "corners": 5.5, "tarjetas": 2.2, "remates_arco": 5.2},
        "Al Nassr": {"pj": 10, "gf": 2.20, "gc": 1.00, "gf1t": 1.05, "corners": 6.0, "tarjetas": 2.1, "remates_arco": 6.0},
        "Neom SC": {"pj": 10, "gf": 1.30, "gc": 1.40, "gf1t": 0.50, "corners": 4.4, "tarjetas": 2.3, "remates_arco": 4.9},
        "Al-Qadisiya": {"pj": 10, "gf": 2.28, "gc": 1.14, "gf1t": 1.05, "corners": 6.0, "tarjetas": 2.3, "remates_arco": 5.5},
        "Al-Kholood Club": {"pj": 10, "gf": 1.71, "gc": 1.42, "gf1t": 0.75, "corners": 4.8, "tarjetas": 2.5, "remates_arco": 4.2},
        "Al Draih": {"pj": 10, "gf": 1.00, "gc": 0.71, "gf1t": 0.45, "corners": 4.2, "tarjetas": 2.3, "remates_arco": 3.5},
        "Al-Hazm": {"pj": 10, "gf": 1.00, "gc": 1.28, "gf1t": 0.40, "corners": 4.1, "tarjetas": 2.6, "remates_arco": 3.4},
        "Al-Riyadh": {"pj": 10, "gf": 1.14, "gc": 2.28, "gf1t": 0.50, "corners": 4.3, "tarjetas": 2.5, "remates_arco": 3.6},
        "Al-Fayha": {"pj": 10, "gf": 1.00, "gc": 1.57, "gf1t": 0.40, "corners": 4.0, "tarjetas": 2.4, "remates_arco": 3.3},
        "Al Khaleej Club": {"pj": 10, "gf": 0.43, "gc": 1.42, "gf1t": 0.20, "corners": 3.8, "tarjetas": 2.6, "remates_arco": 2.9},
        "Al-Fateh": {"pj": 10, "gf": 0.57, "gc": 1.57, "gf1t": 0.25, "corners": 4.2, "tarjetas": 2.4, "remates_arco": 3.1},
        "Al-Taawoun FC": {"pj": 10, "gf": 0.43, "gc": 1.71, "gf1t": 0.20, "corners": 4.1, "tarjetas": 2.3, "remates_arco": 3.0},
        "Al-Okhdood": {"pj": 10, "gf": 0.80, "gc": 1.65, "gf1t": 0.35, "corners": 4.0, "tarjetas": 2.5, "remates_arco": 3.2},
        "Damac FC": {"pj": 10, "gf": 1.10, "gc": 1.60, "gf1t": 0.45, "corners": 4.3, "tarjetas": 2.4, "remates_arco": 3.5},
        "Al-Raed": {"pj": 10, "gf": 0.90, "gc": 1.75, "gf1t": 0.40, "corners": 4.1, "tarjetas": 2.6, "remates_arco": 3.3}
    },
    "🇪🇺 UEFA Champions League (2026/27 - 36 Equipos)": {
        "PSG": {"pj": 3, "gf": 4.67, "gc": 1.67, "gf1t": 2.10, "corners": 6.8, "tarjetas": 1.7, "remates_arco": 6.5},
        "Aston Villa": {"pj": 3, "gf": 4.00, "gc": 1.00, "gf1t": 1.80, "corners": 6.2, "tarjetas": 1.8, "remates_arco": 6.0},
        "Liverpool": {"pj": 3, "gf": 4.00, "gc": 2.33, "gf1t": 1.80, "corners": 7.0, "tarjetas": 1.6, "remates_arco": 6.3},
        "Real Madrid": {"pj": 3, "gf": 3.33, "gc": 1.67, "gf1t": 1.50, "corners": 6.5, "tarjetas": 1.7, "remates_arco": 6.6},
        "Betis": {"pj": 3, "gf": 2.33, "gc": 1.33, "gf1t": 1.05, "corners": 5.5, "tarjetas": 2.2, "remates_arco": 4.5},
        "Stuttgart": {"pj": 3, "gf": 2.33, "gc": 0.67, "gf1t": 1.05, "corners": 5.8, "tarjetas": 1.9, "remates_arco": 5.0},
        "Arsenal": {"pj": 3, "gf": 2.00, "gc": 0.67, "gf1t": 0.90, "corners": 6.8, "tarjetas": 1.6, "remates_arco": 6.2},
        "Barcelona": {"pj": 3, "gf": 3.67, "gc": 2.00, "gf1t": 1.65, "corners": 6.7, "tarjetas": 1.9, "remates_arco": 6.5},
        "Como": {"pj": 3, "gf": 3.33, "gc": 1.67, "gf1t": 1.50, "corners": 5.2, "tarjetas": 2.3, "remates_arco": 4.2},
        "Ciudad de Manchester": {"pj": 3, "gf": 3.00, "gc": 1.67, "gf1t": 1.35, "corners": 7.4, "tarjetas": 1.4, "remates_arco": 6.9},
        "Club Brujas KV": {"pj": 3, "gf": 3.00, "gc": 2.00, "gf1t": 1.35, "corners": 5.0, "tarjetas": 2.4, "remates_arco": 4.0},
        "Sporting CP": {"pj": 3, "gf": 2.33, "gc": 1.33, "gf1t": 1.05, "corners": 5.4, "tarjetas": 2.2, "remates_arco": 4.6},
        "Dortmund": {"pj": 3, "gf": 1.67, "gc": 1.33, "gf1t": 0.75, "corners": 5.9, "tarjetas": 2.0, "remates_arco": 5.5},
        "Bayern de Múnich": {"pj": 3, "gf": 3.33, "gc": 1.67, "gf1t": 1.50, "corners": 7.2, "tarjetas": 1.5, "remates_arco": 6.8},
        "AS Roma": {"pj": 3, "gf": 2.67, "gc": 1.67, "gf1t": 1.20, "corners": 5.5, "tarjetas": 2.3, "remates_arco": 4.6},
        "Atl. Madrid": {"pj": 3, "gf": 1.33, "gc": 1.00, "gf1t": 0.60, "corners": 5.3, "tarjetas": 2.4, "remates_arco": 4.4},
        "Shakhtar Donetsk": {"pj": 3, "gf": 1.33, "gc": 1.00, "gf1t": 0.60, "corners": 4.6, "tarjetas": 2.5, "remates_arco": 3.8},
        "PSV": {"pj": 3, "gf": 0.67, "gc": 0.67, "gf1t": 0.30, "corners": 4.8, "tarjetas": 2.2, "remates_arco": 3.9},
        "Villarreal": {"pj": 3, "gf": 2.67, "gc": 2.67, "gf1t": 1.20, "corners": 5.2, "tarjetas": 2.5, "remates_arco": 4.3},
        "Manchester United": {"pj": 3, "gf": 1.67, "gc": 2.00, "gf1t": 0.75, "corners": 5.8, "tarjetas": 2.0, "remates_arco": 4.9},
        "Inter": {"pj": 3, "gf": 1.67, "gc": 2.00, "gf1t": 0.75, "corners": 5.0, "tarjetas": 2.1, "remates_arco": 4.1},
        "Nápoles": {"pj": 3, "gf": 1.67, "gc": 2.33, "gf1t": 0.75, "corners": 5.4, "tarjetas": 2.3, "remates_arco": 4.5},
        "Galatasaray": {"pj": 3, "gf": 2.00, "gc": 3.00, "gf1t": 0.90, "corners": 6.2, "tarjetas": 2.5, "remates_arco": 5.7},
        "LASK": {"pj": 3, "gf": 2.00, "gc": 3.00, "gf1t": 0.90, "corners": 4.2, "tarjetas": 2.6, "remates_arco": 3.4},
        "Sabah FC": {"pj": 3, "gf": 1.00, "gc": 2.00, "gf1t": 0.45, "corners": 4.0, "tarjetas": 2.7, "remates_arco": 3.2},
        "Feyenoord": {"pj": 3, "gf": 1.33, "gc": 2.67, "gf1t": 0.60, "corners": 4.8, "tarjetas": 2.4, "remates_arco": 3.8},
        "Lente": {"pj": 3, "gf": 1.00, "gc": 2.33, "gf1t": 0.45, "corners": 4.1, "tarjetas": 2.5, "remates_arco": 3.3},
        "Bodo/Glimt": {"pj": 3, "gf": 1.33, "gc": 3.00, "gf1t": 0.60, "corners": 4.3, "tarjetas": 2.6, "remates_arco": 3.5},
        "AEK Atenas": {"pj": 3, "gf": 1.00, "gc": 2.67, "gf1t": 0.45, "corners": 4.0, "tarjetas": 2.8, "remates_arco": 3.1},
        "RB Leipzig": {"pj": 3, "gf": 1.00, "gc": 2.67, "gf1t": 0.45, "corners": 5.0, "tarjetas": 2.2, "remates_arco": 4.0},
        "Fenerbahçe": {"pj": 3, "gf": 1.00, "gc": 3.00, "gf1t": 0.45, "corners": 4.5, "tarjetas": 2.6, "remates_arco": 3.6},
        "Slavia Praga": {"pj": 3, "gf": 1.33, "gc": 2.33, "gf1t": 0.60, "corners": 4.2, "tarjetas": 2.5, "remates_arco": 3.4},
        "Vikingo": {"pj": 3, "gf": 1.67, "gc": 3.00, "gf1t": 0.75, "corners": 4.4, "tarjetas": 2.7, "remates_arco": 3.7},
        "FC Porto": {"pj": 3, "gf": 0.67, "gc": 2.00, "gf1t": 0.30, "corners": 6.1, "tarjetas": 2.1, "remates_arco": 5.4},
        "Lille": {"pj": 3, "gf": 1.33, "gc": 3.33, "gf1t": 0.60, "corners": 4.5, "tarjetas": 2.6, "remates_arco": 3.6},
        "Slovan Bratislava": {"pj": 3, "gf": 0.33, "gc": 4.33, "gf1t": 0.15, "corners": 3.5, "tarjetas": 2.9, "remates_arco": 2.5}    },
    "🇪🇺 UEFA Europa League (2026/27 - 36 equipos)": {
        "Benfica": {"pj": 3, "gf": 3.33, "gc": 0.67, "gf1t": 1.50, "corners": 6.5, "tarjetas": 1.8, "remates_arco": 6.0},
        "Bayer Leverkusen": {"pj": 3, "gf": 2.67, "gc": 0.00, "gf1t": 1.20, "corners": 6.2, "tarjetas": 1.9, "remates_arco": 5.8},
        "Bournemouth": {"pj": 3, "gf": 2.67, "gc": 0.33, "gf1t": 1.20, "corners": 5.8, "tarjetas": 2.0, "remates_arco": 5.2},
        "Ferencvaros": {"pj": 3, "gf": 3.00, "gc": 1.00, "gf1t": 1.35, "corners": 5.0, "tarjetas": 2.2, "remates_arco": 4.4},
        "Olympiacos Piraeus": {"pj": 3, "gf": 1.33, "gc": 0.33, "gf1t": 0.60, "corners": 4.8, "tarjetas": 2.1, "remates_arco": 4.1},
        "Unión Real SG": {"pj": 3, "gf": 2.67, "gc": 0.33, "gf1t": 1.20, "corners": 5.2, "tarjetas": 2.0, "remates_arco": 4.6},
        "Juventus": {"pj": 3, "gf": 3.00, "gc": 1.00, "gf1t": 1.35, "corners": 6.0, "tarjetas": 1.9, "remates_arco": 5.5},
        "Besiktas": {"pj": 3, "gf": 3.00, "gc": 1.67, "gf1t": 1.35, "corners": 5.6, "tarjetas": 2.3, "remates_arco": 4.9},
        "Sunderland": {"pj": 3, "gf": 1.33, "gc": 0.67, "gf1t": 0.60, "corners": 4.9, "tarjetas": 2.2, "remates_arco": 4.2},
        "AZ Alkmaar": {"pj": 3, "gf": 2.00, "gc": 0.67, "gf1t": 0.90, "corners": 5.3, "tarjetas": 2.1, "remates_arco": 4.7},
        "Omonia": {"pj": 3, "gf": 1.67, "gc": 1.33, "gf1t": 0.75, "corners": 4.5, "tarjetas": 2.4, "remates_arco": 3.8},
        "OL Lyon": {"pj": 3, "gf": 1.67, "gc": 2.00, "gf1t": 0.75, "corners": 5.7, "tarjetas": 2.1, "remates_arco": 5.0},
        "Rennes": {"pj": 3, "gf": 1.33, "gc": 1.00, "gf1t": 0.60, "corners": 5.1, "tarjetas": 2.3, "remates_arco": 4.3},
        "Real Sociedad": {"pj": 3, "gf": 2.67, "gc": 1.00, "gf1t": 1.20, "corners": 5.5, "tarjetas": 2.1, "remates_arco": 4.5},
        "Palacio de Cristal": {"pj": 3, "gf": 2.67, "gc": 1.67, "gf1t": 1.20, "corners": 5.2, "tarjetas": 2.2, "remates_arco": 4.4},
        "Esparta Praga": {"pj": 3, "gf": 2.00, "gc": 1.00, "gf1t": 0.90, "corners": 4.8, "tarjetas": 2.4, "remates_arco": 4.0},
        "Levski Sofía": {"pj": 3, "gf": 1.00, "gc": 1.00, "gf1t": 0.45, "corners": 4.2, "tarjetas": 2.5, "remates_arco": 3.5},
        "Din. Zagreb": {"pj": 3, "gf": 1.00, "gc": 1.33, "gf1t": 0.45, "corners": 4.6, "tarjetas": 2.3, "remates_arco": 3.9},
        "Sturm Graz": {"pj": 3, "gf": 0.33, "gc": 1.00, "gf1t": 0.15, "corners": 4.0, "tarjetas": 2.6, "remates_arco": 3.2},
        "Nijmegen": {"pj": 3, "gf": 1.67, "gc": 2.67, "gf1t": 0.75, "corners": 4.3, "tarjetas": 2.7, "remates_arco": 3.6},
        "Salzburgo": {"pj": 3, "gf": 1.00, "gc": 2.00, "gf1t": 0.45, "corners": 4.7, "tarjetas": 2.2, "remates_arco": 4.0},
        "Anderlecht": {"pj": 3, "gf": 1.33, "gc": 1.00, "gf1t": 0.60, "corners": 4.9, "tarjetas": 2.4, "remates_arco": 4.1},
        "Hoffenheim": {"pj": 3, "gf": 1.67, "gc": 1.67, "gf1t": 0.75, "corners": 5.0, "tarjetas": 2.3, "remates_arco": 4.3},
        "AC Milán": {"pj": 3, "gf": 1.33, "gc": 1.67, "gf1t": 0.60, "corners": 5.5, "tarjetas": 2.1, "remates_arco": 4.8},
        "Celta Vigo": {"pj": 3, "gf": 1.00, "gc": 1.33, "gf1t": 0.45, "corners": 4.6, "tarjetas": 2.5, "remates_arco": 3.8},
        "OFI Creta": {"pj": 3, "gf": 1.00, "gc": 1.33, "gf1t": 0.45, "corners": 4.1, "tarjetas": 2.6, "remates_arco": 3.3},
        "Jagiellonia": {"pj": 3, "gf": 1.33, "gc": 2.00, "gf1t": 0.60, "corners": 4.3, "tarjetas": 2.7, "remates_arco": 3.5},
        "Torreense": {"pj": 3, "gf": 1.33, "gc": 2.33, "gf1t": 0.60, "corners": 4.0, "tarjetas": 2.8, "remates_arco": 3.1},
        "Celje": {"pj": 3, "gf": 0.67, "gc": 2.33, "gf1t": 0.30, "corners": 3.8, "tarjetas": 2.6, "remates_arco": 2.9},
        "H. Beer Sheva": {"pj": 3, "gf": 0.33, "gc": 2.00, "gf1t": 0.15, "corners": 3.9, "tarjetas": 2.5, "remates_arco": 3.0},
        "Lillestrom": {"pj": 3, "gf": 0.67, "gc": 3.00, "gf1t": 0.30, "corners": 3.7, "tarjetas": 2.7, "remates_arco": 2.8},
        "Lech Poznan": {"pj": 3, "gf": 0.33, "gc": 3.00, "gf1t": 0.15, "corners": 3.6, "tarjetas": 2.8, "remates_arco": 2.7},
        "Plzen": {"pj": 3, "gf": 0.67, "gc": 2.33, "gf1t": 0.30, "corners": 4.0, "tarjetas": 2.5, "remates_arco": 3.1},
        "Marsella": {"pj": 3, "gf": 0.33, "gc": 2.00, "gf1t": 0.15, "corners": 5.2, "tarjetas": 2.2, "remates_arco": 4.5},
        "céltico": {"pj": 3, "gf": 1.00, "gc": 3.00, "gf1t": 0.45, "corners": 4.5, "tarjetas": 2.4, "remates_arco": 3.7},
        "Ararat-Armenia": {"pj": 3, "gf": 0.67, "gc": 4.33, "gf1t": 0.30, "corners": 3.5, "tarjetas": 2.9, "remates_arco": 2.4}
    },
    "🇪🇺 UEFA Conference League (2026/27 - 36 Equipos)": {
        "Panathinaikos": {"pj": 2, "gf": 3.50, "gc": 1.00, "gf1t": 1.55, "corners": 5.8, "tarjetas": 2.2, "remates_arco": 5.0},
        "Lugano": {"pj": 2, "gf": 4.00, "gc": 2.00, "gf1t": 1.80, "corners": 5.5, "tarjetas": 2.3, "remates_arco": 4.8},
        "Brann": {"pj": 2, "gf": 3.00, "gc": 1.00, "gf1t": 1.35, "corners": 5.2, "tarjetas": 2.1, "remates_arco": 4.5},
        "Trabzonspor": {"pj": 2, "gf": 3.00, "gc": 1.00, "gf1t": 1.35, "corners": 5.6, "tarjetas": 2.4, "remates_arco": 4.7},
        "Twente": {"pj": 2, "gf": 2.50, "gc": 0.50, "gf1t": 1.10, "corners": 5.4, "tarjetas": 2.0, "remates_arco": 4.6},
        "Mónaco": {"pj": 2, "gf": 2.50, "gc": 0.50, "gf1t": 1.10, "corners": 6.0, "tarjetas": 1.8, "remates_arco": 5.2},
        "San Truiden": {"pj": 2, "gf": 1.50, "gc": 0.00, "gf1t": 0.65, "corners": 4.5, "tarjetas": 2.2, "remates_arco": 3.8},
        "Hajduk Split": {"pj": 2, "gf": 1.50, "gc": 0.50, "gf1t": 0.65, "corners": 4.8, "tarjetas": 2.3, "remates_arco": 4.0},
        "Brighton": {"pj": 2, "gf": 2.00, "gc": 0.00, "gf1t": 0.90, "corners": 6.2, "tarjetas": 1.7, "remates_arco": 5.5},
        "FC Copenhague": {"pj": 2, "gf": 2.50, "gc": 1.00, "gf1t": 1.10, "corners": 5.6, "tarjetas": 1.9, "remates_arco": 4.7},
        "Universidad de Craiova": {"pj": 2, "gf": 2.00, "gc": 1.00, "gf1t": 0.90, "corners": 4.7, "tarjetas": 2.4, "remates_arco": 3.9},
        "Mjallby": {"pj": 2, "gf": 1.50, "gc": 0.50, "gf1t": 0.65, "corners": 4.4, "tarjetas": 2.3, "remates_arco": 3.6},
        "Ajax": {"pj": 2, "gf": 1.50, "gc": 1.00, "gf1t": 0.65, "corners": 5.9, "tarjetas": 2.0, "remates_arco": 5.1},
        "Borac Banja Luka": {"pj": 2, "gf": 1.50, "gc": 1.00, "gf1t": 0.65, "corners": 4.1, "tarjetas": 2.6, "remates_arco": 3.3},
        "Atalanta": {"pj": 2, "gf": 1.50, "gc": 1.50, "gf1t": 0.65, "corners": 5.8, "tarjetas": 2.1, "remates_arco": 5.0},
        "Braga": {"pj": 2, "gf": 1.00, "gc": 1.50, "gf1t": 0.45, "corners": 5.2, "tarjetas": 2.2, "remates_arco": 4.4},
        "Caballero": {"pj": 2, "gf": 0.50, "gc": 1.00, "gf1t": 0.20, "corners": 3.9, "tarjetas": 2.5, "remates_arco": 3.0},
        "Friburgo": {"pj": 2, "gf": 1.50, "gc": 2.50, "gf1t": 0.65, "corners": 5.0, "tarjetas": 2.3, "remates_arco": 4.2},
        "Nordsjaelland": {"pj": 2, "gf": 1.50, "gc": 1.50, "gf1t": 0.65, "corners": 4.3, "tarjetas": 2.4, "remates_arco": 3.5},
        "Egnatia": {"pj": 2, "gf": 1.00, "gc": 1.00, "gf1t": 0.45, "corners": 3.8, "tarjetas": 2.6, "remates_arco": 3.1},
        "Riga FC": {"pj": 2, "gf": 1.00, "gc": 1.00, "gf1t": 0.45, "corners": 4.0, "tarjetas": 2.5, "remates_arco": 3.2},
        "Crvena zvezda": {"pj": 2, "gf": 2.00, "gc": 2.50, "gf1t": 0.90, "corners": 4.6, "tarjetas": 2.4, "remates_arco": 3.8},
        "CSKA Sofía": {"pj": 2, "gf": 1.50, "gc": 2.00, "gf1t": 0.65, "corners": 4.2, "tarjetas": 2.7, "remates_arco": 3.4},
        "Jablonec": {"pj": 2, "gf": 1.00, "gc": 1.50, "gf1t": 0.45, "corners": 3.9, "tarjetas": 2.6, "remates_arco": 3.1},
        "Midtjylland": {"pj": 2, "gf": 0.50, "gc": 1.00, "gf1t": 0.20, "corners": 4.4, "tarjetas": 2.3, "remates_arco": 3.6},
        "Aarhus": {"pj": 2, "gf": 0.50, "gc": 1.00, "gf1t": 0.20, "corners": 4.1, "tarjetas": 2.5, "remates_arco": 3.3},
        "Pafos": {"pj": 2, "gf": 1.00, "gc": 2.00, "gf1t": 0.45, "corners": 3.8, "tarjetas": 2.8, "remates_arco": 2.9},
        "Copas": {"pj": 2, "gf": 0.50, "gc": 1.50, "gf1t": 0.20, "corners": 3.7, "tarjetas": 2.6, "remates_arco": 2.8},
        "Iberia 1999": {"pj": 2, "gf": 0.50, "gc": 1.50, "gf1t": 0.20, "corners": 3.6, "tarjetas": 2.7, "remates_arco": 2.7},
        "Getafe": {"pj": 2, "gf": 1.50, "gc": 3.00, "gf1t": 0.65, "corners": 5.1, "tarjetas": 2.5, "remates_arco": 4.1},
        "Kairat Almaty": {"pj": 2, "gf": 1.00, "gc": 3.00, "gf1t": 0.45, "corners": 3.5, "tarjetas": 2.9, "remates_arco": 2.6},
        "Thun": {"pj": 2, "gf": 0.00, "gc": 1.00, "gf1t": 0.00, "corners": 3.8, "tarjetas": 2.4, "remates_arco": 2.9},
        "Lincoln Red Imps": {"pj": 2, "gf": 1.00, "gc": 3.00, "gf1t": 0.45, "corners": 3.2, "tarjetas": 3.0, "remates_arco": 2.3},
        "KuPS": {"pj": 2, "gf": 1.00, "gc": 3.00, "gf1t": 0.45, "corners": 3.4, "tarjetas": 2.8, "remates_arco": 2.5},
        "Inter Escaldes": {"pj": 2, "gf": 0.50, "gc": 2.50, "gf1t": 0.20, "corners": 3.1, "tarjetas": 3.1, "remates_arco": 2.1},
        "Kauno Zalgiris": {"pj": 2, "gf": 0.50, "gc": 4.00, "gf1t": 0.20, "corners": 3.0, "tarjetas": 3.2, "remates_arco": 2.0}    }
}

@st.cache_data(ttl=21600)
def obtener_promedios_torneo(nombre_torneo):
    if nombre_torneo in LIGAS_ESTATICAS:
        return LIGAS_ESTATICAS[nombre_torneo]

    url = LIGAS_AUTO.get(nombre_torneo)
    if not url:
        return {}

    try:
        df = pd.read_csv(url)
        df = df.dropna(subset=['HomeTeam', 'AwayTeam', 'FTHG', 'FTAG'])

        equipos = sorted(list(set(df['HomeTeam'].unique()).union(set(df['AwayTeam'].unique()))))
        stats = {}

        for eq in equipos:
            home = df[df['HomeTeam'] == eq]
            away = df[df['AwayTeam'] == eq]

            pj = len(home) + len(away)
            if pj == 0:
                continue

            gf = home['FTHG'].sum() + away['FTAG'].sum()
            gc = home['FTAG'].sum() + away['FTHG'].sum()
            gf1t = (home['HTHG'].sum() if 'HTHG' in home else 0) + (away['HTAG'].sum() if 'HTAG' in away else 0)
            corners = (home['HC'].sum() if 'HC' in home else 0) + (away['AC'].sum() if 'AC' in away else 0)

            tarj_h = (home['HY'].sum() + home['HR'].sum()) if ('HY' in home and 'HR' in home) else 0
            tarj_a = (away['AY'].sum() + away['AR'].sum()) if ('AY' in away and 'AR' in away) else 0
            tarjetas = tarj_h + tarj_a

            rem_h = home['HST'].sum() if 'HST' in home else (gf * 2.3)
            rem_a = away['AST'].sum() if 'AST' in away else (gf * 2.3)
            remates = rem_h + rem_a

            stats[eq] = {
                "pj": pj,
                "gf": round(gf / pj, 2),
                "gc": round(gc / pj, 2),
                "gf1t": round(gf1t / pj, 2),
                "corners": round(corners / pj, 2),
                "tarjetas": round(tarjetas / pj, 2),
                "remates_arco": round(remates / pj, 2)
            }
        return stats
    except Exception:
        return {}

# ==============================================================================
# 2. PERSISTENCIA EN ARCHIVO Y CONTROL DE HISTORIAL
# ==============================================================================

def cargar_historial():
    if os.path.exists(ARCH_HISTORIAL):
        return pd.read_csv(ARCH_HISTORIAL)
    return pd.DataFrame(columns=["ID", "Fecha", "Liga", "Partido", "Pronóstico", "Evaluación"])

def guardar_historial(df):
    df.to_csv(ARCH_HISTORIAL, index=False)

if "historial_df" not in st.session_state:
    st.session_state.historial_df = cargar_historial()

# ==============================================================================
# 3. INTERFAZ Y SIMULADOR MONTE CARLO
# ==============================================================================

st.title("⚽ Simulador Monte Carlo Predictivo Ultra Pro 2026/2027")

pestana1, pestana2 = st.tabs(["🚀 Simulación Monte Carlo y Pronósticos", "📜 Historial de Pronósticos"])

todas_las_ligas = list(LIGAS_AUTO.keys()) + list(LIGAS_ESTATICAS.keys())

with pestana1:
    liga_sel = st.selectbox("Seleccionar Torneo / Liga:", todas_las_ligas)

    with st.spinner("Cargando métricas de la temporada..."):
        datos_equipos = obtener_promedios_torneo(liga_sel)

    if datos_equipos:
        equipos = list(datos_equipos.keys())

        col1, col2 = st.columns(2)
        with col1:
            eq_loc = st.selectbox("Equipo Local:", equipos, index=0)
        with col2:
            idx_v = 1 if len(equipos) > 1 else 0
            eq_vis = st.selectbox("Equipo Visitante:", equipos, index=idx_v)

        d_loc = datos_equipos[eq_loc]
        d_vis = datos_equipos[eq_vis]

        st.subheader(f"📈 Métricas Base de Referencia: {eq_loc} vs {eq_vis}")
        c_m1, c_m2, c_m3, c_m4, c_m5, c_m6 = st.columns(6)
        c_m1.metric("Partidos Jugados", f"{d_loc['pj']} / {d_vis['pj']}")
        c_m2.metric(f"Goles Prom. {eq_loc}", f"{d_loc['gf']}")
        c_m3.metric(f"Goles Prom. {eq_vis}", f"{d_vis['gf']}")
        c_m4.metric("Córners Totales Est.", f"{round(d_loc['corners'] + d_vis['corners'], 1)}")
        c_m5.metric("Tarjetas Totales Est.", f"{round(d_loc['tarjetas'] + d_vis['tarjetas'], 1)}")
        c_m6.metric("Disparos a Puerta Est.", f"{round(d_loc.get('remates_arco', 5.0) + d_vis.get('remates_arco', 4.5), 1)}")

        st.divider()

        if st.button("🚀 CALCULAR PREDICCIÓN MONTE CARLO (10,000 SIMULACIONES)", type="primary", use_container_width=True):
            diff_loc = (d_loc["gf"] - d_vis["gc"]) + (d_loc["gf1t"] - 0.5)
            diff_vis = (d_vis["gf"] - d_loc["gc"]) + (d_vis["gf1t"] - 0.5)
            prio_loc = int(np.clip(5 + diff_loc * 2.0, 1, 10))
            prio_vis = int(np.clip(5 + diff_vis * 2.0, 1, 10))

            f_prio_loc = 1.0 + (prio_loc - 5) * 0.04
            f_prio_vis = 1.0 + (prio_vis - 5) * 0.04

            tarj_comb = d_loc.get("tarjetas", 2.2) + d_vis.get("tarjetas", 2.2)
            goles_comb = d_loc["gf"] + d_vis["gf"]
            corners_comb = d_loc["corners"] + d_vis["corners"]
            score_ritmo = (tarj_comb / 4.5) * 0.5 + (goles_comb / 3.0) * 0.3 + (corners_comb / 10.0) * 0.2
            f_ritmo = 1.28 if score_ritmo >= 1.22 else (1.15 if score_ritmo >= 1.05 else (1.00 if score_ritmo >= 0.88 else 0.80))

            l_gf_loc = max(0.2, (d_loc["gf"] + d_vis["gc"]) / 2.0 * f_prio_loc * f_ritmo)
            l_gf_vis = max(0.2, (d_vis["gf"] + d_loc["gc"]) / 2.0 * f_prio_vis * f_ritmo)

            l_1t_loc = max(0.1, d_loc["gf1t"] * f_prio_loc)
            l_1t_vis = max(0.1, d_vis["gf1t"] * f_prio_vis)

            l_2t_loc = max(0.1, l_gf_loc - l_1t_loc)
            l_2t_vis = max(0.1, l_gf_vis - l_1t_vis)

            l_corners_tot = (d_loc["corners"] + d_vis["corners"]) * f_ritmo
            l_tarjetas_tot = (d_loc["tarjetas"] + d_vis["tarjetas"]) * f_ritmo
            l_remates_tot = (d_loc.get("remates_arco", 5.0) + d_vis.get("remates_arco", 4.5)) * f_ritmo

            N = 10000
            goles_1t_loc = np.random.poisson(l_1t_loc, N)
            goles_1t_vis = np.random.poisson(l_1t_vis, N)

            goles_2t_loc = np.random.poisson(l_2t_loc, N)
            goles_2t_vis = np.random.poisson(l_2t_vis, N)

            goles_ft_loc = goles_1t_loc + goles_2t_loc
            goles_ft_vis = goles_1t_vis + goles_2t_vis

            corners_ft = np.random.poisson(l_corners_tot, N)
            corners_1t = np.random.poisson(l_corners_tot * 0.45, N)

            tarjetas_ft = np.random.poisson(l_tarjetas_tot, N)
            p_roja_base = min(0.45, 0.16 * (l_tarjetas_tot / 4.2))
            rojas = np.random.binomial(1, p_roja_base, N)

            remates_ft = np.random.poisson(l_remates_tot, N)

            # --- PROBABILIDADES DE GANADOR 1X2 ---
            p_win_loc_ft = np.mean(goles_ft_loc > goles_ft_vis) * 100
            p_draw_ft = np.mean(goles_ft_loc == goles_ft_vis) * 100
            p_win_vis_ft = np.mean(goles_ft_loc < goles_ft_vis) * 100

            p_win_loc_1t = np.mean(goles_1t_loc > goles_1t_vis) * 100
            p_draw_1t = np.mean(goles_1t_loc == goles_1t_vis) * 100
            p_win_vis_1t = np.mean(goles_1t_loc < goles_1t_vis) * 100

            p_win_loc_2t = np.mean(goles_2t_loc > goles_2t_vis) * 100
            p_draw_2t = np.mean(goles_2t_loc == goles_2t_vis) * 100
            p_win_vis_2t = np.mean(goles_2t_loc < goles_2t_vis) * 100

            # --- PORCENTAJES DE GOLES POR TIEMPO Y MERCADOS ---
            p_1t_05 = np.mean((goles_1t_loc + goles_1t_vis) > 0.5) * 100
            p_1t_15 = np.mean((goles_1t_loc + goles_1t_vis) > 1.5) * 100

            p_ft_05 = np.mean((goles_ft_loc + goles_ft_vis) > 0.5) * 100
            p_ft_15 = np.mean((goles_ft_loc + goles_ft_vis) > 1.5) * 100
            p_ft_25 = np.mean((goles_ft_loc + goles_ft_vis) > 2.5) * 100
            p_ft_35 = np.mean((goles_ft_loc + goles_ft_vis) > 3.5) * 100

            p_btts = np.mean((goles_ft_loc > 0) & (goles_ft_vis > 0)) * 100

            prom_1t_tot = np.mean(goles_1t_loc + goles_1t_vis)
            prom_ft_tot = np.mean(goles_ft_loc + goles_ft_vis)

            # --- DESPLIEGUE RESULTADOS 1X2 ---
            st.markdown("### 🏆 Probabilidades 1X2 (Tiempo Completo / Descanso / 2do Tiempo)")

            col_r1, col_r2, col_r3 = st.columns(3)
            with col_r1:
                st.markdown("**⏱️ Tiempo Completo (FT)**")
                st.metric(f"Victoria {eq_loc}", f"{p_win_loc_ft:.1f}%")
                st.metric("Empate Final", f"{p_draw_ft:.1f}%")
                st.metric(f"Victoria {eq_vis}", f"{p_win_vis_ft:.1f}%")

            with col_r2:
                st.markdown("**1️⃣ Primer Tiempo (1T)**")
                st.metric(f"Gana 1T {eq_loc}", f"{p_win_loc_1t:.1f}%")
                st.metric("Empate 1T", f"{p_draw_1t:.1f}%")
                st.metric(f"Gana 1T {eq_vis}", f"{p_win_vis_1t:.1f}%")

            with col_r3:
                st.markdown("**2️⃣ Segundo Tiempo (2T)**")
                st.metric(f"Gana 2T {eq_loc}", f"{p_win_loc_2t:.1f}%")
                st.metric("Empate 2T", f"{p_draw_2t:.1f}%")
                st.metric(f"Gana 2T {eq_vis}", f"{p_win_vis_2t:.1f}%")

            st.markdown("---")

            # --- FORMATO DE PORCENTAJES DE GOLES ---
            st.markdown("### ⚽ Mercados y Porcentajes de Goles")

            col_g1, col_g2, col_g3 = st.columns(3)

            with col_g1:
                st.markdown("#### ⏱️ Primer Tiempo (1T)")
                st.write(f"• **Over 0.5 Goles 1T:** **{p_1t_05:.1f}%**")
                st.write(f"• **Over 1.5 Goles 1T:** **{p_1t_15:.1f}%**")
                st.write(f"📊 *Promedio Esperado 1T:* **{prom_1t_tot:.2f} goles**")

            with col_g2:
                st.markdown("#### ⚽ Partido Completo (FT)")
                st.write(f"• **Over 0.5 Goles FT:** **{p_ft_05:.1f}%**")
                st.write(f"• **Over 1.5 Goles FT:** **{p_ft_15:.1f}%**")
                st.write(f"• **Over 2.5 Goles FT:** **{p_ft_25:.1f}%**")
                st.write(f"• **Over 3.5 Goles FT:** **{p_ft_35:.1f}%**")
                st.write(f"📊 *Promedio Esperado FT:* **{prom_ft_tot:.2f} goles**")

            with col_g3:
                st.markdown("#### 🤝 Ambos Equipos Anotan")
                st.write(f"• **Ambos Anotan (Sí / BTTS):** **{p_btts:.1f}%**")
                st.write(f"• **Ambos Anotan (No):** **{(100 - p_btts):.1f}%**")
                st.write(f"🎯 *Goles {eq_loc}:* **{np.mean(goles_ft_loc):.2f}**")
                st.write(f"🎯 *Goles {eq_vis}:* **{np.mean(goles_ft_vis):.2f}**")

            st.markdown("---")

            # --- CÓRNERS, TARJETAS Y DISPAROS ---
            st.markdown("### 🚩 Córners, Tarjetas y Disparos a Puerta")
            col_c1, col_c2 = st.columns(2)

            with col_c1:
                st.markdown("#### 🚩 Córners")
                st.write(f"• **Over 4.5 Córners 1T:** **{np.mean(corners_1t > 4.5)*100:.1f}%** (Prom: {np.mean(corners_1t):.1f})")
                st.write(f"• **Over 8.5 Córners FT:** **{np.mean(corners_ft > 8.5)*100:.1f}%** (Prom: {np.mean(corners_ft):.1f})")
                st.write(f"• **Over 9.5 Córners FT:** **{np.mean(corners_ft > 9.5)*100:.1f}%**")
                st.write(f"• **Over 10.5 Córners FT:** **{np.mean(corners_ft > 10.5)*100:.1f}%**")

            with col_c2:
                st.markdown("#### 🟨🟫 Disciplina y Remates")
                st.write(f"• **Over 3.5 Tarjetas FT:** **{np.mean(tarjetas_ft > 3.5)*100:.1f}%** (Prom: {np.mean(tarjetas_ft):.1f})")
                st.write(f"• **Over 4.5 Tarjetas FT:** **{np.mean(tarjetas_ft > 4.5)*100:.1f}%**")
                st.write(f"• **Probabilidad de Tarjeta Roja:** **{np.mean(rojas)*100:.1f}%**")
                st.write(f"• **Over 8.5 Disparos a Puerta:** **{np.mean(remates_ft > 8.5)*100:.1f}%** (Prom: {np.mean(remates_ft):.1f})")

        st.divider()
        st.subheader("📝 Registrar Pronóstico en Archivo CSV")

        with st.form("form_guardar_pronostico"):
            c_p1, c_p2 = st.columns(2)
            with c_p1:
                pronostico = st.selectbox("Predicción / Mercado:", [
                    f"Gana {eq_loc} FT", f"Gana {eq_vis} FT", "Empate FT",
                    f"Gana {eq_loc} 1T", f"Gana {eq_vis} 1T", "Empate 1T",
                    "Over 0.5 Goles 1T", "Over 1.5 Goles 1T",
                    "Over 1.5 Goles FT", "Over 2.5 Goles FT", "Over 3.5 Goles FT",
                    "Ambos Anotan (Sí)", "Ambos Anotan (No)",
                    "Over 4.5 Córners 1T", "Over 9.5 Córners FT",
                    "Over 4.5 Tarjetas FT", "Habrá Tarjeta Roja (Sí)",
                    "Over 8.5 Disparos a Puerta FT"
                ])
            with c_p2:
                estado_inicial = st.selectbox("Estado del Encuentro:", ["⏳ Pendiente", "✅ Acertado", "❌ Fallado"])

            btn_guardar = st.form_submit_button("💾 Guardar Registro en CSV")

            if btn_guardar:
                nuevo_id = len(st.session_state.historial_df) + 1
                fecha_actual = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                partido_str = f"{eq_loc} vs {eq_vis}"

                nueva_fila = {
                    "ID": nuevo_id,
                    "Fecha": fecha_actual,
                    "Liga": liga_sel,
                    "Partido": partido_str,
                    "Pronóstico": pronostico,
                    "Evaluación": estado_inicial
                }

                st.session_state.historial_df = pd.concat([st.session_state.historial_df, pd.DataFrame([nueva_fila])], ignore_index=True)
                guardar_historial(st.session_state.historial_df)
                st.success("¡Pronóstico guardado exitosamente!")
    else:
        st.error("No se pudieron cargar los datos del torneo seleccionado.")

with pestana2:
    st.subheader("📋 Control y Edición de Aciertos / Fallos")
    df_actual = st.session_state.historial_df

    if not df_actual.empty:
        df_editado = st.data_editor(
            df_actual,
            column_config={
                "Evaluación": st.column_config.SelectboxColumn(
                    "¿Acertó el Pronóstico?",
                    options=["⏳ Pendiente", "✅ Acertado", "❌ Fallado"],
                    required=True
                )
            },
            disabled=["ID", "Fecha", "Liga", "Partido", "Pronóstico"],
            use_container_width=True
        )

        if st.button("💾 Actualizar Archivo CSV"):
            st.session_state.historial_df = df_editado
            guardar_historial(df_editado)
            st.success("¡Archivo `registro_pronosticos.csv` actualizado correctamente!")

        csv_bytes = df_editado.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Descargar Registro (.CSV)",
            data=csv_bytes,
            file_name=f"registro_pronosticos_{datetime.datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    else:
        st.info("Aún no tienes pronósticos registrados en la base de datos.")

import matplotlib.pyplot as plt
from mplsoccer import Pitch

# ==============================================================================
# --- MÓDULO VISUAL: ESTILO ESTADIO, MARCADOR LED Y CANCHA TÁCTICA (MPLSOCCER) ---
# ==============================================================================

# Generador automático de URL de escudos/logos basados en el nombre del equipo
def obtener_logo_equipo(nombre_equipo):
    # Diccionario de respaldo para logos principales o formato automático vía API pública
    logos_especiales = {
        "Real Madrid": "https://a.espncdn.com/i/teamlogos/soccer/500/86.png",
        "Barcelona": "https://a.espncdn.com/i/teamlogos/soccer/500/83.png",
        "Manchester City": "https://a.espncdn.com/i/teamlogos/soccer/500/382.png",
        "Arsenal": "https://a.espncdn.com/i/teamlogos/soccer/500/359.png",
        "Inter Miami": "https://a.espncdn.com/i/teamlogos/soccer/500/18275.png",
        "Olimpia": "https://a.espncdn.com/i/teamlogos/soccer/500/2361.png",
        "Motagua": "https://a.espncdn.com/i/teamlogos/soccer/500/2362.png",
        "PSG": "https://a.espncdn.com/i/teamlogos/soccer/500/160.png",
        "Bayern Múnich": "https://a.espncdn.com/i/teamlogos/soccer/500/132.png"
    }
    # Si no está en el diccionario especial, busca un placeholder dinámico limpio con las iniciales
    if nombre_equipo in logos_especiales:
        return logos_especiales[nombre_equipo]
    return f"https://images.fotmob.com/image_resources/logo/teamlogo/{nombre_equipo.lower().replace(' ', '')}.png"

if 'goles_ft_loc' in locals() and 'goles_ft_vis' in locals():
    st.divider()
    
    # --- 1. MARCADOR LED ESTILO ESTADIO ---
    logo_loc_url = obtener_logo_equipo(eq_loc)
    logo_vis_url = obtener_logo_equipo(eq_vis)
    
    media_l_estadio = round(np.mean(goles_ft_loc), 1)
    media_v_estadio = round(np.mean(goles_ft_vis), 1)
    
    st.markdown(f"""
        <div style="background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); padding: 25px; border-radius: 16px; border: 2px solid #334155; box-shadow: 0 10px 25px -5px rgba(0,0,0,0.5); text-align: center; margin-bottom: 25px;">
            <div style="font-size: 13px; text-transform: uppercase; letter-spacing: 3px; color: #38bdf8; font-weight: 700; margin-bottom: 15px;">🏟️ Gran Pantalla del Estadio - Simulación Oficial</div>
            <div style="display: flex; justify-content: space-around; align-items: center;">
                <div style="width: 30%; text-align: center;">
                    <img src="{logo_loc_url}" width="75" style="filter: drop-shadow(0 4px 6px rgba(0,0,0,0.3)); border-radius: 50%; background: #ffffff10; padding: 5px;" onerror="this.src='https://cdn-icons-png.flaticon.com/512/53/53283.png';">
                    <h3 style="color: white; margin-top: 10px; font-size: 20px;">{eq_loc}</h3>
                </div>
                <div style="width: 40%; text-align: center;">
                    <div style="background: #020617; display: inline-block; padding: 10px 30px; border-radius: 12px; border: 2px solid #0ea5e9; box-shadow: inset 0 2px 4px rgba(0,0,0,0.6);">
                        <span style="font-size: 38px; font-weight: 900; color: #f8fafc; font-family: monospace;">{media_l_estadio} - {media_v_estadio}</span>
                    </div>
                    <div style="color: #94a3b8; font-size: 12px; margin-top: 8px;">Expectativa de Goles (xG)</div>
                </div>
                <div style="width: 30%; text-align: center;">
                    <img src="{logo_vis_url}" width="75" style="filter: drop-shadow(0 4px 6px rgba(0,0,0,0.3)); border-radius: 50%; background: #ffffff10; padding: 5px;" onerror="this.src='https://cdn-icons-png.flaticon.com/512/53/53283.png';">
                    <h3 style="color: white; margin-top: 10px; font-size: 20px;">{eq_vis}</h3>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

      # --- 2. CANCHA DE FÚTBOL TÁCTICA (MPLSOCCER - CORREGIDO) ---
    st.markdown("### 🗺️ Búnker Táctico: Posicionamiento en Cancha")
    
    pitch = Pitch(pitch_type='statsbomb', pitch_color='#1b4d3e', line_color='#ffffff', stripe=True)
    fig, ax = pitch.draw(figsize=(10, 6))
    
    # Coordenadas exactas con listas de igual tamaño para Local y Visitante
    # Local (Izquierda a Derecha)
    pitch.scatter([15], [40], s=300, color='#38bdf8', edgecolors='white', linewidth=2, zorder=3, ax=ax) # Portero
    pitch.scatter([35, 35, 35, 35], [20, 35, 50, 65], s=250, color='#38bdf8', edgecolors='white', linewidth=2, zorder=3, ax=ax) # Defensas
    pitch.scatter([60, 60], [30, 50], s=250, color='#38bdf8', edgecolors='white', linewidth=2, zorder=3, ax=ax) # Mediocampistas
    pitch.scatter([85, 85, 85], [25, 50, 75], s=250, color='#38bdf8', edgecolors='white', linewidth=2, zorder=3, ax=ax) # Delanteros

    # Visitante (Derecha a Izquierda)
    pitch.scatter([105], [40], s=300, color='#f43f5e', edgecolors='white', linewidth=2, zorder=3, ax=ax) # Portero
    pitch.scatter([85, 85, 85, 85], [20, 35, 50, 65], s=250, color='#f43f5e', edgecolors='white', linewidth=2, zorder=3, ax=ax) # Defensas
    pitch.scatter([60, 60], [25, 75], s=250, color='#f43f5e', edgecolors='white', linewidth=2, zorder=3, ax=ax) # Mediocampistas
    pitch.scatter([35, 35, 35], [25, 50, 75], s=250, color='#f43f5e', edgecolors='white', linewidth=2, zorder=3, ax=ax) # Delanteros

    ax.set_title(f"Esquema Táctico en Vivo: {eq_loc} vs {eq_vis}", fontsize=14, color='white', fontweight='bold', pad=15)
    st.pyplot(fig)
# ==============================================================================
# --- ESTILOS CSS PARA MEJORAR CONTRASTE Y LEGIBILIDAD DE MÉTRICAS ---
# ==============================================================================
st.markdown("""
    <style>
    /* Forzar texto claro e iluminado en todas las métricas de Streamlit */
    div[data-testid="stMetricValue"] {
        color: #38bdf8 !important;
        font-weight: 800 !important;
        font-size: 28px !important;
    }
    div[data-testid="stMetricLabel"] {
        color: #f8fafc !important;
        font-weight: 600 !important;
        font-size: 14px !important;
    }
    div[data-testid="stMetricDelta"] {
        color: #34d399 !important;
    }
    /* Contenedor de métricas estilo cristal translúcido iluminado */
    div[data-testid="stMetric"] {
        background: rgba(15, 23, 42, 0.85) !important;
        border: 1px solid rgba(56, 189, 248, 0.3) !important;
        border-radius: 12px !important;
        padding: 12px 16px !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5) !important;
    }
    </style>
""", unsafe_allow_html=True)


# ==============================================================================
# --- DESPLIEGUE DE RESULTADOS (SIN ERRORES DE SANGRÍA / INDENTACIÓN) ---
# ==============================================================================
if 'goles_ft_loc' in locals() and 'goles_ft_vis' in locals():
    
    # 1. MARCADOR LED ESTILO ESTADIO
    logo_loc_url = obtener_logo_equipo(eq_loc)
    logo_vis_url = obtener_logo_equipo(eq_vis)
    
    media_l_estadio = round(np.mean(goles_ft_loc), 1)
    media_v_estadio = round(np.mean(goles_ft_vis), 1)
    
    st.markdown(f"""
        <div style="background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); padding: 25px; border-radius: 16px; border: 2px solid #334155; box-shadow: 0 10px 25px -5px rgba(0,0,0,0.5); text-align: center; margin-bottom: 25px;">
            <div style="font-size: 13px; text-transform: uppercase; letter-spacing: 3px; color: #38bdf8; font-weight: 700; margin-bottom: 15px;">🏟️ Gran Pantalla del Estadio - Simulación Oficial</div>
            <div style="display: flex; justify-content: space-around; align-items: center;">
                <div style="width: 30%; text-align: center;">
                    <img src="{logo_loc_url}" width="75" style="filter: drop-shadow(0 4px 6px rgba(0,0,0,0.3)); border-radius: 50%; background: #ffffff10; padding: 5px;" onerror="this.src='https://cdn-icons-png.flaticon.com/512/53/53283.png';">
                    <h3 style="color: white; margin-top: 10px; font-size: 20px;">{eq_loc}</h3>
                </div>
                <div style="width: 40%; text-align: center;">
                    <div style="background: #020617; display: inline-block; padding: 10px 30px; border-radius: 12px; border: 2px solid #0ea5e9; box-shadow: inset 0 2px 4px rgba(0,0,0,0.6);">
                        <span style="font-size: 38px; font-weight: 900; color: #f8fafc; font-family: monospace;">{media_l_estadio} - {media_v_estadio}</span>
                    </div>
                    <div style="color: #94a3b8; font-size: 12px; margin-top: 8px;">Expectativa de Goles (xG)</div>
                </div>
                <div style="width: 30%; text-align: center;">
                    <img src="{logo_vis_url}" width="75" style="filter: drop-shadow(0 4px 6px rgba(0,0,0,0.3)); border-radius: 50%; background: #ffffff10; padding: 5px;" onerror="this.src='https://cdn-icons-png.flaticon.com/512/53/53283.png';">
                    <h3 style="color: white; margin-top: 10px; font-size: 20px;">{eq_vis}</h3>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)
# ==============================================================================
# --- 2. ANÁLISIS DEL RESULTADO Y MARCADOR MÁS PROBABLE (ESTÉTICA MEJORADA) ---
# ==============================================================================
if 'goles_ft_loc' in locals() and 'goles_ft_vis' in locals():
    st.markdown("### 🏆 Análisis Definitivo del Resultado y Marcador Más Probable")
    
    marcadores_sim = [f"{l}-{v}" for l, v in zip(goles_ft_loc, goles_ft_vis)]
    df_marcadores = pd.Series(marcadores_sim).value_counts(normalize=True) * 100
    top_marcador = df_marcadores.index[0]
    prob_marcador = df_marcadores.iloc[0]
    
    media_l = np.mean(goles_ft_loc)
    media_v = np.mean(goles_ft_vis)
    
    if media_l > media_v:
        veredicto_ganador = f"🔥 **Ganador Predicho:** {eq_loc} (Local)"
    elif media_v > media_l:
        veredicto_ganador = f"🔥 **Ganador Predicho:** {eq_vis} (Visitante)"
    else:
        veredicto_ganador = "🤝 **Pronóstico:** Alta probabilidad de Empate técnico"

    col_an1, col_an2 = st.columns([1.5, 1])
    
    with col_an1:
        st.markdown(f"""
            <div style="background: rgba(15, 23, 42, 0.85); padding: 20px; border-radius: 14px; border: 1px solid rgba(56, 189, 248, 0.4); backdrop-filter: blur(10px); box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37); text-align: center;">
                <h4 style="color: #38bdf8; margin-top: 0; font-size: 18px;">🎯 Veredicto de la IA (Monte Carlo)</h4>
                <p style="font-size: 16px; margin-bottom: 8px; color: #f8fafc;">Marcador más probable:</p>
                <div style="font-size: 28px; font-weight: 900; color: #38bdf8; background: rgba(2, 6, 23, 0.6); padding: 10px; border-radius: 10px; border: 1px solid #0ea5e9; margin: 10px 0;">
                    {eq_loc} {top_marcador} {eq_vis}
                </div>
                <p style="font-size: 14px; color: #cbd5e1;">Probabilidad estadística: <b style="color: #34d399; font-size: 16px;">{prob_marcador:.1f}%</b></p>
                <hr style="border-color: #334155; margin: 12px 0;">
                <p style="font-size: 16px; font-weight: bold; color: #38bdf8; margin-bottom: 0;">{veredicto_ganador}</p>
            </div>
        """, unsafe_allow_html=True)
        
    with col_an2:
        st.markdown(f"""
            <div style="background: rgba(15, 23, 42, 0.85); padding: 20px; border-radius: 14px; border: 1px solid rgba(51, 65, 85, 0.8); backdrop-filter: blur(10px); box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37); text-align: center;">
                <h4 style="color: #f8fafc; margin-top: 0; font-size: 16px;">📋 Top 3 Marcadores</h4>
        """, unsafe_allow_html=True)
        for m, p in df_marcadores.head(3).items():
            st.markdown(f"""
                <div style="background: rgba(30, 41, 59, 0.5); padding: 6px; border-radius: 8px; margin-bottom: 6px; border: 1px solid #334155;">
                    <b style='color:#f8fafc; font-size: 15px;'>{m}</b> ➔ <span style='color:#38bdf8; font-weight: bold;'>{p:.1f}%</span>
                </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)


# ==============================================================================
# --- 3. PANEL EN VIVO / MEDIO TIEMPO (CON FORMACIONES Y ESTADÍSTICAS MANUALES) ---
# ==============================================================================
st.divider()
st.markdown("### 🔴 Panel En Vivo / Análisis de Medio Tiempo")

with st.container():
    st.markdown("Introduce las formaciones tácticas actuales, los goles y las estadísticas registradas al finalizar el **primer tiempo** para recalcular el resultado final:")
    
    # Selectores manuales de formación dentro del panel en vivo
    col_form1, col_form2 = st.columns(2)
    with col_form1:
        formacion_viva_l = st.selectbox(f"Formación Táctica Actual ({eq_loc}):", ["4-3-3", "4-4-2", "3-5-2", "4-2-3-1", "5-3-2", "4-1-4-1"], index=0, key="form_l_vivo")
    with col_form2:
        formacion_viva_v = st.selectbox(f"Formación Táctica Actual ({eq_vis}):", ["4-3-3", "4-4-2", "3-5-2", "4-2-3-1", "5-3-2", "4-1-4-1"], index=0, key="form_v_vivo")

    st.markdown("---")
    col_live_a, col_live_b = st.columns(2)
    
    with col_live_a:
        st.markdown(f"#### 🏠 {eq_loc} ({form_l_vivo if 'form_l_vivo' in locals() else '4-3-3'})")
        g_ht_l = st.number_input(f"Goles actuales ({eq_loc}):", 0, 10, 0, key="gh_l_v")
        xg_ht_l = st.number_input(f"xG / Goles Esperados ({eq_loc}):", 0.0, 10.0, 0.75, key="xg_l_v")
        pos_ht_l = st.slider(f"Posesión de Balón % ({eq_loc}):", 0, 100, 50, key="pos_l_v")
        pases_ht_l = st.number_input(f"Pases Completados ({eq_loc}):", 0, 1000, 180, key="pas_l_v")
        grandes_ht_l = st.number_input(f"Grandes Jugadas de Gol ({eq_loc}):", 0, 20, 1, key="gra_l_v")
        corners_ht_l = st.number_input(f"Tiros de Esquina ({eq_loc}):", 0, 20, 3, key="cor_l_v")
        tiros_tot_l = st.number_input(f"Tiros Totales ({eq_loc}):", 0, 30, 6, key="tot_l_v")
        tiros_puerta_l = st.number_input(f"Tiros a Puerta ({eq_loc}):", 0, 20, 2, key="puerta_l_v")

    with col_live_b:
        st.markdown(f"#### ✈️ {eq_vis} ({form_v_vivo if 'form_v_vivo' in locals() else '4-4-2'})")
        g_ht_v = st.number_input(f"Goles actuales ({eq_vis}):", 0, 10, 0, key="gh_v_v")
        xg_ht_v = st.number_input(f"xG / Goles Esperados ({eq_vis}):", 0.0, 10.0, 0.65, key="xg_v_v")
        pos_ht_v = st.slider(f"Posesión de Balón % ({eq_vis}):", 0, 100, 50, key="pos_v_v")
        pases_ht_v = st.number_input(f"Pases Completados ({eq_vis}):", 0, 1000, 160, key="pas_v_v")
        grandes_ht_v = st.number_input(f"Grandes Jugadas de Gol ({eq_vis}):", 0, 20, 1, key="gra_v_v")
        corners_ht_v = st.number_input(f"Tiros de Esquina ({eq_vis}):", 0, 20, 2, key="cor_v_v")
        tiros_tot_v = st.number_input(f"Tiros Totales ({eq_vis}):", 0, 30, 5, key="tot_v_v")
        tiros_puerta_v = st.number_input(f"Tiros a Puerta ({eq_vis}):", 0, 20, 2, key="puerta_v_v")

    if st.button("⚡ Ejecutar Proyección Científica en Vivo (2do Tiempo)", use_container_width=True):
        factor_dinamico_l = 1.0 + ((tiros_puerta_l - tiros_puerta_v) * 0.04) + ((xg_ht_l - xg_ht_v) * 0.05)
        factor_dinamico_v = 1.0 + ((tiros_puerta_v - tiros_puerta_l) * 0.04) + ((xg_ht_v - xg_ht_l) * 0.05)
        
        sims_vivos = 10000
        goles_2t_l = np.random.poisson(max(0.1, 1.1 * max(0.5, factor_dinamico_l)), sims_vivos)
        goles_2t_v = np.random.poisson(max(0.1, 0.9 * max(0.5, factor_dinamico_v)), sims_vivos)
        
        goles_totales_final_l = g_ht_l + goles_2t_l
        goles_totales_final_v = g_ht_v + goles_2t_v
        
        p_l_live = np.mean(goles_totales_final_l > goles_totales_final_v) * 100
        p_v_live = np.mean(goles_totales_final_l < goles_totales_final_v) * 100
        p_e_live = np.mean(goles_totales_final_l == goles_totales_final_v) * 100
        
        media_fin_l = np.mean(goles_totales_final_l)
        media_fin_v = np.mean(goles_totales_final_v)
        
        st.markdown("---")
        st.markdown("### 📊 Resultado Proyectado en Tiempo Real (Final del Partido)")
        
        col_res_l1, col_res_l2, col_res_l3 = st.columns(3)
        col_res_l1.metric(f"Victoria {eq_loc}", f"{p_l_live:.1f}%", f"Prom: {media_fin_l:.1f} goles")
        col_res_l2.metric("Empate Final", f"{p_e_live:.1f}%")
        col_res_l3.metric(f"Victoria {eq_vis}", f"{p_v_live:.1f}%", f"Prom: {media_fin_v:.1f} goles")

import matplotlib.pyplot as plt

# ==============================================================================
# --- MÓDULOS AVANZADOS (SISTEMA DE MATRIZ, NARRACIÓN Y ANÁLISIS) ---
# ==============================================================================

# --- MATRIZ TÉRMICA DE MARCADORES (CON MATPLOTLIB) ---
def generar_matriz_calor_marcadores(goles_loc, goles_vis, max_goles=5):
    matriz = np.zeros((max_goles + 1, max_goles + 1))
    N = len(goles_loc)
    for l, v in zip(goles_loc, goles_vis):
        if l <= max_goles and v <= max_goles:
            matriz[l, v] += 1
    matriz = (matriz / N) * 100
    
    fig, ax = plt.subplots(figsize=(6, 5))
    cax = ax.matshow(matriz, cmap='viridis')
    fig.colorbar(cax)
    
    ax.set_xticks(range(max_goles + 1))
    ax.set_yticks(range(max_goles + 1))
    ax.set_xlabel('Goles Visitante', color='white', fontsize=11)
    ax.set_ylabel('Goles Local', color='white', fontsize=11)
    ax.set_title('🔥 Matriz Térmica de Marcadores Exactos (%)', color='white', pad=15, fontsize=12, fontweight='bold')
    
    for i in range(max_goles + 1):
        for j in range(max_goles + 1):
            ax.text(j, i, f"{matriz[i, j]:.1f}%", ha='center', va='center', color='white', fontsize=9, fontweight='bold')
            
    fig.patch.set_facecolor('#0f172a')
    ax.set_facecolor('#0f172a')
    ax.tick_params(colors='white')
    plt.tight_layout()
    return fig

# --- GENERADOR DE RELATO Y NARRACIÓN DEL PARTIDO ---
def generar_relato_partido(eq_loc, eq_vis, g_loc, g_vis, estilo_loc, estilo_vis, al_loc, al_vis):
    minutos_gol_loc = sorted(np.random.randint(5, 88, size=g_loc)) if g_loc > 0 else []
    minutos_gol_vis = sorted(np.random.randint(5, 88, size=g_vis)) if g_vis > 0 else []
    
    jugadores_loc = [j.strip() for j in al_loc.split(",") if j.strip()]
    jugadores_vis = [j.strip() for j in al_vis.split(",") if j.strip()]
    
    del_loc = jugadores_loc[-1] if len(jugadores_loc) > 0 else "el delantero local"
    del_vis = jugadores_vis[-1] if len(jugadores_vis) > 0 else "el delantero visitante"
    med_loc = jugadores_loc[len(jugadores_loc)//2] if len(jugadores_loc) > 1 else "el mediocampista"
    med_vis = jugadores_vis[len(jugadores_vis)//2] if len(jugadores_vis) > 1 else "el mediocampista"
    
    relato = []
    relato.append(f"⏱️ **0'**: ¡Arranca el partido! **{eq_loc}** ({estilo_loc}) vs **{eq_vis}** ({estilo_vis}). Se siente la tensión táctica desde el primer minuto.")
    
    eventos = []
    for m in minutos_gol_loc:
        eventos.append((m, f"⚽ **{m}' ¡GOOOOL DE {eq_loc}!** Asistencia magistral de {med_loc} para que **{del_loc}** defina al fondo de la red."))
    for m in minutos_gol_vis:
        eventos.append((m, f"⚽ **{m}' ¡GOOOOL DE {eq_vis}!** Contraataque letal conducido por {med_vis} que culmina en gol de **{del_vis}**."))
    
    eventos.append((45, f"⏸️ **45'**: Final del Primer Tiempo. Los técnicos ajustan la estrategia en vestuarios."))
    eventos.sort(key=lambda x: x[0])
    
    for _, txt in eventos:
        relato.append(txt)
        
    relato.append(f"🏁 **90'**: ¡Pitazo final! Resultado definitivo: **{eq_loc} {g_loc} - {g_vis} {eq_vis}**.")
    return relato


# ==============================================================================
# --- ESTRUCTURA PRINCIPAL DE PESTAÑAS ---
# ==============================================================================

p1, p2, p3, p4 = st.tabs([
    "🚀 Simulación & Live", 
    "🏟️ Alineaciones & Narración", 
    "📊 Inteligencia Avanzada & Apuestas", 
    "📜 Historial & Backtesting"
])

# ------------------------------------------------------------------------------
# PESTAÑA 2: ALINEACIONES Y NARRACIÓN DEL PARTIDO
# ------------------------------------------------------------------------------
with p2:
    st.subheader("🏟️ Búnker Táctico: Alineaciones, Esquemas y Narración IA")
    col_t1, col_t2 = st.columns(2)
    
    eq_l_nombre = eq_loc if 'eq_loc' in locals() else 'Equipo Local'
    eq_v_nombre = eq_vis if 'eq_vis' in locals() else 'Equipo Visitante'
    
    with col_t1:
        st.markdown(f"### 🏠 {eq_l_nombre}")
        estilo_loc = st.selectbox("Esquema Táctico del DT (Local):", [
            "4-3-3 Posesión y Presión Alta", 
            "4-4-2 Bloque Medio y Transición", 
            "3-5-2 Posesión y Juego de Bandas", 
            "5-3-2 Bloque Bajo y Contraataque"
        ], key="est_loc_tab")
        alineacion_loc = st.text_area("Alineación Titular (Separa los 11 jugadores por comas):", 
                                      "Portero, Def1, Def2, Def3, Def4, Med1, Med2, Med3, Del1, Del2, Del3", key="alin_loc_tab")
        
    with col_t2:
        st.markdown(f"### ✈️ {eq_v_nombre}")
        estilo_vis = st.selectbox("Esquema Táctico del DT (Visitante):", [
            "4-3-3 Posesión y Presión Alta", 
            "4-4-2 Bloque Medio y Transición", 
            "3-5-2 Posesión y Juego de Bandas", 
            "5-3-2 Bloque Bajo y Contraataque"
        ], key="est_vis_tab")
        alineacion_vis = st.text_area("Alineación Titular (Separa los 11 jugadores por comas):", 
                                      "Portero, Def1, Def2, Def3, Def4, Med1, Med2, Med3, Del1, Del2, Del3", key="alin_vis_tab")

    if st.button("🎙️ Generar Resumen Narrativo del Partido", use_container_width=True):
        if 'goles_ft_loc' in locals():
            g_sim_l = int(np.round(np.mean(goles_ft_loc)))
            g_sim_v = int(np.round(np.mean(goles_ft_vis)))
            
            comentarios = generar_relato_partido(eq_l_nombre, eq_v_nombre, g_sim_l, g_sim_v, estilo_loc, estilo_vis, alineacion_loc, alineacion_vis)
            
            st.markdown("---")
            st.markdown("#### 📜 Transmisión y Minuto a Minuto del Partido:")
            for c in comentarios:
                st.write(c)
        else:
            st.warning("⚠️ Primero ejecuta la simulación en la Pestaña 1 para obtener los marcadores del partido.")

# ------------------------------------------------------------------------------
# PESTAÑA 3: INTELIGENCIA AVANZADA, CONTEXTO DE TORNEO Y APUESTAS DE VALOR
# ------------------------------------------------------------------------------
with p3:
    st.subheader("📊 Centro de Inteligencia Deportivo, Tabla & Apuestas de Valor")
    
    st.markdown("### 🏆 Contexto de Torneo & Necesidad de Puntos")
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        pts_loc = st.number_input(f"Puntos actuales ({eq_l_nombre}):", 0, 120, 45, key="pts_l")
        pos_loc = st.number_input(f"Posición en la Tabla ({eq_l_nombre}):", 1, 20, 2, key="pos_l_tab")
    with col_p2:
        pts_vis = st.number_input(f"Puntos actuales ({eq_v_nombre}):", 0, 120, 42, key="pts_v")
        pos_vis = st.number_input(f"Posición en la Tabla ({eq_v_nombre}):", 1, 20, 4, key="pos_v_tab")

    obj_loc = "Lucha por el Título" if pos_loc <= 2 else ("Puestos de Champions / Copas" if pos_loc <= 5 else ("Peligro de Descenso" if pos_loc >= 17 else "Zona Media"))
    obj_vis = "Lucha por el Título" if pos_vis <= 2 else ("Puestos de Champions / Copas" if pos_vis <= 5 else ("Peligro de Descenso" if pos_vis >= 17 else "Zona Media"))
    
    st.info(f"📌 **Contexto del Partido:**\n\n"
            f"• **{eq_l_nombre}**: {pts_loc} pts (Posición #{pos_loc}) ➔ **Objetivo:** {obj_loc}\n\n"
            f"• **{eq_v_nombre}**: {pts_vis} pts (Posición #{pos_vis}) ➔ **Objetivo:** {obj_vis}")

    st.divider()

    col_v1, col_v2 = st.columns(2)
    with col_v1:
        st.markdown("#### 🧮 Comparador de Cuotas (Value Bet Finder)")
        cuota_loc = st.number_input(f"Cuota Victoria Local ({eq_l_nombre}):", 1.01, 20.0, 2.10)
        
    with col_v2:
        st.markdown("#### ⚡ Calculadora de Volatilidad")
        volatilidad = "Alta 🔥" if abs(pts_loc - pts_vis) <= 3 else "Moderada ⚖️"
        st.metric("Nivel de Volatilidad del Partido", volatilidad)

    if 'goles_ft_loc' in locals():
        fig_heat = generar_matriz_calor_marcadores(goles_ft_loc, goles_ft_vis)
        st.pyplot(fig_heat)
        
        prob_implicita_cuota = (1 / cuota_loc) * 100
        prob_modelo = np.mean(goles_ft_loc > goles_ft_vis) * 100
        edge = prob_modelo - prob_implicita_cuota
        
        if edge > 5.0:
            st.success(f"🔥 **¡APUESTA CON ALTO VALOR (EDGE POSITIVO)!**\n\n"
                       f"Probabilidad de tu Modelo: **{prob_modelo:.1f}%** vs Probabilidad de la Cuota: **{prob_implicita_cuota:.1f}%** (Ventaja: **+{edge:.1f}%**)")
        else:
            st.info(f"⚖️ **Cuota Sin Ventaja Clara:** Probabilidad del Modelo: **{prob_modelo:.1f}%** vs Probabilidad de la Cuota: **{prob_implicita_cuota:.1f}%** (Diferencia: {edge:.1f}%)")

# ------------------------------------------------------------------------------
# PESTAÑA 4: HISTORIAL Y PERFORMANCE DE MODELO
# ------------------------------------------------------------------------------
with p4:
    st.subheader("📜 Rendimiento Histórico y Registros de Pronósticos")
    st.dataframe(st.session_state.historial_df, use_container_width=True)
# ==============================================================================
# MÓDULO FINAL: GRÁFICAS DE INERCIA POR EQUIPO Y DECISIÓN AUTOMÁTICA DEL DUELO
# ==============================================================================


def _inercia_tabla_liga(datos_equipos):
  """Construye un DataFrame con datos planos e inercia/química para toda la liga."""
  filas = []
  for eq, m in datos_equipos.items():
    pj = max(1.0, float(m.get("pj", 1)))
    gf = float(m.get("gf", 1.2))
    gc = float(m.get("gc", 1.2))
    corners = float(m.get("corners", 5.0))
    tarjetas = float(m.get("tarjetas", 2.2))

    # Puntos estimados por partido bajo regla: victoria=3, empate=1, derrota=0
    diff_g = gf - gc
    if diff_g >= 0.45:
      pts_partido = 2.4
    elif diff_g >= 0.10:
      pts_partido = 1.8
    elif diff_g > -0.15:
      pts_partido = 1.2
    elif diff_g > -0.50:
      pts_partido = 0.6
    else:
      pts_partido = 0.2

    pts_acum = round(pts_partido * pj, 1)

    # Química / Inercia (0-100): goles anotados, balance, córners y disciplina (tarjetas)
    s_gf = np.clip((gf / 2.8) * 30.0, 0.0, 30.0)
    s_bal = np.clip(((diff_g + 2.0) / 4.5) * 25.0, 0.0, 25.0)
    s_cor = np.clip(((corners - 2.0) / 6.0) * 20.0, 0.0, 20.0)
    s_pts = np.clip((pts_partido / 3.0) * 15.0, 0.0, 15.0)
    s_dis = np.clip(((4.5 - tarjetas) / 3.0) * 10.0, 0.0, 10.0) # menos tarjetas = mejor química

    inercia = round(float(np.clip(s_gf + s_bal + s_cor + s_pts + s_dis, 10.0, 99.0)), 1)

    filas.append({
        "Equipo": eq,
        "Inercia": inercia,
        "Pts_Est": pts_acum,
        "Goles_Prom": round(gf, 2),
        "GC_Prom": round(gc, 2),
        "Corners_Prom": round(corners, 1),
        "Tarjetas_Prom": round(tarjetas, 1),
    })

  df = pd.DataFrame(filas)
  if df.empty:
    return df
  return df.sort_values(by="Inercia", ascending=False).reset_index(drop=True)


if (
    "datos_equipos" in locals()
    and datos_equipos
    and "eq_loc" in locals()
    and "eq_vis" in locals()
):
  st.divider()
  st.markdown("## 📊 Inercia de la Liga, Gráficas y Decisión Automática")

  _df_liga = _inercia_tabla_liga(datos_equipos)

  if not _df_liga.empty:
    _g1, _g2, _g3 = st.columns(3)
    with _g1:
      st.markdown("**🔥 Inercia / Química por Equipo**")
      st.bar_chart(_df_liga.set_index("Equipo")["Inercia"], use_container_width=True)
    with _g2:
      st.markdown("**⚽ Goles Anotados (Prom.) por Equipo**")
      st.bar_chart(_df_liga.set_index("Equipo")["Goles_Prom"], use_container_width=True)
    with _g3:
      st.markdown("**🚩 Córners (Prom.) por Equipo**")
      st.bar_chart(_df_liga.set_index("Equipo")["Corners_Prom"], use_container_width=True)

    with st.expander("📋 Ver tabla completa (Datos planos vs. Inercia / Puntos)", expanded=False):
      st.dataframe(_df_liga, use_container_width=True, hide_index=True)

  # --- COMPARATIVA AUTOMÁTICA DEL PARTIDO SELECCIONADO ARRIBA ---
  _fila_l = _df_liga[_df_liga["Equipo"] == eq_loc].iloc[0]
  _fila_v = _df_liga[_df_liga["Equipo"] == eq_vis].iloc[0]

  # Ajuste de localía/visita sobre la inercia y química
  _iner_loc_efectiva = round(float(np.clip(_fila_l["Inercia"] * 1.07, 10.0, 99.5)), 1)
  _iner_vis_efectiva = round(float(np.clip(_fila_v["Inercia"] * 0.94, 10.0, 97.0)), 1)
  _dif_iner = round(_iner_loc_efectiva - _iner_vis_efectiva, 1)

  # Comparativa de datos planos (ataque/defensa/córners/tarjetas)
  _ventaja_plana = round(
      ((_fila_l["Goles_Prom"] - _fila_v["GC_Prom"]) - (_fila_v["Goles_Prom"] - _fila_l["GC_Prom"])) * 10
      + (_fila_l["Corners_Prom"] - _fila_v["Corners_Prom"]) * 1.5
      + (_fila_v["Tarjetas_Prom"] - _fila_l["Tarjetas_Prom"]) * 1.5,
      1,
  )

  st.markdown(f"### ⚔️ Comparativa Automática: **{eq_loc} (Local)** vs. **{eq_vis} (Visita)**")
  _c1, _c2, _c3, _c4 = st.columns(4)
  _c1.metric(f"Inercia {eq_loc} (Casa)", f"{_iner_loc_efectiva}/100", f"{_dif_iner:+.1f} vs Visita")
  _c2.metric(f"Inercia {eq_vis} (Visita)", f"{_iner_vis_efectiva}/100")
  _c3.metric("Goles / Córners / Tarj. (Loc)", f"{_fila_l['Goles_Prom']} / {_fila_l['Corners_Prom']} / {_fila_l['Tarjetas_Prom']}")
  _c4.metric("Goles / Córners / Tarj. (Vis)", f"{_fila_v['Goles_Prom']} / {_fila_v['Corners_Prom']} / {_fila_v['Tarjetas_Prom']}")

  # Simulación rápida con inercia + datos planos para decisión automática
  _lam_l = max(0.2, ((_fila_l["Goles_Prom"] + _fila_v["GC_Prom"]) / 2.0) * float(np.clip(1.0 + _dif_iner * 0.004, 0.75, 1.35)))
  _lam_v = max(0.2, ((_fila_v["Goles_Prom"] + _fila_l["GC_Prom"]) / 2.0) * float(np.clip(1.0 - _dif_iner * 0.004, 0.75, 1.35)))
  _s_l = np.random.poisson(_lam_l, 10000)
  _s_v = np.random.poisson(_lam_v, 10000)
  _p_l = float(np.mean(_s_l > _s_v) * 100)
  _p_e = float(np.mean(_s_l == _s_v) * 100)
  _p_v = float(np.mean(_s_l < _s_v) * 100)
  _p_o25 = float(np.mean((_s_l + _s_v) > 2.5) * 100)

  # Decisión automática
  if _dif_iner >= 12 and _ventaja_plana >= 2.0 and _p_l >= 52.0:
    _decision = f"✅ **DECISIÓN AUTOMÁTICA: GANA {eq_loc.upper()} (LOCAL)** — La inercia, química y datos planos respaldan al local ({_p_l:.1f}%)."
    st.success(_decision)
  elif _dif_iner <= -12 and _ventaja_plana <= -2.0 and _p_v >= 50.0:
    _decision = f"✅ **DECISIÓN AUTOMÁTICA: GANA {eq_vis.upper()} (VISITA)** — La inercia y química superan la localía ({_p_v:.1f}%)."
    st.success(_decision)
  elif abs(_dif_iner) < 12 and _p_o25 >= 58.0:
    _decision = f"⚽ **DECISIÓN AUTOMÁTICA: IR A OVER 2.5 GOLES** — Fuerzas parejas en inercia, pero el ritmo ofensivo/córners apunta a partido abierto ({_p_o25:.1f}%)."
    st.info(_decision)
  elif abs(_dif_iner) < 10 and _p_e >= 27.0:
    _decision = f"⚠️ **DECISIÓN AUTOMÁTICA: PARTIDO TRAMPA / DOBLE OPORTUNIDAD** — Inercias muy cercanas ({abs(_dif_iner):.1f} pts) y buen margen de empate ({_p_e:.1f}%). Evitar 1X2 seco en parlay."
    st.warning(_decision)
  else:
    _fav = eq_loc if _p_l >= _p_v else eq_vis
    _prob_fav = max(_p_l, _p_v)
    _decision = f"⚖️ **DECISIÓN AUTOMÁTICA: TENDENCIA A {_fav.upper()} ({_prob_fav:.1f}%)** — Revisa si conviene Doble Oportunidad o línea de goles antes de meterlo a parlay."
    st.info(_decision)

  st.caption(
      f"Proyección por inercia (10,000 sim.): **{eq_loc} {np.mean(_s_l):.2f}** - **{np.mean(_s_v):.2f} {eq_vis}** "
      f"| Probabilidades: **Local {_p_l:.1f}%** · **Empate {_p_e:.1f}%** · **Visita {_p_v:.1f}%** · **Over 2.5 {_p_o25:.1f}%**"
  )

# ==============================================================================
# BLOQUE FINAL UNIFICADO: BUCLE INTEGRAL + OLA + HISTORIAL AUTO Y ACIERTOS
# ==============================================================================
import json
import os
import altair as alt

_HISTORIAL_BUCLE_FILE = "historial_bucle_auto.json"


def _bf_cargar_historial():
  if "bf_historial_bucle" not in st.session_state:
    if os.path.exists(_HISTORIAL_BUCLE_FILE):
      try:
        with open(_HISTORIAL_BUCLE_FILE, "r", encoding="utf-8") as f:
          loaded = json.load(f)
          st.session_state.bf_historial_bucle = (
              loaded if isinstance(loaded, list) else []
          )
      except Exception:
        st.session_state.bf_historial_bucle = []
    else:
      st.session_state.bf_historial_bucle = []
  return st.session_state.bf_historial_bucle


def _bf_guardar_historial(registros):
  st.session_state.bf_historial_bucle = registros
  try:
    with open(_HISTORIAL_BUCLE_FILE, "w", encoding="utf-8") as f:
      json.dump(registros, f, ensure_ascii=False, indent=2)
  except Exception:
    pass


def _bf_analizar_ciclo(m):
  gf = float(m.get("gf", 1.2))
  gc = float(m.get("gc", 1.2))
  corners = float(m.get("corners", 5.0))
  tarjetas = float(m.get("tarjetas", 2.2))

  seq_raw = (
      m.get("u5")
      or m.get("ultimos_5")
      or m.get("forma_u5")
      or m.get("racha")
      or ""
  )
  if isinstance(seq_raw, (list, tuple)):
    tokens = [str(x).strip().upper() for x in seq_raw if str(x).strip()]
  else:
    tokens = [
        t.strip().upper()
        for t in str(seq_raw).replace(",", "-").split("-")
        if t.strip()
    ]

  if tokens:
    tokens = tokens[-5:]
    pts_u5 = sum(
        3 if t in ("W", "V", "G", "1") else (1 if t in ("D", "E", "X") else 0)
        for t in tokens
    )
    victorias = sum(1 for t in tokens if t in ("W", "V", "G", "1"))
    empates = sum(1 for t in tokens if t in ("D", "E", "X"))
    derrotas = sum(
        1 for t in tokens if t not in ("W", "V", "G", "1", "D", "E", "X")
    )

    ultimo_tk = tokens[-1]
    if ultimo_tk in ("W", "V", "G", "1"):
      tipo_racha = "W"
    elif ultimo_tk in ("D", "E", "X"):
      tipo_racha = "D"
    else:
      tipo_racha = "L"

    rachas_seg = 0
    for tk in reversed(tokens):
      es_w = tk in ("W", "V", "G", "1")
      es_d = tk in ("D", "E", "X")
      es_l = not es_w and not es_d
      if (
          (tipo_racha == "W" and es_w)
          or (tipo_racha == "D" and es_d)
          or (tipo_racha == "L" and es_l)
      ):
        rachas_seg += 1
      else:
        break

    racha_txt = "-".join(tokens)
  else:
    neto = gf - gc
    if neto >= 0.65:
      pts_u5, victorias, empates, derrotas = 12, 4, 0, 1
      tipo_racha, rachas_seg, racha_txt = "W", 2, "W-W-L-W-W"
    elif neto >= 0.25:
      pts_u5, victorias, empates, derrotas = 9, 2, 3, 0
      tipo_racha, rachas_seg, racha_txt = "D", 1, "W-D-D-W-D"
    elif neto > -0.20:
      pts_u5, victorias, empates, derrotas = 6, 1, 3, 1
      tipo_racha, rachas_seg, racha_txt = "D", 1, "D-W-D-L-D"
    else:
      pts_u5, victorias, empates, derrotas = 3, 1, 0, 4
      tipo_racha, rachas_seg, racha_txt = "L", 2, "L-L-W-L-L"

  s_racha = np.clip((pts_u5 / 15.0) * 32.0, 0.0, 32.0)
  s_ataque = np.clip((gf / 2.8) * 24.0, 0.0, 24.0)
  s_defensa = np.clip(((2.6 - gc) / 2.6) * 20.0, 0.0, 20.0)
  s_ritmo = np.clip(
      ((corners - 2.0) / 6.0) * 14.0 + ((4.5 - tarjetas) / 3.0) * 10.0,
      0.0,
      24.0,
  )
  nivel_ola = round(
      float(np.clip(s_racha + s_ataque + s_defensa + s_ritmo, 8.0, 99.0)), 1
  )

  muchos_ganados = (tipo_racha == "W" and rachas_seg >= 3) or (
      victorias >= 4 and nivel_ola >= 76.0
  )
  seguir_perdiendo = (tipo_racha == "L" and rachas_seg >= 2) or (derrotas >= 3)
  quiebre_activo = derrotas >= 2 or (
      empates >= 2 and pts_u5 <= 6 and nivel_ola < 65.0
  )

  if muchos_ganados:
    fase = "Punta de Ola"
    ajuste = -5.5
    diagnostico = (
        f"⚠️ Próximo a perder / frenar por racha larga ({rachas_seg}G"
        f" seguidos / {victorias}W en U5)"
    )
  elif seguir_perdiendo:
    fase = "Quiebre"
    ajuste = -6.0
    diagnostico = (
        f"🔴 Seguirá perdiendo / racha negativa ({rachas_seg}L seguidos /"
        f" {derrotas}L en U5)"
    )
  elif quiebre_activo:
    fase = "Quiebre"
    ajuste = -4.5
    diagnostico = f"🔴 Quiebre de ciclo ({derrotas}L / {empates}D recientes)"
  elif nivel_ola < 42.0:
    fase = "Fondo"
    ajuste = -2.0
    diagnostico = "⚫ En fondo de ciclo (baja inercia)"
  else:
    fase = "Subiendo"
    ajuste = +3.0
    diagnostico = "🟢 Racha positiva sana / con margen para ganar"

  return {
      "nivel_ola": nivel_ola,
      "fase": fase,
      "ajuste": ajuste,
      "diagnostico": diagnostico,
      "muchos_ganados": muchos_ganados,
      "seguir_perdiendo": seguir_perdiendo,
      "quiebre_activo": quiebre_activo,
      "tipo_racha": tipo_racha,
      "rachas_seg": rachas_seg,
      "victorias": victorias,
      "derrotas": derrotas,
      "empates": empates,
      "racha": racha_txt,
      "gf": gf,
      "gc": gc,
  }


_bf_datos = None
for _sc in (globals(), locals()):
  if (
      "datos_equipos" in _sc
      and isinstance(_sc["datos_equipos"], dict)
      and _sc["datos_equipos"]
  ):
    _bf_datos = _sc["datos_equipos"]
    break

if _bf_datos and len(_bf_datos) >= 2:
  _bf_claves = list(_bf_datos.keys())
  _bf_loc = None
  _bf_vis = None

  for _vl in ("eq_loc", "equipo_local", "local_sel", "sel_local"):
    for _sc in (globals(), locals()):
      if _vl in _sc and _sc[_vl] in _bf_datos:
        _bf_loc = _sc[_vl]
        break
    if _bf_loc is not None:
      break

  for _vv in ("eq_vis", "equipo_visitante", "visita_sel", "sel_visita"):
    for _sc in (globals(), locals()):
      if _vv in _sc and _sc[_vv] in _bf_datos:
        _bf_vis = _sc[_vv]
        break
    if _bf_vis is not None:
      break

  if _bf_loc is None:
    _bf_loc = _bf_claves[0]
  if _bf_vis is None or _bf_vis == _bf_loc:
    _bf_vis = next((c for c in _bf_claves if c != _bf_loc), _bf_claves[0])

  _liga_bf = None
  for _sc in (globals(), locals()):
    if "liga_sel" in _sc and _sc["liga_sel"]:
      _liga_bf = str(_sc["liga_sel"])
      break
  if not _liga_bf:
    _liga_bf = "Liga Activa"

  _al = _bf_analizar_ciclo(_bf_datos[_bf_loc])
  _av = _bf_analizar_ciclo(_bf_datos[_bf_vis])

  _ef_l = round(
      float(np.clip(_al["nivel_ola"] * 1.07 + _al["ajuste"], 10.0, 99.5)), 1
  )
  _ef_v = round(
      float(np.clip(_av["nivel_ola"] * 0.94 + _av["ajuste"], 10.0, 97.0)), 1
  )
  _dif_ef = round(_ef_l - _ef_v, 1)

  _lam_l = max(
      0.2,
      ((_al["gf"] + _av["gc"]) / 2.0)
      * float(np.clip(1.0 + _dif_ef * 0.004, 0.72, 1.35)),
  )
  _lam_v = max(
      0.2,
      ((_av["gf"] + _al["gc"]) / 2.0)
      * float(np.clip(1.0 - _dif_ef * 0.004, 0.72, 1.35)),
  )

  _gl = np.random.poisson(_lam_l, 10000)
  _gv = np.random.poisson(_lam_v, 10000)
  _p_l = round(float(np.mean(_gl > _gv) * 100.0), 1)
  _p_e = round(float(np.mean(_gl == _gv) * 100.0), 1)
  _p_v = round(float(np.mean(_gl < _gv) * 100.0), 1)

  st.divider()
  st.markdown(
      f"### 🔁 Predicción Integral del Bucle: **{_bf_loc} vs. {_bf_vis}**"
  )

  if _al["muchos_ganados"] and (_p_v >= _p_l - 4.0 or _p_e >= 27.0):
    if _p_v > _p_e:
      _pron_fav = f"Gana {_bf_vis}"
      _prob_fav = _p_v
      _msg_tipo = "warn"
      _pred_str = (
          f"⚠️ **PRÓXIMO A PERDER POR RACHA LARGA:** {_bf_loc} lleva muchos"
          f" ganados y el bucle apunta a que **pierda ante {_bf_vis}"
          f" ({_p_v}%)**."
      )
    else:
      _pron_fav = "Empate"
      _prob_fav = _p_e
      _msg_tipo = "warn"
      _pred_str = (
          f"⚠️ **FRENO / EMPATE TRAS RACHA LARGA:** {_bf_loc} acumula muchos"
          f" ganados y apunta a **empatar ({_p_e}%)** o caer ante {_bf_vis}"
          f" ({_p_v}%)."
      )
  elif _av["muchos_ganados"] and (_p_l >= _p_v - 4.0 or _p_e >= 27.0):
    if _p_l > _p_e:
      _pron_fav = f"Gana {_bf_loc}"
      _prob_fav = _p_l
      _msg_tipo = "warn"
      _pred_str = (
          f"⚠️ **PRÓXIMO A PERDER POR RACHA LARGA:** {_bf_vis} lleva muchos"
          f" ganados y el bucle apunta a que **pierda ante {_bf_loc}"
          f" ({_p_l}%)**."
      )
    else:
      _pron_fav = "Empate"
      _prob_fav = _p_e
      _msg_tipo = "warn"
      _pred_str = (
          f"⚠️ **FRENO / EMPATE TRAS RACHA LARGA:** {_bf_vis} acumula muchos"
          f" ganados y apunta a **empatar ({_p_e}%)** o caer ante {_bf_loc}"
          f" ({_p_l}%)."
      )
  elif _al["seguir_perdiendo"] and _p_v >= _p_l:
    _pron_fav = f"Gana {_bf_vis}"
    _prob_fav = _p_v
    _msg_tipo = "warn"
    _pred_str = (
        f"🔴 **SEGUIRÁ PERDIENDO:** {_bf_loc} arrastra racha negativa"
        f" ({_al['racha']}) y el bucle proyecta **victoria de {_bf_vis}"
        f" ({_p_v}%)**."
    )
  elif _av["seguir_perdiendo"] and _p_l >= _p_v:
    _pron_fav = f"Gana {_bf_loc}"
    _prob_fav = _p_l
    _msg_tipo = "warn"
    _pred_str = (
        f"🔴 **SEGUIRÁ PERDIENDO:** {_bf_vis} arrastra racha negativa"
        f" ({_av['racha']}) y el bucle proyecta **victoria de {_bf_loc}"
        f" ({_p_l}%)**."
    )
  elif abs(_dif_ef) < 6.5 and _p_e >= 26.0:
    _pron_fav = "Empate"
    _prob_fav = _p_e
    _msg_tipo = "info"
    _pred_str = (
        f"🤝 **EMPATARÁ:** el equilibrio de ciclo y goles proyecta **Empate"
        f" ({_p_e}%)**."
    )
  elif _p_l >= _p_v and _p_l >= _p_e:
    _pron_fav = f"Gana {_bf_loc}"
    _prob_fav = _p_l
    _msg_tipo = "ok"
    _pred_str = (
        f"🟢 **GANARÁ {_bf_loc.upper()}:** racha y ciclo respaldan victoria"
        f" local (**{_p_l}%**)."
    )
  elif _p_v > _p_l and _p_v >= _p_e:
    _pron_fav = f"Gana {_bf_vis}"
    _prob_fav = _p_v
    _msg_tipo = "ok"
    _pred_str = (
        f"🟢 **GANARÁ {_bf_vis.upper()}:** racha y ciclo respaldan victoria"
        f" visitante (**{_p_v}%**)."
    )
  else:
    _pron_fav = "Empate"
    _prob_fav = _p_e
    _msg_tipo = "info"
    _pred_str = (
        f"🤝 **EMPATARÁ:** simulación favorable al **Empate ({_p_e}%)**."
    )

  if _msg_tipo == "warn":
    st.warning(_pred_str)
  elif _msg_tipo == "ok":
    st.success(_pred_str)
  else:
    st.info(_pred_str)

  # Guardado automático en historial_bucle_auto.json cuando cambia el cruce o pronóstico
  _hist_bf = _bf_cargar_historial()
  _partido_bf = f"{_bf_loc} vs. {_bf_vis}"
  _firma_bf = (
      f"{_liga_bf}|{_partido_bf}|{_pron_fav}|"
      f"{_al['nivel_ola']}|{_av['nivel_ola']}|{_al['racha']}|{_av['racha']}"
  )
  if st.session_state.get("bf_ultima_firma") != _firma_bf:
    _ya_esta_pendiente = any(
        item.get("Liga") == _liga_bf
        and item.get("Partido") == _partido_bf
        and item.get("Pronóstico Más Favorable") == _pron_fav
        and item.get("Estado Control") == "Pendiente"
        for item in _hist_bf
    )
    if not _ya_esta_pendiente:
      _hist_bf.append({
          "Liga": _liga_bf,
          "Partido": _partido_bf,
          "Pronóstico Más Favorable": _pron_fav,
          "Prob. Est. (%)": _prob_fav,
          "Ola Loc / Vis": f"{_al['nivel_ola']} / {_av['nivel_ola']}",
          "Racha Loc / Vis": f"{_al['racha']} | {_av['racha']}",
          "Estado Control": "Pendiente",
      })
      _bf_guardar_historial(_hist_bf)
    st.session_state.bf_ultima_firma = _firma_bf

  _m1, _m2, _m3 = st.columns(3)
  _m1.metric(f"Gana {_bf_loc}", f"{_p_l}%", _al["diagnostico"])
  _m2.metric("Empate", f"{_p_e}%")
  _m3.metric(f"Gana {_bf_vis}", f"{_p_v}%", _av["diagnostico"])

  _filas_bf = []
  for _eq_n, _m_n in _bf_datos.items():
    _an = _bf_analizar_ciclo(_m_n)
    if _eq_n == _bf_loc:
      _fp = _an["nivel_ola"] + _an["ajuste"] + 4.0
      _fr = _av["nivel_ola"] + _av["ajuste"] - 3.0
      _riv = _bf_vis
    elif _eq_n == _bf_vis:
      _fp = _an["nivel_ola"] + _an["ajuste"] - 3.0
      _fr = _al["nivel_ola"] + _al["ajuste"] + 4.0
      _riv = _bf_loc
    else:
      _fp = _an["nivel_ola"] + _an["ajuste"]
      _fr = _al["nivel_ola"] + _al["ajuste"]
      _riv = _bf_loc

    _dif_n = _fp - _fr
    if _an["muchos_ganados"] and _dif_n < 10.0:
      _pred_n = "Próximo a perder / empatar (racha larga)"
    elif _an["seguir_perdiendo"] and _dif_n <= 4.0:
      _pred_n = "Seguirá perdiendo"
    elif _dif_n >= 8.0:
      _pred_n = "Ganará"
    elif _dif_n <= -8.0:
      _pred_n = "Perderá"
    else:
      _pred_n = "Empate"

    _filas_bf.append({
        "Equipo": _eq_n,
        "Rival Ref.": _riv,
        "Ola": _an["nivel_ola"],
        "Fase": _an["fase"],
        "Racha U5": _an["racha"],
        "Predicción Bucle": _pred_n,
        "Diagnóstico": _an["diagnostico"],
    })

  _df_bf = pd.DataFrame(_filas_bf)
  _df_bf["_ord"] = _df_bf["Equipo"].apply(
      lambda x: 0 if x == _bf_loc else (1 if x == _bf_vis else 2)
  )
  _df_bf = _df_bf.sort_values(
      by=["_ord", "Ola"], ascending=[True, False]
  ).drop(columns=["_ord"])

  _graf_bf = (
      alt.Chart(_df_bf)
      .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
      .encode(
          x=alt.X("Equipo:N", sort=None, title="Equipo"),
          y=alt.Y(
              "Ola:Q",
              scale=alt.Scale(domain=[0, 100]),
              title="Nivel de Ola (0-100)",
          ),
          color=alt.Color(
              "Fase:N",
              title="Fase del Bucle",
              scale=alt.Scale(
                  domain=["Subiendo", "Punta de Ola", "Quiebre", "Fondo"],
                  range=["#22c55e", "#f59e0b", "#ef4444", "#64748b"],
              ),
          ),
          tooltip=[
              "Equipo",
              "Rival Ref.",
              "Ola",
              "Racha U5",
              "Predicción Bucle",
              "Diagnóstico",
          ],
      )
      .properties(height=300)
  )
  st.altair_chart(_graf_bf, use_container_width=True)
  st.dataframe(_df_bf, use_container_width=True, hide_index=True)

  # Dashboard de control de aciertos
  st.markdown("### 📊 Dashboard de Control de Aciertos (`historial_bucle_auto.json`)")
  _dc1, _dc2 = st.columns([3, 1])
  with _dc2:
    if st.button(
        "🗑️ Limpiar Historial", key="bf_limpiar_hist", use_container_width=True
    ):
      _bf_guardar_historial([])
      st.session_state.bf_ultima_firma = None
      st.rerun()

  if _hist_bf:
    _df_h = pd.DataFrame(_hist_bf)
    _tot_h = len(_df_h)
    _ok_h = int((_df_h["Estado Control"] == "Acierto").sum())
    _ko_h = int((_df_h["Estado Control"] == "Fallo").sum())
    _cerr_h = _ok_h + _ko_h
    _efec_h = round((_ok_h / _cerr_h) * 100.0, 1) if _cerr_h > 0 else 0.0

    _hm1, _hm2, _hm3, _hm4 = st.columns(4)
    _hm1.metric("Partidos Medidos", _tot_h)
    _hm2.metric("Aciertos", _ok_h)
    _hm3.metric("Fallos", _ko_h)
    _hm4.metric("Efectividad", f"{_efec_h}%" if _cerr_h > 0 else "Pendiente")

    _hg1, _hg2 = st.columns(2)
    with _hg1:
      st.bar_chart(
          _df_h["Pronóstico Más Favorable"].value_counts(),
          use_container_width=True,
      )
    with _hg2:
      st.bar_chart(
          _df_h["Estado Control"].value_counts(), use_container_width=True
      )

    st.dataframe(_df_h, use_container_width=True, hide_index=True)

    for _idx_h in range(len(_hist_bf) - 1, -1, -1):
      _item_h = _hist_bf[_idx_h]
      _hr1, _hr2, _hr3 = st.columns([4, 1, 1])
      with _hr1:
        st.write(
            f"**{_item_h['Partido']}** ({_item_h['Liga']}) ->"
            f" **{_item_h['Pronóstico Más Favorable']}**"
            f" ({_item_h['Prob. Est. (%)']}%) | {_item_h['Estado Control']}"
        )
      with _hr2:
        if st.button(
            "Acierto ✅", key=f"bf_ok_{_idx_h}", use_container_width=True
        ):
          _hist_bf[_idx_h]["Estado Control"] = "Acierto"
          _bf_guardar_historial(_hist_bf)
          st.rerun()
      with _hr3:
        if st.button(
            "Fallo ❌", key=f"bf_ko_{_idx_h}", use_container_width=True
        ):
          _hist_bf[_idx_h]["Estado Control"] = "Fallo"
          _bf_guardar_historial(_hist_bf)
          st.rerun()
  else:
    st.info(
        "Aún no hay registros guardados. Cambia de partido o actualiza datos"
        " para registrar automáticamente el pronóstico más favorable."
    )
