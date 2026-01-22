import streamlit as st
import psycopg2
import pandas as pd
from scrap_jobs import scrape_jobs


# ============================================================
# CONFIG PAGE
# ============================================================
st.set_page_config(
    page_title="Analyse du marché Data",
    layout="wide"
)

st.title("📊 Analyse du marché de l’emploi")
st.markdown(
    """
    Interface de visualisation et d’analyse du marché de l’emploi  
    basée sur des offres collectées automatiquement depuis  
    **Welcome to the Jungle**.
    """
)

# ============================================================
# CONNEXION POSTGRESQL
# ============================================================
@st.cache_resource
def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="production",
        user="postgres",
        password="CHANGE_ME"
    )

conn = get_connection()


st.sidebar.divider()
st.sidebar.subheader("🔎 Collecte de nouvelles offres")

keyword = st.sidebar.text_input("Mot-clé à analyser", value="data")

if st.sidebar.button("Lancer le scraping"):
    with st.spinner("Collecte en cours..."):
        scrape_jobs(keyword)

    # 🔥 vider le cache pour recharger les données SQL
    st.cache_data.clear()

    st.success("Scraping terminé – données mises à jour")

    # 🔁 relancer l'app Streamlit
    st.rerun()



# ============================================================
# CHARGEMENT DES DONNÉES (VUES SQL)
# ============================================================
@st.cache_data
def load_main_jobs():
    query = """
        SELECT
            title,
            company,
            score_metier,
            type_offre,
            link
        FROM v_job_business_score
        ORDER BY score_metier DESC
    """
    return pd.read_sql(query, conn)


@st.cache_data
def load_top_skills():
    query = """
        SELECT skill, occurrences
        FROM v_top_skills
        ORDER BY occurrences DESC
        LIMIT 15
    """
    return pd.read_sql(query, conn)


@st.cache_data
def load_rare_skills():
    query = """
        SELECT name AS skill, occurrences
        FROM v_rare_skills
        ORDER BY occurrences
    """
    return pd.read_sql(query, conn)


@st.cache_data
def load_jobs_per_company():
    query = """
        SELECT company, job_count
        FROM v_jobs_per_company
        ORDER BY job_count DESC
        LIMIT 10
    """
    return pd.read_sql(query, conn)


@st.cache_data
def load_ai_jobs():
    query = """
        SELECT title, company
        FROM v_ai_jobs
    """
    return pd.read_sql(query, conn)


# ============================================================
# DATA
# ============================================================
df_jobs = load_main_jobs()
top_skills = load_top_skills()
rare_skills = load_rare_skills()
jobs_per_company = load_jobs_per_company()
ai_jobs = load_ai_jobs()

# ============================================================
# SIDEBAR — FILTRES
# ============================================================
st.sidebar.header("🎯 Filtres")

min_score = st.sidebar.slider(
    "Score métier minimum",
    min_value=0,
    max_value=100,
    value=60
)

types_selected = st.sidebar.multiselect(
    "Type d’offre",
    options=df_jobs["type_offre"].unique(),
    default=df_jobs["type_offre"].unique()
)

df_filtered = df_jobs[
    (df_jobs["score_metier"] >= min_score) &
    (df_jobs["type_offre"].isin(types_selected))
]

# ============================================================
# filtre avancé
# ============================================================

st.sidebar.divider()
st.sidebar.subheader("🔍 Filtres avancés")

companies = sorted(df_jobs["company"].unique())
selected_companies = st.sidebar.multiselect(
    "Entreprise",
    options=companies,
    default=companies
)

search_title = st.sidebar.text_input(
    "Recherche dans le titre",
    value=""
)

min_skill_level = st.sidebar.selectbox(
    "Niveau du poste",
    options=[
        "Tous",
        "Junior (≤ 40)",
        "Confirmé (40–70)",
        "Senior (≥ 70)"
    ]
)

# ============================================================
# APPLICATION DES FILTRES AVANCÉS
# ============================================================

# Filtre entreprise
df_filtered = df_filtered[
    df_filtered["company"].isin(selected_companies)
]

# Recherche texte dans le titre
if search_title:
    df_filtered = df_filtered[
        df_filtered["title"].str.contains(search_title, case=False, na=False)
    ]

# Niveau du poste (basé sur score métier)
if min_skill_level == "Junior (≤ 40)":
    df_filtered = df_filtered[df_filtered["score_metier"] <= 40]

elif min_skill_level == "Confirmé (40–70)":
    df_filtered = df_filtered[
        (df_filtered["score_metier"] > 40) &
        (df_filtered["score_metier"] < 70)
    ]

elif min_skill_level == "Senior (≥ 70)":
    df_filtered = df_filtered[df_filtered["score_metier"] >= 70]

# ============================================================
# KPI
# ============================================================
st.subheader("📌 Indicateurs clés")

col1, col2, col3 = st.columns(3)

col1.metric("Nombre d’offres", len(df_filtered))
col2.metric(
    "Score moyen",
    round(df_filtered["score_metier"].mean(), 1)
)
col3.metric(
    "Offres stratégiques",
    len(df_filtered[df_filtered["type_offre"] == "Stratégique"])
)

# ============================================================
# TABLE PRINCIPALE
# ============================================================
st.subheader("🗂️ Offres analysées")

st.dataframe(
    df_filtered,
    use_container_width=True
)

# ============================================================
# LIENS
# ============================================================
st.subheader("🔗 Accès direct aux offres")

for _, row in df_filtered.head(10).iterrows():
    st.markdown(
        f"- **{row['title']}** ({row['company']}) — "
        f"[Voir l’offre]({row['link']})"
    )

# ============================================================
# ANALYSES DU MARCHÉ
# ============================================================
st.divider()

st.subheader("📊 Analyse du marché Data")

col_left, col_right = st.columns(2)

with col_left:
    st.markdown("### 🔥 Compétences les plus demandées")
    st.bar_chart(
        top_skills.set_index("skill")
    )

with col_right:
    st.markdown("### 🏢 Entreprises les plus actives")
    st.bar_chart(
        jobs_per_company.set_index("company")
    )

# ============================================================
# COMPÉTENCES RARES
# ============================================================
st.subheader("💎 Compétences rares du marché")

st.dataframe(
    rare_skills,
    use_container_width=True
)

# ============================================================
# OFFRES IA
# ============================================================
st.subheader("🤖 Offres orientées IA")

st.dataframe(
    ai_jobs,
    use_container_width=True
)

# ============================================================
# FOOTER
# ============================================================
st.divider()
st.caption(
    "Projet Data Analytics — Scraping, analyse SQL et scoring métier"
)
