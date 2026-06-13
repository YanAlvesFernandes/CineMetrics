import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import re

# Configuração da página do Streamlit
st.set_page_config(
    page_title="CineMetrics | Dashboard de Filmes",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilo CSS customizado para visual premium
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&family=Outfit:wght@400;600;700;900&display=swap');
    
    /* Fontes globais */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
    }
    
    /* Customizar Sidebar */
    [data-testid="stSidebar"] {
        background-color: #0E1326;
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Card de métricas customizado */
    .metric-card {
        background: linear-gradient(135deg, #161B30 0%, #0E1326 100%);
        border: 1px solid rgba(255, 51, 102, 0.15);
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(8.5px);
        -webkit-backdrop-filter: blur(8.5px);
        transition: all 0.3s ease;
        margin-bottom: 15px;
    }
    .metric-card:hover {
        transform: translateY(-4px);
        border-color: rgba(255, 51, 102, 0.4);
        box-shadow: 0 12px 40px 0 rgba(255, 51, 102, 0.1);
    }
    .metric-title {
        font-size: 0.85rem;
        text-transform: uppercase;
        color: #A0AEC0;
        font-weight: 600;
        letter-spacing: 0.1em;
        margin-bottom: 8px;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 800;
        color: #FFF;
        background: linear-gradient(45deg, #FFFFFF, #FF3366);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .metric-subtitle {
        font-size: 0.75rem;
        color: #718096;
        margin-top: 5px;
    }
    
    /* Banner de Título */
    .banner-title {
        background: linear-gradient(90deg, #FF3366 0%, #FF66B2 50%, #9933FF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        font-weight: 900;
        letter-spacing: -0.02em;
        margin-bottom: 0px;
    }
    .banner-subtitle {
        color: #A0AEC0;
        font-size: 1.1rem;
        margin-top: 0px;
        margin-bottom: 25px;
    }
    
    /* Badges de Streaming */
    .streaming-badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 8px;
        font-size: 0.75rem;
        font-weight: 700;
        margin-right: 6px;
        margin-bottom: 6px;
        text-transform: uppercase;
        color: #FFF;
    }
    
    /* Badges coloridos por serviço */
    .badge-netflix { background-color: #E50914; }
    .badge-prime { background-color: #00A8E1; }
    .badge-hbo { background-color: #5A2B95; }
    .badge-hbm { background-color: #5A2B95; }
    .badge-disney { background-color: #113CCF; }
    .badge-paramount { background-color: #0064FF; }
    .badge-apple { background-color: #555555; }
    .badge-itunes { background-color: #A2AAAD; color: #000; }
    .badge-peacock { background-color: #00C2E5; color: #000; }
    .badge-mubi { background-color: #000000; border: 1px solid #FFF; }
    .badge-generic { background-color: #4A5568; }
    
    /* Estilo de abas */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #161B30;
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 8px 8px 0px 0px;
        padding: 10px 20px;
        color: #A0AEC0;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FF3366 !important;
        color: white !important;
        font-weight: 700;
        border-color: #FF3366 !important;
    }
</style>
""", unsafe_allow_html=True)


# Função para analisar os prêmios da string
def parse_awards_string(text):
    if not isinstance(text, str) or not text.strip():
        return {
            'Oscars_Won': 0,
            'Oscars_Nominated': 0,
            'Total_Wins': 0,
            'Total_Nominations': 0,
            'Awards_Summary': 'Nenhum prêmio registrado'
        }
        
    text_clean = text.strip()
    
    oscars_won = 0
    oscars_nom = 0
    
    # Detecção de Oscars ganhos
    m_ow = re.search(r'Won (\d+) Oscars?', text_clean, re.IGNORECASE)
    if m_ow:
        oscars_won = int(m_ow.group(1))
        
    # Detecção de indicações ao Oscar
    m_on = re.search(r'Nominated for (\d+) Oscars?', text_clean, re.IGNORECASE)
    if m_on:
        oscars_nom = int(m_on.group(1))
        
    other_major_wins = 0
    other_major_noms = 0
    
    # Detecção de outras vitórias gerais
    generic_wins = 0
    m_gw = re.search(r'(?:Another\s+)?(\d+)\s+wins?', text_clean, re.IGNORECASE)
    if m_gw:
        generic_wins = int(m_gw.group(1))
        
    # Detecção de outras indicações gerais
    generic_noms = 0
    m_gn = re.search(r'(\d+)\s+nominations?', text_clean, re.IGNORECASE)
    if m_gn:
        generic_noms = int(m_gn.group(1))
        
    # Detecção de prêmios específicos (como BAFTA, Golden Globe) para somar se existirem
    for m in re.finditer(r'(Won|Nominated for)\s+(\d+)\s+([a-zA-Z\s]+?)(?:Award|Globes?|Film)', text_clean, re.IGNORECASE):
        status, count, award_name = m.groups()
        count = int(count)
        if "Oscar" in award_name:
            continue
        if "won" in status.lower():
            other_major_wins += count
        else:
            other_major_noms += count

    total_wins = oscars_won + other_major_wins + generic_wins
    total_nominations = oscars_nom + other_major_noms + generic_noms
    
    # Criar um resumo descritivo curto
    summary_parts = []
    if oscars_won > 0:
        summary_parts.append(f"{oscars_won} Oscar" + ("s" if oscars_won > 1 else ""))
    elif oscars_nom > 0:
        summary_parts.append(f"{oscars_nom} Indicação(ões) ao Oscar")
        
    other_parts = []
    if total_wins > oscars_won:
        other_parts.append(f"{total_wins - oscars_won} vitória(s)")
    if total_nominations > oscars_nom:
        other_parts.append(f"{total_nominations - oscars_nom} indicação(ões)")
        
    if other_parts:
        summary_parts.append(", ".join(other_parts))
        
    summary = " | ".join(summary_parts) if summary_parts else "Prêmios de festivais menores"
    
    return {
        'Oscars_Won': oscars_won,
        'Oscars_Nominated': oscars_nom,
        'Total_Wins': total_wins,
        'Total_Nominations': total_nominations,
        'Awards_Summary': summary
    }


# Carregando dados
@st.cache_data
def load_data():
    csv_path = "Top 500 Movies Ranked by Combined Critics and Audience Scores.csv"
    df = pd.read_csv(csv_path)
    
    # Preencher campos nulos com valores padrão
    df['Cast'] = df['Cast'].fillna('Elenco não informado')
    df['Director'] = df['Director'].fillna('Diretor não informado')
    df['Production'] = df['Production'].fillna('Estúdio não informado')
    df['Plot'] = df['Plot'].fillna('Sinopse indisponível.')
    df['Streaming_On'] = df['Streaming_On'].fillna('')
    df['Awards'] = df['Awards'].fillna('')
    
    # Garantir conversões numéricas
    score_cols = [
        'Flickmetrix_Score', 'IMDb_10', 'IMDb_100', 'Metacritic', 
        'Critic_Rating_RT', 'Audience_Rating', 'Letterboxd', 
        'Google_Score', 'Custom_Score'
    ]
    for col in score_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')
        
    # Converter IMDb_10 para escala 0-100 para unificar visualizações se necessário
    df['IMDb_100_Calc'] = df['IMDb_10'] * 10
    
    # Processar prêmios e expandir no DataFrame
    parsed_awards = df['Awards'].apply(parse_awards_string).apply(pd.Series)
    df = pd.concat([df, parsed_awards], axis=1)
    
    return df

df_raw = load_data()


# Helper para atualizar estilo do plotly
def apply_plotly_theme(fig):
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='#E2E8F0',
        title_font_family="'Outfit', sans-serif",
        title_font_color="#FFF",
        legend_title_font_color="#FFF",
        legend_font_color="#E2E8F0",
        margin=dict(l=40, r=40, t=50, b=40),
        xaxis=dict(
            gridcolor='rgba(255,255,255,0.05)',
            linecolor='rgba(255,255,255,0.1)',
            tickfont=dict(color='#A0AEC0')
        ),
        yaxis=dict(
            gridcolor='rgba(255,255,255,0.05)',
            linecolor='rgba(255,255,255,0.1)',
            tickfont=dict(color='#A0AEC0')
        )
    )
    return fig


# --- SIDEBAR (FILTROS) ---
st.sidebar.markdown("<h2 style='text-align: center; color: #FF3366; font-size: 2.2rem; font-weight: 900; margin-bottom: 0px;'>CineMetrics</h2>", unsafe_allow_html=True)
st.sidebar.markdown("<p style='text-align: center; color: #718096; font-size: 0.9rem; margin-top: 0px; margin-bottom: 25px;'>Top 500 Filmes por Notas</p>", unsafe_allow_html=True)

st.sidebar.markdown("### 🔍 Filtros Básicos")

# Filtro por ano
min_year = int(df_raw['Year'].min())
max_year = int(df_raw['Year'].max())
year_range = st.sidebar.slider(
    "Intervalo de Lançamento",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

# Filtro por Gêneros (split nos múltiplos gêneros)
genres_split = df_raw['Genre'].dropna().str.split(', ')
unique_genres = sorted(list(set([g for sublist in genres_split for g in sublist])))
selected_genres = st.sidebar.multiselect(
    "Gêneros do Filme",
    options=unique_genres,
    default=None,
    help="Selecione um ou mais gêneros. Deixe vazio para considerar todos."
)

# Filtro por Idioma
unique_languages = sorted(df_raw['Language'].dropna().unique().tolist())
selected_languages = st.sidebar.multiselect(
    "Idiomas",
    options=unique_languages,
    default=None,
    help="Filtre pelo idioma original. Deixe vazio para todos."
)

# Filtro por Estúdios (Top 20 produções)
top_studios = df_raw['Production'].value_counts().head(20).index.tolist()
selected_studios = st.sidebar.multiselect(
    "Estúdios / Produtoras",
    options=sorted(top_studios),
    default=None,
    help="Selecione produções dos principais estúdios."
)

# Configuração da Nota Combinada Dinâmica
st.sidebar.markdown("### 🎛️ Agregadores de Notas")
st.sidebar.markdown("<p style='font-size: 0.8rem; color: #718096; margin-top: -10px;'>Selecione quais notas compõem a Média Combinada:</p>", unsafe_allow_html=True)

score_mapping = {
    "Flickmetrix": "Flickmetrix_Score",
    "IMDb (Visualização em 100)": "IMDb_100_Calc",
    "Metacritic": "Metacritic",
    "Rotten Tomatoes Critics": "Critic_Rating_RT",
    "Rotten Tomatoes Audience": "Audience_Rating",
    "Letterboxd": "Letterboxd",
    "Google Score": "Google_Score"
}

selected_aggregators_names = []
for name in score_mapping.keys():
    chk = st.sidebar.checkbox(name, value=True)
    if chk:
        selected_aggregators_names.append(name)

selected_aggregator_cols = [score_mapping[name] for name in selected_aggregators_names]

if not selected_aggregator_cols:
    st.sidebar.warning("Selecione pelo menos um agregador! Usando 'Custom_Score' do dataset como padrão.")
    selected_aggregator_cols = ['Custom_Score']


# --- FILTRAGEM DOS DADOS ---
df_filtered = df_raw.copy()

# Filtrar por ano
df_filtered = df_filtered[(df_filtered['Year'] >= year_range[0]) & (df_filtered['Year'] <= year_range[1])]

# Filtrar por gênero
if selected_genres:
    # Retorna True se pelo menos um dos gêneros selecionados estiver na string Genre
    df_filtered = df_filtered[df_filtered['Genre'].apply(lambda x: any(g in x for g in selected_genres))]

# Filtrar por idioma
if selected_languages:
    df_filtered = df_filtered[df_filtered['Language'].isin(selected_languages)]

# Filtrar por estúdio
if selected_studios:
    df_filtered = df_filtered[df_filtered['Production'].isin(selected_studios)]

# Calcular Nota Combinada Dinâmica
df_filtered['Nota_Combinada'] = df_filtered[selected_aggregator_cols].mean(axis=1).round(2)
df_raw['Nota_Combinada'] = df_raw[selected_aggregator_cols].mean(axis=1).round(2) # Para a pesquisa de filmes individual


# --- CABEÇALHO DO CORPO ---
st.markdown("<h1 class='banner-title'>CineMetrics 🎬</h1>", unsafe_allow_html=True)
st.markdown("<p class='banner-subtitle'>Dashboard interativo de insights do Top 500 Filmes por notas de críticos e audiência</p>", unsafe_allow_html=True)


# --- ABAS PRINCIPAIS ---
tab_overview, tab_ratings, tab_years, tab_genres, tab_awards = st.tabs([
    "🎬 Visão Geral & Busca",
    "🏆 Rankings de Notas",
    "📅 Análise Temporal",
    "🏷️ Análise por Gênero",
    "🥇 Prêmios & Recordes"
])


# ==========================================
# TAB 1: VISÃO GERAL & BUSCA
# ==========================================
with tab_overview:
    # Filtros rápidos no topo da aba
    st.markdown("### 📊 Visão Geral do Dataset Filtrado")
    
    # Métricas KPI principais em colunas
    col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)
    
    with col_kpi1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Filmes no Filtro</div>
            <div class="metric-value">{len(df_filtered)}</div>
            <div class="metric-subtitle">De um total de {len(df_raw)} filmes</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_kpi2:
        avg_score = df_filtered['Nota_Combinada'].mean()
        avg_score_str = f"{avg_score:.2f}/100" if not np.isnan(avg_score) else "N/A"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Média de Nota</div>
            <div class="metric-value">{avg_score_str}</div>
            <div class="metric-subtitle">Média combinada dos agregadores</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_kpi3:
        total_oscars = int(df_filtered['Oscars_Won'].sum())
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Oscars no Filtro</div>
            <div class="metric-value">{total_oscars}</div>
            <div class="metric-subtitle">Total de estatuetas conquistadas</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_kpi4:
        if len(df_filtered) > 0:
            top_movie = df_filtered.sort_values(by='Nota_Combinada', ascending=False).iloc[0]
            top_movie_title = top_movie['Title']
            top_movie_score = f"{top_movie['Nota_Combinada']:.1f}"
        else:
            top_movie_title = "Nenhum"
            top_movie_score = "N/A"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Filme nº 1 Selecionado</div>
            <div class="metric-value" style="font-size: 1.3rem; line-height: 1.2; padding-top: 10px; padding-bottom: 10px;">{top_movie_title}</div>
            <div class="metric-subtitle">Nota Combinada: {top_movie_score}/100</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    
    # Seção de busca individual de filmes
    st.markdown("### 🔍 Detalhes e Comparativo de um Filme Específico")
    
    # Busca com auto-complete
    search_movie_options = sorted(df_raw['Title'].unique().tolist())
    selected_search_title = st.selectbox(
        "Selecione um filme para ver os detalhes completos:",
        options=search_movie_options,
        index=search_movie_options.index("The Godfather") if "The Godfather" in search_movie_options else 0
    )
    
    if selected_search_title:
        movie_details = df_raw[df_raw['Title'] == selected_search_title].iloc[0]
        
        col_det1, col_det2 = st.columns([3, 2])
        
        with col_det1:
            st.markdown(f"<h2 style='color: #FF3366; margin-bottom: 5px;'>{movie_details['Title']} ({int(movie_details['Year'])})</h2>", unsafe_allow_html=True)
            st.markdown(f"**Direção:** {movie_details['Director']}")
            st.markdown(f"**Estúdio/Produtora:** {movie_details['Production']}")
            st.markdown(f"**Elenco:** {movie_details['Cast']}")
            st.markdown(f"**Idioma:** {movie_details['Language']}")
            
            # Badge de streaming
            st.markdown("**Disponível para Streaming em:**")
            streaming_str = movie_details['Streaming_On']
            if streaming_str.strip():
                services = [s.strip() for s in streaming_str.split(',')]
                badges_html = ""
                for s in services:
                    clean_s = s.lower()
                    badge_class = f"badge-{clean_s}" if f"badge-{clean_s}" in [
                        "badge-netflix", "badge-prime", "badge-hbo", "badge-hbm", 
                        "badge-disney", "badge-paramount", "badge-apple", "badge-itunes", 
                        "badge-peacock", "badge-mubi"
                    ] else "badge-generic"
                    badges_html += f"<span class='streaming-badge {badge_class}'>{s}</span> "
                st.markdown(badges_html, unsafe_allow_html=True)
            else:
                st.markdown("<span style='color: #718096; font-style: italic;'>Nenhuma plataforma listada no dataset</span>", unsafe_allow_html=True)
                
            st.markdown("#### 📖 Sinopse")
            st.markdown(f"<p style='color: #E2E8F0; line-height: 1.6;'>{movie_details['Plot']}</p>", unsafe_allow_html=True)
            
            st.markdown("#### 🏆 Conquistas & Prêmios")
            st.markdown(f"🥇 **{movie_details['Awards_Summary']}**")
            if movie_details['Awards']:
                st.markdown(f"<span style='color: #A0AEC0; font-style: italic;'>Registro original: {movie_details['Awards']}</span>", unsafe_allow_html=True)

        with col_det2:
            st.markdown("#### 📊 Distribuição de Notas pelos Agregadores")
            
            # Preparar dados para o gráfico comparativo do filme selecionado
            sources = []
            scores = []
            
            aggregator_names_list = [
                ("Flickmetrix", 'Flickmetrix_Score'),
                ("IMDb", 'IMDb_100_Calc'),
                ("Metacritic", 'Metacritic'),
                ("RT Críticos", 'Critic_Rating_RT'),
                ("RT Audiência", 'Audience_Rating'),
                ("Letterboxd", 'Letterboxd'),
                ("Google Score", 'Google_Score'),
                ("Custom Score (Original)", 'Custom_Score'),
                ("Média Dinâmica Atual", 'Nota_Combinada')
            ]
            
            for display_name, col_name in aggregator_names_list:
                val = movie_details[col_name]
                if pd.notnull(val):
                    sources.append(display_name)
                    scores.append(val)
                    
            fig_compare = px.bar(
                x=scores,
                y=sources,
                orientation='h',
                color=scores,
                color_continuous_scale=[[0, '#FF66B2'], [0.5, '#FF3366'], [1, '#9933FF']],
                range_x=[0, 100],
                labels={'x': 'Nota (0 - 100)', 'y': 'Agregador'}
            )
            fig_compare.update_traces(
                texttemplate='%{x:.1f}', 
                textposition='inside',
                marker_line_color='rgba(0,0,0,0)',
                marker_line_width=0
            )
            fig_compare.update_layout(coloraxis_showscale=False, height=350)
            st.plotly_chart(apply_plotly_theme(fig_compare), use_container_width=True)


# ==========================================
# TAB 2: RANKINGS & SCORES
# ==========================================
with tab_ratings:
    st.markdown("### 🏆 Rankings de Filmes com base na Nota Combinada")
    
    if len(df_filtered) == 0:
        st.warning("Nenhum filme corresponde aos filtros atuais. Ajuste os filtros na barra lateral.")
    else:
        col_rank1, col_rank2 = st.columns([3, 2])
        
        with col_rank1:
            top_n = st.slider("Mostrar quantos filmes no gráfico?", min_value=5, max_value=50, value=15)
            
            # Ordenar por nota combinada
            df_top_n = df_filtered.sort_values(by='Nota_Combinada', ascending=False).head(top_n)
            
            fig_rank = px.bar(
                df_top_n,
                x='Nota_Combinada',
                y='Title',
                orientation='h',
                color='Nota_Combinada',
                color_continuous_scale='Magma',
                labels={'Nota_Combinada': 'Nota Combinada', 'Title': 'Filme'},
                title=f"Top {top_n} Filmes pela Nota Combinada Atual"
            )
            fig_rank.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
            st.plotly_chart(apply_plotly_theme(fig_rank), use_container_width=True)
            
        with col_rank2:
            st.markdown("#### 💡 Popularidade vs. Avaliação")
            st.markdown("<p style='font-size: 0.85rem; color: #A0AEC0;'>Como se relacionam o volume de votos no IMDb e a nota combinada? Filmes com alto número de votos tendem a ser melhores avaliados, ou há joias ocultas de nicho?</p>", unsafe_allow_html=True)
            
            # Scatter plot popularidade vs nota
            fig_scatter_pop = px.scatter(
                df_filtered,
                x='Nota_Combinada',
                y='IMDb_Votes',
                color='Nota_Combinada',
                size='IMDb_Votes',
                hover_name='Title',
                hover_data=['Year', 'Director'],
                color_continuous_scale='Magma',
                labels={'Nota_Combinada': 'Nota Combinada', 'IMDb_Votes': 'Votos no IMDb'},
                title="Votos no IMDb vs. Nota Combinada"
            )
            fig_scatter_pop.update_layout(coloraxis_showscale=False)
            st.plotly_chart(apply_plotly_theme(fig_scatter_pop), use_container_width=True)

        st.markdown("---")
        
        # Tabela completa interativa dos filmes filtrados e ordenados
        st.markdown("### 📋 Tabela Geral Completa")
        
        cols_to_show = [
            'Rank', 'Title', 'Year', 'Genre', 'Director', 
            'Nota_Combinada', 'IMDb_10', 'Metacritic', 
            'Critic_Rating_RT', 'Audience_Rating', 'Letterboxd', 'Oscars_Won', 'Total_Wins'
        ]
        
        df_table = df_filtered[cols_to_show].sort_values(by='Nota_Combinada', ascending=False)
        df_table.columns = [
            'Rank Original', 'Título', 'Ano', 'Gênero(s)', 'Diretor', 
            'Nota Combinada', 'IMDb (10)', 'Metacritic', 
            'RT Críticos', 'RT Audiência', 'Letterboxd', 'Oscars Ganhos', 'Total Vitórias'
        ]
        
        st.dataframe(
            df_table,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Nota Combinada": st.column_config.NumberColumn(format="%.2f"),
                "IMDb (10)": st.column_config.NumberColumn(format="%.1f"),
                "RT Críticos": st.column_config.NumberColumn(format="%.0f"),
                "RT Audiência": st.column_config.NumberColumn(format="%.0f"),
                "Letterboxd": st.column_config.NumberColumn(format="%.0f")
            }
        )


# ==========================================
# TAB 3: ANÁLISE TEMPORAL
# ==========================================
with tab_years:
    st.markdown("### 📅 Análise de Filmes ao Longo dos Anos e Décadas")
    
    if len(df_filtered) == 0:
        st.warning("Nenhum filme corresponde aos filtros atuais.")
    else:
        # Calcular agregação por ano
        df_year_agg = df_filtered.groupby('Year').agg(
            Media_Nota=('Nota_Combinada', 'mean'),
            Qtd_Filmes=('Title', 'count')
        ).reset_index()
        
        col_year1, col_year2 = st.columns(2)
        
        with col_year1:
            # Gráfico de evolução da nota média
            fig_year_score = px.line(
                df_year_agg,
                x='Year',
                y='Media_Nota',
                markers=True,
                color_discrete_sequence=['#FF3366'],
                labels={'Year': 'Ano de Lançamento', 'Media_Nota': 'Nota Média Combinada'},
                title="Evolução da Nota Média Combinada dos Filmes por Ano"
            )
            # Adicionar tendência
            st.plotly_chart(apply_plotly_theme(fig_year_score), use_container_width=True)
            
        with col_year2:
            # Gráfico de quantidade de filmes do top 500 por ano
            fig_year_count = px.bar(
                df_year_agg,
                x='Year',
                y='Qtd_Filmes',
                color='Qtd_Filmes',
                color_continuous_scale='Viridis',
                labels={'Year': 'Ano de Lançamento', 'Qtd_Filmes': 'Quantidade de Filmes'},
                title="Quantidade de Filmes Presentes no Top 500 por Ano"
            )
            fig_year_count.update_layout(coloraxis_showscale=False)
            st.plotly_chart(apply_plotly_theme(fig_year_count), use_container_width=True)
            
        st.markdown("---")
        
        # Análise por Década
        st.markdown("#### ⏳ Agregação por Década")
        
        df_decade = df_filtered.copy()
        df_decade['Decade'] = (df_decade['Year'] // 10) * 10
        df_decade['Decade'] = df_decade['Decade'].astype(str) + "s"
        
        df_dec_agg = df_decade.groupby('Decade').agg(
            Media_Nota=('Nota_Combinada', 'mean'),
            Qtd_Filmes=('Title', 'count')
        ).reset_index().sort_values(by='Decade')
        
        col_dec1, col_dec2 = st.columns(2)
        
        with col_dec1:
            fig_dec_score = px.bar(
                df_dec_agg,
                x='Decade',
                y='Media_Nota',
                color='Media_Nota',
                color_continuous_scale='Plasma',
                labels={'Decade': 'Década', 'Media_Nota': 'Nota Média Combinada'},
                title="Nota Média Combinada por Década de Lançamento"
            )
            fig_dec_score.update_layout(coloraxis_showscale=False, yaxis_range=[75, 95])
            st.plotly_chart(apply_plotly_theme(fig_dec_score), use_container_width=True)
            
        with col_dec2:
            fig_dec_count = px.bar(
                df_dec_agg,
                x='Decade',
                y='Qtd_Filmes',
                color='Qtd_Filmes',
                color_continuous_scale='Cividis',
                labels={'Decade': 'Década', 'Qtd_Filmes': 'Quantidade de Filmes'},
                title="Distribuição de Filmes do Top 500 por Década"
            )
            fig_dec_count.update_layout(coloraxis_showscale=False)
            st.plotly_chart(apply_plotly_theme(fig_dec_count), use_container_width=True)


# ==========================================
# TAB 4: ANÁLISE POR GÊNERO
# ==========================================
with tab_genres:
    st.markdown("### 🏷️ Gêneros com Melhores Notas e Distribuição")
    
    if len(df_filtered) == 0:
        st.warning("Nenhum filme corresponde aos filtros atuais.")
    else:
        # Explodir gêneros para analisar individualmente
        df_gen_explode = df_filtered.copy()
        df_gen_explode['Genre'] = df_gen_explode['Genre'].str.split(', ')
        df_gen_explode = df_gen_explode.explode('Genre')
        
        # Agregações por gênero
        df_gen_agg = df_gen_explode.groupby('Genre').agg(
            Media_Nota=('Nota_Combinada', 'mean'),
            Qtd_Filmes=('Title', 'count')
        ).reset_index()
        
        # Filtro de quantidade mínima de filmes por gênero para evitar distorções estatísticas (gêneros com apenas 1 filme)
        min_movies_gen = st.number_input("Mínimo de filmes por gênero para o ranking:", min_value=1, max_value=20, value=2)
        df_gen_filtered_agg = df_gen_agg[df_gen_agg['Qtd_Filmes'] >= min_movies_gen]
        
        col_gen1, col_gen2 = st.columns(2)
        
        with col_gen1:
            # Gráfico dos gêneros com melhores notas
            df_gen_top_score = df_gen_filtered_agg.sort_values(by='Media_Nota', ascending=False)
            fig_gen_score = px.bar(
                df_gen_top_score,
                x='Media_Nota',
                y='Genre',
                orientation='h',
                color='Media_Nota',
                color_continuous_scale='Sunsetdark',
                labels={'Media_Nota': 'Nota Média', 'Genre': 'Gênero'},
                title=f"Gêneros com Melhores Notas Médias (Min. {min_movies_gen} filmes)"
            )
            fig_gen_score.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
            st.plotly_chart(apply_plotly_theme(fig_gen_score), use_container_width=True)
            
        with col_gen2:
            # Gráfico de quantidade de filmes por gênero
            df_gen_top_count = df_gen_agg.sort_values(by='Qtd_Filmes', ascending=False)
            fig_gen_count = px.bar(
                df_gen_top_count,
                x='Qtd_Filmes',
                y='Genre',
                orientation='h',
                color='Qtd_Filmes',
                color_continuous_scale='Tealgrn',
                labels={'Qtd_Filmes': 'Quantidade de Filmes', 'Genre': 'Gênero'},
                title="Quantidade de Filmes por Gênero no Filtro Atual"
            )
            fig_gen_count.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
            st.plotly_chart(apply_plotly_theme(fig_gen_count), use_container_width=True)
            
        st.markdown("---")
        
        # Escolher um gênero para detalhar
        st.markdown("#### 🎬 Detalhar Gênero Específico")
        all_unique_genres_in_filter = sorted(df_gen_explode['Genre'].unique().tolist())
        selected_genre_detail = st.selectbox(
            "Selecione um gênero para listar seus principais filmes:",
            options=all_unique_genres_in_filter
        )
        
        if selected_genre_detail:
            df_genre_movies = df_filtered[df_filtered['Genre'].apply(lambda x: selected_genre_detail in x)]
            df_genre_top10 = df_genre_movies.sort_values(by='Nota_Combinada', ascending=False).head(10)
            
            st.markdown(f"**Top 10 Filmes no gênero '{selected_genre_detail}':**")
            
            # Exibir grid de cards simples para os filmes do gênero
            for i, row in df_genre_top10.reset_index().iterrows():
                col_c1, col_c2 = st.columns([1, 6])
                with col_c1:
                    st.markdown(f"<div style='background: #FF3366; text-align: center; border-radius: 8px; padding: 10px; font-weight: 800; font-size: 1.2rem; color: white;'>#{i+1}</div>", unsafe_allow_html=True)
                with col_c2:
                    st.markdown(f"**{row['Title']} ({int(row['Year'])})** - Nota Combinada: `{row['Nota_Combinada']:.2f}` | Diretor: `{row['Director']}`")
                    st.markdown(f"<span style='color: #A0AEC0; font-size: 0.85rem;'>{row['Plot']}</span>", unsafe_allow_html=True)
                    st.markdown("<div style='margin-bottom:15px;'></div>", unsafe_allow_html=True)


# ==========================================
# TAB 5: PRÊMIOS & RECORDES
# ==========================================
with tab_awards:
    st.markdown("### 🥇 Filmes Mais Premiados e Reconhecimento")
    
    if len(df_filtered) == 0:
        st.warning("Nenhum filme corresponde aos filtros atuais.")
    else:
        # Métricas de Recordistas em Colunas
        col_aw1, col_aw2, col_aw3 = st.columns(3)
        
        # 1. Mais Oscars
        df_oscars_sorted = df_filtered.sort_values(by='Oscars_Won', ascending=False)
        if len(df_oscars_sorted) > 0 and df_oscars_sorted.iloc[0]['Oscars_Won'] > 0:
            top_oscar_movie = df_oscars_sorted.iloc[0]
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Recordista de Oscars</div>
                <div class="metric-value">{int(top_oscar_movie['Oscars_Won'])} Oscars</div>
                <div class="metric-subtitle">{top_oscar_movie['Title']} ({int(top_oscar_movie['Year'])})</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="metric-card">
                <div class="metric-title">Recordista de Oscars</div>
                <div class="metric-value">0 Oscars</div>
                <div class="metric-subtitle">Nenhum ganhador no filtro atual</div>
            </div>
            """, unsafe_allow_html=True)
            
        # 2. Mais Vitórias no Total
        df_wins_sorted = df_filtered.sort_values(by='Total_Wins', ascending=False)
        if len(df_wins_sorted) > 0 and df_wins_sorted.iloc[0]['Total_Wins'] > 0:
            top_wins_movie = df_wins_sorted.iloc[0]
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Recordista de Vitórias Gerais</div>
                <div class="metric-value">{int(top_wins_movie['Total_Wins'])} Prêmios</div>
                <div class="metric-subtitle">{top_wins_movie['Title']} ({int(top_wins_movie['Year'])})</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="metric-card">
                <div class="metric-title">Recordista de Vitórias</div>
                <div class="metric-value">0 Prêmios</div>
                <div class="metric-subtitle">Nenhum prêmio registrado no filtro</div>
            </div>
            """, unsafe_allow_html=True)
            
        # 3. Mais Indicações no Total
        df_noms_sorted = df_filtered.sort_values(by='Total_Nominations', ascending=False)
        if len(df_noms_sorted) > 0 and df_noms_sorted.iloc[0]['Total_Nominations'] > 0:
            top_noms_movie = df_noms_sorted.iloc[0]
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Recordista de Indicações</div>
                <div class="metric-value">{int(top_noms_movie['Total_Nominations'])} Ind.</div>
                <div class="metric-subtitle">{top_noms_movie['Title']} ({int(top_noms_movie['Year'])})</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="metric-card">
                <div class="metric-title">Recordista de Indicações</div>
                <div class="metric-value">0 Indicações</div>
                <div class="metric-subtitle">Nenhuma indicação registrada no filtro</div>
            </div>
            """, unsafe_allow_html=True)
            
        st.markdown("---")
        
        # Gráfico Scatter de Prêmios: Vitórias Totais vs Indicações Totais
        st.markdown("#### 📊 Relação entre Vitórias Totais, Indicações Totais e Oscars")
        st.markdown("<p style='font-size: 0.85rem; color: #A0AEC0;'>O tamanho de cada bolha representa a quantidade de Oscars ganhos. A cor representa a Nota Combinada. Quanto mais à direita e acima, mais laureado é o filme na indústria cinematográfica geral.</p>", unsafe_allow_html=True)
        
        # Filtro para excluir filmes sem prêmios no scatter para ficar mais limpo
        df_awards_scatter = df_filtered[(df_filtered['Total_Wins'] > 0) | (df_filtered['Total_Nominations'] > 0)]
        
        if len(df_awards_scatter) > 0:
            # Para evitar bolhas tamanho zero para quem tem 0 oscars mas muitos prêmios
            scatter_sizes = df_awards_scatter['Oscars_Won'].fillna(0) * 10 + 5
            
            fig_scatter_awards = px.scatter(
                df_awards_scatter,
                x='Total_Wins',
                y='Total_Nominations',
                color='Nota_Combinada',
                size=scatter_sizes,
                hover_name='Title',
                hover_data=['Year', 'Oscars_Won', 'Awards_Summary'],
                color_continuous_scale='Viridis',
                labels={
                    'Total_Wins': 'Vitórias Totais nos Festivais', 
                    'Total_Nominations': 'Indicações Totais nos Festivais',
                    'Nota_Combinada': 'Nota Combinada'
                },
                title="Vitórias Totais vs. Indicações Totais (Tamanho = Oscars Ganhos)"
            )
            st.plotly_chart(apply_plotly_theme(fig_scatter_awards), use_container_width=True)
        else:
            st.info("Nenhum filme com prêmios registrados no filtro atual.")
            
        st.markdown("---")
        
        # Listas dos Top Premiados
        col_list1, col_list2 = st.columns(2)
        
        with col_list1:
            st.markdown("🏆 **Top Ganhadores do Oscar:**")
            df_top_oscars = df_filtered[df_filtered['Oscars_Won'] > 0].sort_values(by='Oscars_Won', ascending=False).head(10)
            if len(df_top_oscars) > 0:
                st.dataframe(
                    df_top_oscars[['Title', 'Year', 'Oscars_Won', 'Awards_Summary']],
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Title": "Filme",
                        "Year": st.column_config.NumberColumn("Ano", format="%d"),
                        "Oscars_Won": "Oscars Ganhos",
                        "Awards_Summary": "Resumo dos Prêmios"
                    }
                )
            else:
                st.info("Nenhum ganhador do Oscar no filtro atual.")
                
        with col_list2:
            st.markdown("🎖️ **Mais Premiados no Geral (Todas as premiações):**")
            df_top_wins = df_filtered[df_filtered['Total_Wins'] > 0].sort_values(by='Total_Wins', ascending=False).head(10)
            if len(df_top_wins) > 0:
                st.dataframe(
                    df_top_wins[['Title', 'Year', 'Total_Wins', 'Total_Nominations', 'Awards_Summary']],
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Title": "Filme",
                        "Year": st.column_config.NumberColumn("Ano", format="%d"),
                        "Total_Wins": "Vitórias Totais",
                        "Total_Nominations": "Indicações Totais",
                        "Awards_Summary": "Resumo"
                    }
                )
            else:
                st.info("Nenhum filme com prêmios no filtro atual.")
