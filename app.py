import streamlit as st
import json
import os
import folium
import streamlit.components.v1 as components
from geopy.geocoders import Nominatim

# --- CONFIGURAÇÃO E DESIGN RESPONSIVO ---
st.set_page_config(layout="wide", page_title="Gabriel Sabino - Hub")

st.markdown("""
    <style>
    /* Fundo e Container Geral */
    .stApp { background-color: #F8F9FA; }
    
    /* Header Estilizado */
    .header-branding {
        padding: 15px 25px; background: white; border-radius: 12px;
        border-left: 6px solid #FF6B00; margin-bottom: 20px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        display: flex; justify-content: space-between; align-items: center;
    }
    
    /* Grid de Cards de Resumo */
    .resumo-card {
        background: white; padding: 20px; border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.02);
        border-bottom: 4px solid #FF6B00; text-align: center;
        transition: transform 0.2s;
    }
    .resumo-card:hover { transform: translateY(-5px); }
    .resumo-val { color: #1B2631; font-size: 28px; font-weight: 800; margin: 0; }
    .resumo-tit { color: #666; font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 1px; }
    
    /* Lista de Projetos (Cards Horizontais) */
    .project-row {
        background: white; padding: 15px 20px; border-radius: 10px;
        margin-bottom: 10px; display: flex; justify-content: space-between;
        align-items: center; border-left: 4px solid #E0E0E0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
    }
    .project-row:hover { border-left-color: #FF6B00; background: #FFFBF7; }
    .tag-local { background: #FDEBD0; color: #D35400; padding: 5px 12px; border-radius: 20px; font-size: 10px; font-weight: bold; }
    
    /* Ajuste para inputs do Streamlit */
    .stTextInput > div > div > input { border-radius: 8px !important; }
    </style>
""", unsafe_allow_html=True)

# --- CABEÇALHO ---
st.markdown("""
    <div class="header-branding">
        <h2 style="margin:0; font-family:sans-serif; font-size: 20px;">GABRIEL SABINO <span style="font-weight:300; color:#ccc;">|</span> OPERATIONAL HUB</h2>
        <div style="color: #FF6B00; font-weight: bold; font-size: 12px;">🛰️ STATUS: ONLINE</div>
    </div>
""", unsafe_allow_html=True)

# --- CARREGAR DADOS ---
DB_FILE = "consultoria_gabriel_data.json"

@st.cache_data
def carregar_dados():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

dados_brutos = carregar_dados()

# --- FILTROS RESPONSIVOS ---
with st.container():
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        f_projeto = st.text_input("🔍 Buscar por Projeto", placeholder="Ex: DUNAS...")
    with col_f2:
        f_local = st.text_input("📍 Buscar por Localidade", placeholder="Ex: RECIFE...")

dados_filtrados = [
    item for item in dados_brutos 
    if f_projeto.upper() in item.get('Projeto', '').upper() 
    and f_local.upper() in item.get('Projeto', '').upper()
]

# --- ABAS ---
tab_mapa, tab_resumo = st.tabs(["🛰️ MONITORAMENTO REAL-TIME", "📊 INSIGHTS DA OPERAÇÃO"])

# --- ABA 1: MAPA (COM ZOOM LOOPING) ---
with tab_mapa:
    if dados_filtrados:
        geolocator = Nominatim(user_agent="sabino_hub_v16")
        coords_list = []
        # Mapa base responsivo
        m = folium.Map(location=[-15.78, -47.93], zoom_start=4, tiles="cartodbpositron", control_scale=True)
        
        for item in dados_filtrados:
            try:
                nome = item['Projeto']
                local = nome.split('/')[0].split('-')[0].strip()
                if "Madalena" in local: local = "Recife, PE"
                loc = geolocator.geocode(f"{local}, Brazil", timeout=10)
                if loc:
                    coords_list.append([loc.latitude, loc.longitude])
                    folium.Marker(
                        [loc.latitude, loc.longitude], 
                        popup=f"<b>{nome}</b>", 
                        icon=folium.Icon(color='orange', icon='user', prefix='fa')
                    ).add_to(m)
            except: continue

        map_html = m._repr_html_()
        zoom_script = f"""
        <script>
        setTimeout(function() {{
            var map_div = document.querySelector('.folium-map');
            var map_obj = window[map_div.id];
            var pts = {coords_list};
            if (pts.length > 0) {{
                var i = 0;
                function move() {{
                    map_obj.flyTo(pts[i], 16, {{ animate: true, duration: 4 }});
                    i = (i + 1) % pts.length;
                    setTimeout(move, 12000);
                }}
                move();
            }}
        }}, 1000);
        </script>
        """
        # Altura dinâmica para o mapa
        components.html(map_html + zoom_script, height=550)
    else:
        st.info("Aguardando dados para exibição no mapa...")

# --- ABA 2: RESUMO EXECUTIVO ---
with tab_resumo:
    if dados_filtrados:
        total = len(dados_filtrados)
        cidades = list(set([i.get('Projeto', '').split('/')[0].strip() for i in dados_filtrados]))
        
        # Grid de métricas (Responsivo via st.columns)
        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown(f'<div class="resumo-card"><p class="resumo-tit">Projetos Ativos</p><p class="resumo-val">{total}</p></div>', unsafe_allow_html=True)
        with m2:
            st.markdown(f'<div class="resumo-card"><p class="resumo-tit">Cidades Cobertas</p><p class="resumo-val">{len(cidades)}</p></div>', unsafe_allow_html=True)
        with m3:
            st.markdown(f'<div class="resumo-card"><p class="resumo-tit">Status</p><p class="resumo-val" style="color:#28B463;">100%</p></div>', unsafe_allow_html=True)
        
        st.markdown("<br><h4 style='color:#1B2631; font-family:sans-serif;'>⚡ Detalhamento das Unidades</h4>", unsafe_allow_html=True)
        
        # Lista visual otimizada
        for item in dados_filtrados:
            p_nome = item.get('Projeto', 'N/A')
            p_local = p_nome.split('/')[0] if '/' in p_nome else "Nacional"
            st.markdown(f"""
                <div class="project-row">
                    <div style="display:flex; flex-direction:column;">
                        <span style="font-weight:bold; color:#1B2631; font-size:14px;">{p_nome}</span>
                        <span style="color:#999; font-size:11px;">Monitoramento Ativo</span>
                    </div>
                    <div class="tag-local">{p_local.upper()}</div>
                </div>
            """, unsafe_allow_html=True)