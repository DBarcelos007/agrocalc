# app.py
# 🌱AgroCalc🚜 - versão Streamlit com hora correta de Brasília
# Autor: Junior Carvalho / Conversão ChatGPT

import streamlit as st
import pandas as pd
import requests
import matplotlib.pyplot as plt
from fpdf import FPDF
import tempfile
import os
from datetime import datetime
import pytz

st.set_page_config(page_title="🌱AgroCalc🚜", layout="wide")

# ---------------------------
# Menu lateral
# ---------------------------
menu = ["Início", "Cálculo de Produtividade", "Comparador de Culturas"]
choice = st.sidebar.selectbox("📋 Menu", menu)

# ---------------------------
# Banco de culturas
# ---------------------------
culturas = {
    "Milho": {"entre_linhas": 0.70, "entre_plantas": 0.25, "produtividade_media": 9000},
    "Soja": {"entre_linhas": 0.45, "entre_plantas": 0.10, "produtividade_media": 3500},
    "Feijão": {"entre_linhas": 0.50, "entre_plantas": 0.08, "produtividade_media": 2500},
    "Trigo": {"entre_linhas": 0.20, "entre_plantas": 0.05, "produtividade_media": 4000},
    "Algodão": {"entre_linhas": 0.90, "entre_plantas": 0.25, "produtividade_media": 5000},
    "Girassol": {"entre_linhas": 0.70, "entre_plantas": 0.25, "produtividade_media": 3000},
    "Sorgo": {"entre_linhas": 0.50, "entre_plantas": 0.10, "produtividade_media": 4500},
    "Amendoim": {"entre_linhas": 0.40, "entre_plantas": 0.10, "produtividade_media": 3200},
    "Arroz": {"entre_linhas": 0.25, "entre_plantas": 0.05, "produtividade_media": 6000},
    "Cana-de-Açúcar": {"entre_linhas": 1.50, "entre_plantas": 0.50, "produtividade_media": 80000},
    "Batata": {"entre_linhas": 0.80, "entre_plantas": 0.25, "produtividade_media": 25000},
    "Cenoura": {"entre_linhas": 0.25, "entre_plantas": 0.05, "produtividade_media": 30000},
    "Pastagem (Brachiaria)": {"entre_linhas": 0.40, "entre_plantas": 0.05, "produtividade_media": 12000},
    "Capim Mombaça": {"entre_linhas": 0.60, "entre_plantas": 0.10, "produtividade_media": 20000}
}

# ---------------------------
# Função para fator climático
# ---------------------------
def obter_fator_clima(lat, lon):
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=temperature_2m,precipitation&forecast_days=3&timezone=auto"
        r = requests.get(url, timeout=8)
        r.raise_for_status()
        data = r.json()
        temps = data.get('hourly', {}).get('temperature_2m', [])
        precs = data.get('hourly', {}).get('precipitation', [])
        if not temps or not precs:
            return 1.0
        temp_mean = sum(temps)/len(temps)
        prec_total = sum(precs)
        if 20 <= temp_mean <= 28:
            temp_factor = 1.05
        elif 15 <= temp_mean < 20 or 28 < temp_mean <= 32:
            temp_factor = 1.00
        else:
            temp_factor = 0.92
        if 10 <= prec_total <= 60:
            prec_factor = 1.05
        elif 1 <= prec_total < 10 or 60 < prec_total <= 120:
            prec_factor = 1.00
        else:
            prec_factor = 0.88
        factor = temp_factor * prec_factor
        factor = max(0.7, min(factor, 1.25))
        return factor
    except Exception:
        return 1.0

# ---------------------------
# Funções de gráficos
# ---------------------------
def fig_produto(cultura, prod_media, prod_ajustada):
    fig, ax = plt.subplots(figsize=(6,3))
    bars = ax.bar(["Média (kg/ha)", "Ajustada (kg/ha)"], [prod_media, prod_ajustada], color=["#6ab04c", "#f0932b"])
    ax.set_title(f"Produtividade - {cultura}")
    ax.set_ylabel("kg / ha")
    for rect in bars:
        height = rect.get_height()
        ax.text(rect.get_x() + rect.get_width()/2.0, height, f"{int(height):,}", ha='center', va='bottom')
    plt.tight_layout()
    return fig

def fig_tabela_comparacao(df):
    fig, ax = plt.subplots(figsize=(8, max(2, 0.5 + 0.5*len(df))))
    ax.axis('off')
    table = ax.table(cellText=df.values, colLabels=df.columns, loc='center', cellLoc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.2)
    plt.tight_layout()
    return fig

# ---------------------------
# Estados
# ---------------------------
if 'ultimo_relatorio' not in st.session_state:
    st.session_state['ultimo_relatorio'] = None
if 'ultimo_comparacao' not in st.session_state:
    st.session_state['ultimo_comparacao'] = None

# ---------------------------
# Função para pegar hora de Brasília
# ---------------------------
def hora_brasilia():
    brt = pytz.timezone('America/Sao_Paulo')
    return datetime.now(brt).strftime("%Y-%m-%d %H:%M:%S")

# ---------------------------
# Aqui continua o restante do app: páginas, cálculo, comparador e exportação PDF/CSV
# (o código completo que você recebeu anteriormente deve ser colocado aqui)
