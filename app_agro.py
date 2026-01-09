import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import datetime

# --- CONFIGURAÇÃO INICIAL ---
st.set_page_config(page_title="AgroClima Pro", page_icon="🌾", layout="wide")

# --- SUAS CHAVES ---
API_KEY = "20c43b16594d6a69db1778b501eba5c5"

# --- PARÂMETROS ---
CULTURAS = {
    "Café": {"t_min": 18, "t_max": 28},
    "Soja": {"t_min": 20, "t_max": 30},
    "Milho": {"t_min": 15, "t_max": 32}
}

# --- LÓGICA DE NEGÓCIO ---
def analisar_operacoes(cultura, temp, umid, vento, chuva_prob):
    # 1. Pulverização
    pulv = {"status": "success", "titulo": "Pulverização", "msg": "Condições ideais de aplicação."}
    if vento > 10: pulv = {"status": "error", "titulo": "Pulverização", "msg": "Risco de deriva (Vento > 10km/h)."}
    elif vento < 3: pulv = {"status": "error", "titulo": "Pulverização", "msg": "Inversão térmica (Vento < 3km/h)."}
    elif temp > 30: pulv = {"status": "error", "titulo": "Pulverização", "msg": "Alta evaporação (> 30°C)."}
    elif umid < 50: pulv = {"status": "error", "titulo": "Pulverização", "msg": "Umidade baixa (< 50%)."}
    elif chuva_prob > 0.7: pulv = {"status": "error", "titulo": "Pulverização", "msg": "Risco alto de chuva."}

    # 2. Colheita
    colheita = {"status": "success", "titulo": "Colheita", "msg": "Máquinas liberadas no campo."}
    if chuva_prob > 0.5: colheita = {"status": "error", "titulo": "Colheita", "msg": "Paralisar: Chuva detectada."}
    elif umid > 90: colheita = {"status": "warning", "titulo": "Colheita", "msg": "Atenção: Umidade do grão alta."}

    # 3. Plantio
    plantio = {"status": "warning", "titulo": "Plantio", "msg": "Aguardar condições ideais."}
    t_min = CULTURAS[cultura]["t_min"]
    t_max = CULTURAS[cultura]["t_max"]
    
    if t_min <= temp <= t_max:
        if umid > 60:
            plantio = {"status": "success", "titulo": "Plantio", "msg": "Solo com umidade favorável."}
        else:
            plantio = {"status": "warning", "titulo": "Plantio", "msg": "Solo seco. Aguarde chuva."}
    else:
        plantio = {"status": "error", "titulo": "Plantio", "msg": f"Temp. fora da janela ({t_min}-{t_max}°C)."}

    return pulv, colheita, plantio

# --- FUNÇÕES ÚTEIS ---
def buscar_dados(cidade):
    try:
        link_atual = f"https://api.openweathermap.org/data/2.5/weather?q={cidade},BR&appid={API_KEY}&units=metric&lang=pt_br"
        link_prev = f"https://api.openweathermap.org/data/2.5/forecast?q={cidade},BR&appid={API_KEY}&units=metric&lang=pt_br"
        return requests.get(link_atual).json(), requests.get(link_prev).json()
    except:
        return None, None

def saudacao():
    hora = datetime.now().hour
    if 5 <= hora < 12: return "Bom dia"
    elif 12 <= hora < 18: return "Boa tarde"
    else: return "Boa noite"

# --- CSS E ESTILIZAÇÃO AVANÇADA ---
st.markdown("""
<style>
    /* Importando Google Material Symbols (Ícones Reais) */
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@24,400,0,0');

    .stApp {
        background-image: linear-gradient(rgba(0, 0, 0, 0.7), rgba(0, 0, 0, 0.7)), 
        url("https://images.unsplash.com/photo-1500382017468-9049fed747ef?ixlib=rb-1.2.1&auto=format&fit=crop&w=1920&q=80");
        background-size: cover;
        background-attachment: fixed;
    }
    
    h1, h2, h3, p, label { color: #ffffff !important; font-family: 'Segoe UI', sans-serif; }
    
    /* Metrics Glass */
    div[data-testid="stMetric"] {
        background-color: rgba(255, 255, 255, 0.05); 
        border-radius: 12px; padding: 15px;
        backdrop-filter: blur(12px); 
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
    }
    div[data-testid="stMetricValue"] { color: #ffffff !important; font-weight: 300; }
    div[data-testid="stMetricLabel"] { color: #FFD700 !important; font-weight: 600; text-transform: uppercase; letter-spacing: 1px; font-size: 0.8rem; }
    
    /* Botão */
    .stButton>button {
        background-color: #2E7D32; color: white; border-radius: 8px; border: none;
        padding: 12px; font-weight: 600; width: 100%; text-transform: uppercase;
        letter-spacing: 1px; transition: 0.3s;
    }
    .stButton>button:hover { background-color: #4CAF50; transform: translateY(-2px); }

    /* CARD CUSTOMIZADO HTML */
    .custom-card {
        background-color: rgba(30, 30, 30, 0.6);
        border-left: 4px solid #ddd;
        border-radius: 8px;
        padding: 15px;
        margin-bottom: 10px;
        backdrop-filter: blur(5px);
        transition: 0.3s;
    }
    .custom-card:hover { transform: translateY(-3px); }
    
    .status-success { border-left-color: #00E676; }
    .status-warning { border-left-color: #FFea00; }
    .status-error { border-left-color: #FF1744; }

    .card-header { display: flex; align-items: center; margin-bottom: 8px; }
    .material-symbols-outlined { font-size: 24px; margin-right: 10px; }
    .status-success .material-symbols-outlined { color: #00E676; }
    .status-warning .material-symbols-outlined { color: #FFea00; }
    .status-error .material-symbols-outlined { color: #FF1744; }
    
    .card-title { font-weight: bold; font-size: 1rem; color: white; margin: 0; }
    .card-text { font-size: 0.9rem; color: #cccccc; margin: 0; line-height: 1.4; }

</style>
""", unsafe_allow_html=True)

# --- FUNÇÃO PARA RENDERIZAR O CARD HTML ---
def render_card(icone_nome, dados):
    cor_classe = f"status-{dados['status']}"
    html = f"""
    <div class="custom-card {cor_classe}">
        <div class="card-header">
            <span class="material-symbols-outlined">{icone_nome}</span>
            <p class="card-title">{dados['titulo']}</p>
        </div>
        <p class="card-text">{dados['msg']}</p>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

# --- INTERFACE ---
col_head1, col_head2 = st.columns([4, 1])
with col_head1:
    st.title("AgroClima")
    st.caption(f"{saudacao()}, Produtor! Monitoramento avançado. ")

# INPUTS
c_cidade, c_cultura, c_btn = st.columns([3, 2, 1])
with c_cidade:
    cidade = st.text_input("Localização", "Nepomuceno")
with c_cultura:
    cultura = st.selectbox("Cultura", list(CULTURAS.keys()))
with c_btn:
    st.write("") # Espaço para alinhar
    st.write("")
    atualizar = st.button("BUSCAR DADOS")

if cidade:
    atual, prev = buscar_dados(cidade)
    
    if atual and atual.get("cod") == 200:
        # VARIÁVEIS
        temp = atual['main']['temp']
        umid = atual['main']['humidity']
        vento = atual['wind']['speed'] * 3.6
        chuva_prob = 0 
        
        st.markdown("---")
        
        # 1. MÉTRICAS (MANTIDAS LIMPAS)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("TEMPERATURA", f"{temp:.0f}°C")
        c2.metric("UMIDADE", f"{umid}%")
        c3.metric("VENTO", f"{vento:.1f} km/h")
        c4.metric("SENSAÇÃO", f"{atual['main']['feels_like']:.0f}°C")
        
        st.markdown("<br>", unsafe_allow_html=True)

        # 2. CARDS PROFISSIONAIS (HTML/CSS)
        res_pulv, res_colheita, res_plantio = analisar_operacoes(cultura, temp, umid, vento, chuva_prob)
        
        col_op1, col_op2, col_op3 = st.columns(3)
        
        with col_op1:
            # Ícone: water_drop (Pulverização)
            render_card("water_drop", res_pulv)
            
        with col_op2:
            # Ícone: agriculture (Colheita)
            render_card("agriculture", res_colheita)
            
        with col_op3:
            # Ícone: sprout (Plantio)
            render_card("spa", res_plantio)

        # 3. GRÁFICO LIMPO (CORRIGIDO)
        st.markdown("---")
        lista_dados = []
        for item in prev['list'][:8]: 
            hora = item['dt_txt'].split(" ")[1][:5]
            lista_dados.append({"Hora": hora, "Temp": item['main']['temp']})
            
        df = pd.DataFrame(lista_dados)
        
        # Criação do gráfico definindo a cor principal aqui para evitar erros
        fig = px.area(df, x="Hora", y="Temp", title="Previsão 24h", markers=True,
                      color_discrete_sequence=['#FFD700'])
        
        # Estilo "Clean" do gráfico
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', 
            plot_bgcolor='rgba(0,0,0,0)',
            font={'color': 'white'}, 
            yaxis=dict(showgrid=False, visible=False), 
            xaxis=dict(showgrid=False, color='#aaaaaa'),
            showlegend=False,
            margin=dict(l=0, r=0, t=30, b=0)
        )
        
        # CORREÇÃO DO ERRO: Usamos 'fillcolor' (junto) ao invés de 'fill_color'
        fig.update_traces(line_color='#FFD700', fillcolor='rgba(255, 215, 0, 0.1)')
        
        st.plotly_chart(fig, use_container_width=True)
    
    elif atual:
        st.error("Cidade não localizada.")