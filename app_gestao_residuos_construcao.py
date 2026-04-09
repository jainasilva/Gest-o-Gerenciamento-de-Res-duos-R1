import sqlite3
from contextlib import closing
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import streamlit as st

DB_PATH = Path("gestao_residuos.db")
OBRA_PADRAO = "Edifício Comercial Alpha"
TIPOS_RESIDUO = [
    "Concreto",
    "Argamassa",
    "Tijolo",
    "Madeira",
    "Plástico",
    "Papel",
    "Metal",
    "Vidro",
    "Gesso",
    "Solo",
    "Outro",
]
CLASSES_RESIDUO = ["Classe A", "Classe B", "Classe C", "Classe D"]
UNIDADES = ["kg", "t", "m³", "un"]
TIPOS_DESTINACAO = [
    "Reaproveitamento",
    "Reciclagem",
    "Aterro licenciado",
    "Armazenamento temporário",
    "Outro",
]
STATUS_PROCESSO = ["Planejado", "Em andamento", "Concluído", "Pendente"]
STATUS_MELHORIA = ["Planejado", "Em andamento", "Concluído"]
ALLOWED_TABLES = {"residuos", "melhorias_continuas", "equipe"}


# =========================
# Configuração da página
# =========================
st.set_page_config(
    page_title="Gestão de Resíduos da Construção Civil",
    page_icon="🏗️",
    layout="wide",
)


# =========================
# Banco de dados
# =========================
def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


CONN = get_connection()


def init_db():
    with closing(CONN.cursor()) as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS residuos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data_registro TEXT NOT NULL,
                obra TEXT NOT NULL,
                tipo_residuo TEXT NOT NULL,
                classe_residuo TEXT NOT NULL,
                quantidade REAL NOT NULL,
                unidade TEXT NOT NULL,
                tecnica_utilizada TEXT NOT NULL,
                mao_obra_necessaria TEXT NOT NULL,
                local_destinacao TEXT NOT NULL,
                tipo_destinacao TEXT NOT NULL,
                como_deve_ser_feito TEXT NOT NULL,
                status_processo TEXT NOT NULL,
                custo_estimado REAL DEFAULT 0,
                observacoes TEXT,
                criado_em TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS melhorias_continuas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data_registro TEXT NOT NULL,
                obra TEXT NOT NULL,
                problema_identificado TEXT NOT NULL,
                acao_melhoria TEXT NOT NULL,
                responsavel TEXT NOT NULL,
                prazo TEXT NOT NULL,
                status TEXT NOT NULL,
                resultado_esperado TEXT NOT NULL,
                criado_em TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS equipe (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                funcao TEXT NOT NULL,
                quantidade INTEGER NOT NULL,
                obra TEXT NOT NULL,
                observacoes TEXT
            )
            """
        )
        CONN.commit()


def seed_data():
    with closing(CONN.cursor()) as cur:
        cur.execute("SELECT COUNT(*) FROM residuos")
        total = cur.fetchone()[0]
        if total == 0:
            residuos_demo = [
                (
                    "2026-04-01",
                    "Edifício Comercial Alpha",
                    "Concreto",
                    "Classe A",
                    18.5,
                    "m³",
                    "Segregação em caçamba e britagem",
                    "1 encarregado, 2 serventes, 1 operador",
                    "Usina de reciclagem parceira",
                    "Reciclagem",
                    "Separar o resíduo na origem, armazenar em caçamba identificada e encaminhar para britagem controlada.",
                    "Concluído",
                    3200.00,
                    "Material enviado para reaproveitamento como agregado reciclado.",
                    datetime.now().isoformat(),
                ),
                (
                    "2026-04-03",
                    "Edifício Comercial Alpha",
                    "Madeira",
                    "Classe B",
                    7.0,
                    "m³",
                    "Triagem manual e reaproveitamento interno",
                    "1 mestre de obras, 2 carpinteiros",
                    "Canteiro - estoque temporário",
                    "Reaproveitamento",
                    "Selecionar peças em bom estado, remover partes danificadas e reutilizar em escoramento e proteção.",
                    "Em andamento",
                    1200.00,
                    "Parte da madeira será reutilizada no próprio canteiro.",
                    datetime.now().isoformat(),
                ),
                (
                    "2026-04-04",
                    "Edifício Comercial Alpha",
                    "Plástico",
                    "Classe B",
                    320.0,
                    "kg",
                    "Coleta seletiva e prensagem",
                    "1 ajudante geral",
                    "Cooperativa de reciclagem",
                    "Reciclagem",
                    "Acondicionar em bags identificados, manter limpo e seco até a retirada pela cooperativa.",
                    "Concluído",
                    450.00,
                    "Resíduo separado por tipo para facilitar a reciclagem.",
                    datetime.now().isoformat(),
                ),
                (
                    "2026-04-05",
                    "Edifício Comercial Alpha",
                    "Gesso",
                    "Classe B",
                    2.8,
                    "t",
                    "Armazenamento segregado e envio a reciclador licenciado",
                    "1 encarregado, 1 servente",
                    "Empresa licenciada",
                    "Reciclagem",
                    "Armazenar coberto, separado de outros materiais, evitando contaminação por umidade.",
                    "Planejado",
                    900.00,
                    "Acompanhar MTR e comprovante de destinação.",
                    datetime.now().isoformat(),
                ),
            ]

            cur.executemany(
                """
                INSERT INTO residuos (
                    data_registro, obra, tipo_residuo, classe_residuo, quantidade, unidade,
                    tecnica_utilizada, mao_obra_necessaria, local_destinacao, tipo_destinacao,
                    como_deve_ser_feito, status_processo, custo_estimado, observacoes, criado_em
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                residuos_demo,
            )

        cur.execute("SELECT COUNT(*) FROM melhorias_continuas")
        total_melhoria = cur.fetchone()[0]
        if total_melhoria == 0:
            melhorias_demo = [
                (
                    "2026-04-02",
                    "Edifício Comercial Alpha",
                    "Mistura de resíduos classe A e B nas frentes de serviço.",
                    "Implantar pontos de coleta identificados por cor e realizar DDS semanal.",
                    "Supervisor de Produção",
                    "2026-04-15",
                    "Em andamento",
                    "Reduzir contaminação dos resíduos e elevar o índice de reciclagem.",
                    datetime.now().isoformat(),
                ),
                (
                    "2026-04-06",
                    "Edifício Comercial Alpha",
                    "Baixo reaproveitamento de madeira de escoramento.",
                    "Padronizar desmontagem e inspeção antes do descarte.",
                    "Mestre de Obras",
                    "2026-04-20",
                    "Planejado",
                    "Aumentar o reaproveitamento interno de madeira em pelo menos 20%.",
                    datetime.now().isoformat(),
                ),
            ]
            cur.executemany(
                """
                INSERT INTO melhorias_continuas (
                    data_registro, obra, problema_identificado, acao_melhoria, responsavel,
                    prazo, status, resultado_esperado, criado_em
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                melhorias_demo,
            )

        cur.execute("SELECT COUNT(*) FROM equipe")
        total_equipe = cur.fetchone()[0]
        if total_equipe == 0:
            equipe_demo = [
                (
                    "Carlos Mendes",
                    "Engenheiro da Obra",
                    1,
                    "Edifício Comercial Alpha",
                    "Responsável pela gestão geral.",
                ),
                (
                    "Ana Souza",
                    "Técnica de Segurança",
                    1,
                    "Edifício Comercial Alpha",
                    "Apoio à segregação e conformidade.",
                ),
                (
                    "Equipe Operacional",
                    "Serventes",
                    4,
                    "Edifício Comercial Alpha",
                    "Movimentação e triagem de resíduos.",
                ),
                (
                    "Paulo Lima",
                    "Mestre de Obras",
                    1,
                    "Edifício Comercial Alpha",
                    "Coordenação das frentes de serviço.",
                ),
            ]
            cur.executemany(
                "INSERT INTO equipe (nome, funcao, quantidade, obra, observacoes) VALUES (?, ?, ?, ?, ?)",
                equipe_demo,
            )

        CONN.commit()


init_db()
seed_data()


# =========================
# Funções auxiliares
# =========================
def query_df(sql: str, params: tuple = ()) -> pd.DataFrame:
    return pd.read_sql_query(sql, CONN, params=params)


def execute_sql(sql: str, params: tuple = ()):
    with closing(CONN.cursor()) as cur:
        cur.execute(sql, params)
        CONN.commit()


def format_brl(value: float) -> str:
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def format_number(value: float) -> str:
    return f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def parse_date(value) -> date:
    if not value:
        return date.today()
    return datetime.fromisoformat(str(value)).date()


def text_or_empty(value) -> str:
    if pd.isna(value):
        return ""
    return str(value)


def option_index(options: list, value: str) -> int:
    return options.index(value) if value in options else 0


def load_residuos() -> pd.DataFrame:
    return query_df("SELECT * FROM residuos ORDER BY data_registro DESC, id DESC")


def load_melhorias() -> pd.DataFrame:
    return query_df(
        "SELECT * FROM melhorias_continuas ORDER BY data_registro DESC, id DESC"
    )


def load_equipe() -> pd.DataFrame:
    return query_df("SELECT * FROM equipe ORDER BY obra, funcao")


def get_row_by_id(table: str, row_id: int):
    if table not in ALLOWED_TABLES:
        raise ValueError("Tabela inválida.")
    row_df = query_df(f"SELECT * FROM {table} WHERE id = ?", (row_id,))
    if row_df.empty:
        return None
    return row_df.iloc[0]


def update_residuo(
    row_id: int,
    data_registro: str,
    obra: str,
    tipo_residuo: str,
    classe_residuo: str,
    quantidade: float,
    unidade: str,
    tecnica_utilizada: str,
    mao_obra_necessaria: str,
    local_destinacao: str,
    tipo_destinacao: str,
    como_deve_ser_feito: str,
    status_processo: str,
    custo_estimado: float,
    observacoes: str,
):
    execute_sql(
        """
        UPDATE residuos
        SET data_registro = ?, obra = ?, tipo_residuo = ?, classe_residuo = ?, quantidade = ?,
            unidade = ?, tecnica_utilizada = ?, mao_obra_necessaria = ?, local_destinacao = ?,
            tipo_destinacao = ?, como_deve_ser_feito = ?, status_processo = ?, custo_estimado = ?,
            observacoes = ?
        WHERE id = ?
        """,
        (
            data_registro,
            obra,
            tipo_residuo,
            classe_residuo,
            quantidade,
            unidade,
            tecnica_utilizada,
            mao_obra_necessaria,
            local_destinacao,
            tipo_destinacao,
            como_deve_ser_feito,
            status_processo,
            custo_estimado,
            observacoes,
            row_id,
        ),
    )


def update_melhoria(
    row_id: int,
    data_registro: str,
    obra: str,
    problema_identificado: str,
    acao_melhoria: str,
    responsavel: str,
    prazo: str,
    status: str,
    resultado_esperado: str,
):
    execute_sql(
        """
        UPDATE melhorias_continuas
        SET data_registro = ?, obra = ?, problema_identificado = ?, acao_melhoria = ?,
            responsavel = ?, prazo = ?, status = ?, resultado_esperado = ?
        WHERE id = ?
        """,
        (
            data_registro,
            obra,
            problema_identificado,
            acao_melhoria,
            responsavel,
            prazo,
            status,
            resultado_esperado,
            row_id,
        ),
    )


def update_equipe(
    row_id: int,
    nome: str,
    funcao: str,
    quantidade: int,
    obra: str,
    observacoes: str,
):
    execute_sql(
        """
        UPDATE equipe
        SET nome = ?, funcao = ?, quantidade = ?, obra = ?, observacoes = ?
        WHERE id = ?
        """,
        (nome, funcao, quantidade, obra, observacoes, row_id),
    )


def delete_by_id(table: str, row_id: int):
    if table not in ALLOWED_TABLES:
        raise ValueError("Tabela inválida para exclusão.")
    execute_sql(f"DELETE FROM {table} WHERE id = ?", (row_id,))


def apply_theme():
    st.markdown(
        """
        <style>
            .stApp {
                background:
                    radial-gradient(circle at top right, rgba(216, 140, 50, 0.14), transparent 24%),
                    linear-gradient(180deg, #eef4f0 0%, #f8fbf7 42%, #edf4ef 100%);
            }

            [data-testid="stAppViewContainer"] > .main {
                background: transparent;
            }

            [data-testid="stAppViewContainer"] .main,
            [data-testid="stAppViewContainer"] .main p,
            [data-testid="stAppViewContainer"] .main label,
            [data-testid="stAppViewContainer"] .main span,
            [data-testid="stAppViewContainer"] .main div,
            [data-testid="stAppViewContainer"] .main li {
                color: #111827;
            }

            [data-testid="stSidebar"] {
                background: linear-gradient(180deg, rgba(18, 71, 58, 0.98) 0%, rgba(21, 94, 74, 0.95) 100%);
                border-right: 1px solid rgba(255, 255, 255, 0.08);
            }

            [data-testid="stSidebar"] * {
                color: #f5fbf8;
            }

            .block-container {
                padding-top: 1.4rem;
                padding-bottom: 2.2rem;
            }

            .hero-card {
                background:
                    linear-gradient(135deg, rgba(18, 71, 58, 0.96) 0%, rgba(30, 111, 92, 0.88) 58%, rgba(216, 140, 50, 0.88) 100%);
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 26px;
                color: #f7fbf8;
                padding: 1.6rem 1.8rem;
                margin-bottom: 1.2rem;
                box-shadow: 0 20px 45px rgba(20, 47, 41, 0.16);
            }

            .hero-card,
            .hero-card div,
            .hero-card span,
            .hero-card strong {
                color: #f7fbf8 !important;
            }

            .hero-eyebrow {
                font-size: 0.78rem;
                letter-spacing: 0.12em;
                opacity: 0.78;
                text-transform: uppercase;
                margin-bottom: 0.4rem;
            }

            .hero-title {
                font-size: 2.05rem;
                line-height: 1.1;
                font-weight: 700;
                margin-bottom: 0.5rem;
            }

            .hero-text {
                font-size: 1rem;
                max-width: 58rem;
                opacity: 0.94;
                margin-bottom: 1.1rem;
            }

            .hero-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
                gap: 0.8rem;
            }

            .hero-chip {
                background: rgba(255, 255, 255, 0.12);
                border: 1px solid rgba(255, 255, 255, 0.16);
                border-radius: 18px;
                padding: 0.9rem 1rem;
            }

            .hero-chip span {
                display: block;
                font-size: 0.82rem;
                opacity: 0.82;
                margin-bottom: 0.2rem;
            }

            .hero-chip strong {
                font-size: 1.3rem;
                font-weight: 700;
            }

            .section-note {
                background: rgba(255, 255, 255, 0.72);
                border: 1px solid rgba(17, 64, 55, 0.12);
                border-radius: 18px;
                color: #49665f;
                padding: 0.85rem 1rem;
                margin-bottom: 1rem;
            }

            [data-testid="stMetric"] {
                background: rgba(255, 255, 255, 0.84);
                border: 1px solid rgba(17, 64, 55, 0.12);
                border-radius: 20px;
                padding: 0.9rem 1rem;
                box-shadow: 0 12px 24px rgba(25, 52, 45, 0.06);
            }

            div[data-baseweb="select"] > div,
            .stTextInput input,
            .stTextArea textarea,
            .stDateInput input,
            .stNumberInput input {
                border-radius: 14px !important;
                border: 1px solid rgba(17, 64, 55, 0.16) !important;
                background: rgba(255, 255, 255, 0.9) !important;
                color: #111827 !important;
            }

            .stButton > button,
            .stDownloadButton > button,
            [data-testid="stFormSubmitButton"] > button {
                border: none !important;
                border-radius: 999px !important;
                background: linear-gradient(135deg, #12473a 0%, #1e6f5c 100%) !important;
                color: white !important;
                font-weight: 600 !important;
                padding: 0.55rem 1.1rem !important;
                box-shadow: 0 14px 24px rgba(18, 71, 58, 0.16);
            }

            .stTabs [data-baseweb="tab-list"] {
                gap: 0.45rem;
            }

            .stTabs [data-baseweb="tab"] {
                background: rgba(255, 255, 255, 0.65);
                border: 1px solid rgba(17, 64, 55, 0.12);
                border-radius: 999px;
                height: 2.5rem;
                padding: 0 1rem;
            }

            .stTabs [aria-selected="true"] {
                background: linear-gradient(135deg, #12473a 0%, #1e6f5c 100%);
                color: white;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero(
    df_residuos: pd.DataFrame,
    df_melhorias: pd.DataFrame,
    df_equipe: pd.DataFrame,
):
    obras_monitoradas = int(df_residuos["obra"].nunique()) if not df_residuos.empty else 0
    equipe_total = int(df_equipe["quantidade"].sum()) if not df_equipe.empty else 0
    melhorias_abertas = (
        int(df_melhorias["status"].isin(["Planejado", "Em andamento"]).sum())
        if not df_melhorias.empty
        else 0
    )
    residuos_ativos = (
        int((df_residuos["status_processo"] != "Concluído").sum())
        if not df_residuos.empty
        else 0
    )

    st.markdown(
        f"""
        <div class="hero-card">
            <div class="hero-eyebrow">Operação, rastreabilidade e melhoria contínua</div>
            <div class="hero-title">Gestão de Resíduos da Construção Civil</div>
            <div class="hero-text">
                Painel central para registrar geração de resíduos, acompanhar destinação,
                organizar mão de obra e conduzir melhorias do processo com visão executiva.
            </div>
            <div class="hero-grid">
                <div class="hero-chip">
                    <span>Obras monitoradas</span>
                    <strong>{obras_monitoradas}</strong>
                </div>
                <div class="hero-chip">
                    <span>Equipe vinculada</span>
                    <strong>{equipe_total}</strong>
                </div>
                <div class="hero-chip">
                    <span>Resíduos em aberto</span>
                    <strong>{residuos_ativos}</strong>
                </div>
                <div class="hero-chip">
                    <span>Melhorias em curso</span>
                    <strong>{melhorias_abertas}</strong>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================
# Dados base
# =========================
apply_theme()
df_residuos = load_residuos()
df_melhorias = load_melhorias()
df_equipe = load_equipe()


# =========================
# Sidebar
# =========================
st.sidebar.title("🏗️ Gestão de Resíduos")
st.sidebar.markdown("**Empresa:** Construtora de Prédio Comercial")
st.sidebar.markdown("**Base:** Streamlit + SQLite")
st.sidebar.metric("Registros de resíduos", len(df_residuos))
st.sidebar.metric("Ações de melhoria", len(df_melhorias))
st.sidebar.metric(
    "Equipe cadastrada",
    int(df_equipe["quantidade"].sum()) if not df_equipe.empty else 0,
)
menu = st.sidebar.radio(
    "Navegação",
    [
        "Dashboard",
        "Cadastrar Resíduo",
        "Gerenciar Resíduos",
        "Melhoria Contínua",
        "Equipe / Mão de Obra",
        "Relatórios",
    ],
)


# =========================
# Cabeçalho principal
# =========================
render_hero(df_residuos, df_melhorias, df_equipe)
st.markdown(
    """
    <div class="section-note">
        Acompanhe registros operacionais, atualize dados da equipe, revise ações de melhoria e exporte relatórios sem sair do mesmo painel.
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================
# Dashboard
# =========================
if menu == "Dashboard":
    st.subheader("Dashboard Executivo")

    if df_residuos.empty:
        st.warning("Nenhum resíduo cadastrado ainda.")
    else:
        custo_total = float(df_residuos["custo_estimado"].fillna(0).sum())
        registros_reciclagem = int(
            (df_residuos["tipo_destinacao"] == "Reciclagem").sum()
        )
        registros_reaproveitamento = int(
            (df_residuos["tipo_destinacao"] == "Reaproveitamento").sum()
        )
        residuos_concluidos = int(
            (df_residuos["status_processo"] == "Concluído").sum()
        )
        melhorias_abertas = (
            int(df_melhorias["status"].isin(["Planejado", "Em andamento"]).sum())
            if not df_melhorias.empty
            else 0
        )

        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Registros totais", len(df_residuos))
        c2.metric("Para reciclagem", registros_reciclagem)
        c3.metric("Para reaproveitamento", registros_reaproveitamento)
        c4.metric("Processos concluídos", residuos_concluidos)
        c5.metric("Custo estimado", format_brl(custo_total))

        chart_tipo = (
            df_residuos.groupby("tipo_residuo", as_index=False)["id"]
            .count()
            .rename(columns={"id": "registros"})
            .sort_values("registros", ascending=False)
        )
        chart_dest = (
            df_residuos.groupby("tipo_destinacao", as_index=False)["id"]
            .count()
            .rename(columns={"id": "registros"})
            .sort_values("registros", ascending=False)
        )
        quantidade_por_unidade = (
            df_residuos.groupby("unidade", as_index=False)["quantidade"]
            .sum()
            .sort_values("quantidade", ascending=False)
        )
        quantidade_por_unidade["quantidade"] = quantidade_por_unidade["quantidade"].map(
            format_number
        )
        resumo_classe = (
            df_residuos.groupby("classe_residuo", as_index=False)
            .agg(registros=("id", "count"), custo_total=("custo_estimado", "sum"))
            .sort_values("registros", ascending=False)
        )
        resumo_classe["custo_total"] = resumo_classe["custo_total"].map(format_brl)
        custo_por_obra = (
            df_residuos.groupby("obra", as_index=False)["custo_estimado"]
            .sum()
            .sort_values("custo_estimado", ascending=False)
        )
        custo_por_obra["custo_estimado"] = custo_por_obra["custo_estimado"].map(
            format_brl
        )

        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("### Distribuição por tipo de resíduo")
            st.bar_chart(chart_tipo.set_index("tipo_residuo"))

        with col_b:
            st.markdown("### Distribuição por destinação")
            st.bar_chart(chart_dest.set_index("tipo_destinacao"))

        col_c, col_d = st.columns(2)
        with col_c:
            st.markdown("### Quantidade registrada por unidade")
            st.dataframe(quantidade_por_unidade, use_container_width=True, hide_index=True)

        with col_d:
            st.markdown("### Custos por obra")
            st.dataframe(custo_por_obra, use_container_width=True, hide_index=True)

        col_e, col_f = st.columns(2)
        with col_e:
            st.markdown("### Resumo por classe")
            st.dataframe(resumo_classe, use_container_width=True, hide_index=True)

        with col_f:
            st.markdown("### Melhoria contínua")
            m1, m2 = st.columns(2)
            m1.metric("Ações em aberto", melhorias_abertas)
            m2.metric(
                "Concluídas",
                int((df_melhorias["status"] == "Concluído").sum())
                if not df_melhorias.empty
                else 0,
            )
            if df_melhorias.empty:
                st.info("Nenhuma ação de melhoria cadastrada.")
            else:
                st.dataframe(
                    df_melhorias[
                        ["data_registro", "obra", "responsavel", "prazo", "status"]
                    ],
                    use_container_width=True,
                    hide_index=True,
                )


# =========================
# Cadastro de resíduos
# =========================
elif menu == "Cadastrar Resíduo":
    st.subheader("Cadastrar Novo Resíduo")
    st.caption("Registre geração, técnica de manejo, destinação e custo estimado.")

    with st.form("form_residuo", clear_on_submit=True):
        col1, col2, col3 = st.columns(3)

        with col1:
            data_registro = st.date_input("Data do registro", value=date.today())
            obra = st.text_input("Obra", value=OBRA_PADRAO)
            tipo_residuo = st.selectbox("Tipo de resíduo", TIPOS_RESIDUO)
            classe_residuo = st.selectbox("Classe do resíduo (CONAMA 307)", CLASSES_RESIDUO)
            quantidade = st.number_input("Quantidade", min_value=0.0, step=0.1)
            unidade = st.selectbox("Unidade", UNIDADES)

        with col2:
            tecnica_utilizada = st.text_area(
                "Técnica utilizada",
                placeholder="Ex.: segregação na origem, britagem, triagem manual, coleta seletiva...",
            )
            mao_obra_necessaria = st.text_area(
                "Mão de obra necessária",
                placeholder="Ex.: 1 encarregado, 2 serventes, 1 operador de máquina",
            )
            local_destinacao = st.text_input(
                "Local de destinação ou reaproveitamento",
                placeholder="Ex.: usina de reciclagem, canteiro, cooperativa, aterro licenciado",
            )
            tipo_destinacao = st.selectbox("Tipo de destinação", TIPOS_DESTINACAO)

        with col3:
            como_deve_ser_feito = st.text_area(
                "Como deve ser feito",
                placeholder="Descreva o procedimento correto para separação, armazenamento e destinação.",
            )
            status_processo = st.selectbox("Status do processo", STATUS_PROCESSO)
            custo_estimado = st.number_input(
                "Custo estimado (R$)", min_value=0.0, step=100.0
            )
            observacoes = st.text_area("Observações")

        submitted = st.form_submit_button("Salvar resíduo", type="primary")

        if submitted:
            if (
                not obra.strip()
                or not tecnica_utilizada.strip()
                or not mao_obra_necessaria.strip()
                or not local_destinacao.strip()
                or not como_deve_ser_feito.strip()
            ):
                st.error("Preencha todos os campos obrigatórios para salvar o registro.")
            else:
                execute_sql(
                    """
                    INSERT INTO residuos (
                        data_registro, obra, tipo_residuo, classe_residuo, quantidade, unidade,
                        tecnica_utilizada, mao_obra_necessaria, local_destinacao, tipo_destinacao,
                        como_deve_ser_feito, status_processo, custo_estimado, observacoes, criado_em
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        data_registro.isoformat(),
                        obra.strip(),
                        tipo_residuo,
                        classe_residuo,
                        quantidade,
                        unidade,
                        tecnica_utilizada.strip(),
                        mao_obra_necessaria.strip(),
                        local_destinacao.strip(),
                        tipo_destinacao,
                        como_deve_ser_feito.strip(),
                        status_processo,
                        custo_estimado,
                        observacoes.strip(),
                        datetime.now().isoformat(),
                    ),
                )
                st.success("Resíduo cadastrado com sucesso.")
                st.rerun()


# =========================
# Gerenciar resíduos
# =========================
elif menu == "Gerenciar Resíduos":
    st.subheader("Gerenciar Resíduos")

    if df_residuos.empty:
        st.info("Nenhum dado cadastrado.")
    else:
        colf1, colf2, colf3 = st.columns(3)
        filtro_obra = colf1.selectbox(
            "Filtrar por obra", ["Todas"] + sorted(df_residuos["obra"].unique().tolist())
        )
        filtro_dest = colf2.selectbox(
            "Filtrar por destinação",
            ["Todas"] + sorted(df_residuos["tipo_destinacao"].unique().tolist()),
        )
        filtro_status = colf3.selectbox(
            "Filtrar por status",
            ["Todos"] + sorted(df_residuos["status_processo"].unique().tolist()),
        )

        filtrado = df_residuos.copy()
        if filtro_obra != "Todas":
            filtrado = filtrado[filtrado["obra"] == filtro_obra]
        if filtro_dest != "Todas":
            filtrado = filtrado[filtrado["tipo_destinacao"] == filtro_dest]
        if filtro_status != "Todos":
            filtrado = filtrado[filtrado["status_processo"] == filtro_status]

        st.caption(f"Mostrando {len(filtrado)} de {len(df_residuos)} registros.")
        st.dataframe(
            filtrado[
                [
                    "id",
                    "data_registro",
                    "obra",
                    "tipo_residuo",
                    "classe_residuo",
                    "quantidade",
                    "unidade",
                    "tipo_destinacao",
                    "local_destinacao",
                    "status_processo",
                    "custo_estimado",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

        tab_editar, tab_excluir = st.tabs(["Editar registro", "Excluir registro"])

        with tab_editar:
            ids = filtrado["id"].tolist()
            if not ids:
                st.info("Nenhum registro disponível com os filtros aplicados.")
            else:
                id_editar = st.selectbox(
                    "Selecione o ID para editar",
                    ids,
                    key="residuo_id_editar",
                )
                registro = get_row_by_id("residuos", int(id_editar))

                with st.form(f"form_edit_residuo_{id_editar}"):
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        data_registro = st.date_input(
                            "Data do registro",
                            value=parse_date(registro["data_registro"]),
                            key=f"edit_residuo_data_{id_editar}",
                        )
                        obra = st.text_input(
                            "Obra",
                            value=text_or_empty(registro["obra"]),
                            key=f"edit_residuo_obra_{id_editar}",
                        )
                        tipo_residuo = st.selectbox(
                            "Tipo de resíduo",
                            TIPOS_RESIDUO,
                            index=option_index(TIPOS_RESIDUO, registro["tipo_residuo"]),
                            key=f"edit_residuo_tipo_{id_editar}",
                        )
                        classe_residuo = st.selectbox(
                            "Classe do resíduo (CONAMA 307)",
                            CLASSES_RESIDUO,
                            index=option_index(
                                CLASSES_RESIDUO, registro["classe_residuo"]
                            ),
                            key=f"edit_residuo_classe_{id_editar}",
                        )
                        quantidade = st.number_input(
                            "Quantidade",
                            min_value=0.0,
                            step=0.1,
                            value=float(registro["quantidade"]),
                            key=f"edit_residuo_qtd_{id_editar}",
                        )
                        unidade = st.selectbox(
                            "Unidade",
                            UNIDADES,
                            index=option_index(UNIDADES, registro["unidade"]),
                            key=f"edit_residuo_unidade_{id_editar}",
                        )

                    with col2:
                        tecnica_utilizada = st.text_area(
                            "Técnica utilizada",
                            value=text_or_empty(registro["tecnica_utilizada"]),
                            key=f"edit_residuo_tecnica_{id_editar}",
                        )
                        mao_obra_necessaria = st.text_area(
                            "Mão de obra necessária",
                            value=text_or_empty(registro["mao_obra_necessaria"]),
                            key=f"edit_residuo_mao_{id_editar}",
                        )
                        local_destinacao = st.text_input(
                            "Local de destinação ou reaproveitamento",
                            value=text_or_empty(registro["local_destinacao"]),
                            key=f"edit_residuo_local_{id_editar}",
                        )
                        tipo_destinacao = st.selectbox(
                            "Tipo de destinação",
                            TIPOS_DESTINACAO,
                            index=option_index(
                                TIPOS_DESTINACAO, registro["tipo_destinacao"]
                            ),
                            key=f"edit_residuo_dest_{id_editar}",
                        )

                    with col3:
                        como_deve_ser_feito = st.text_area(
                            "Como deve ser feito",
                            value=text_or_empty(registro["como_deve_ser_feito"]),
                            key=f"edit_residuo_como_{id_editar}",
                        )
                        status_processo = st.selectbox(
                            "Status do processo",
                            STATUS_PROCESSO,
                            index=option_index(
                                STATUS_PROCESSO, registro["status_processo"]
                            ),
                            key=f"edit_residuo_status_{id_editar}",
                        )
                        custo_estimado = st.number_input(
                            "Custo estimado (R$)",
                            min_value=0.0,
                            step=100.0,
                            value=float(registro["custo_estimado"]),
                            key=f"edit_residuo_custo_{id_editar}",
                        )
                        observacoes = st.text_area(
                            "Observações",
                            value=text_or_empty(registro["observacoes"]),
                            key=f"edit_residuo_obs_{id_editar}",
                        )

                    salvar_edicao = st.form_submit_button(
                        "Atualizar resíduo", type="primary"
                    )

                    if salvar_edicao:
                        if (
                            not obra.strip()
                            or not tecnica_utilizada.strip()
                            or not mao_obra_necessaria.strip()
                            or not local_destinacao.strip()
                            or not como_deve_ser_feito.strip()
                        ):
                            st.error(
                                "Preencha todos os campos obrigatórios antes de atualizar."
                            )
                        else:
                            update_residuo(
                                int(id_editar),
                                data_registro.isoformat(),
                                obra.strip(),
                                tipo_residuo,
                                classe_residuo,
                                quantidade,
                                unidade,
                                tecnica_utilizada.strip(),
                                mao_obra_necessaria.strip(),
                                local_destinacao.strip(),
                                tipo_destinacao,
                                como_deve_ser_feito.strip(),
                                status_processo,
                                custo_estimado,
                                observacoes.strip(),
                            )
                            st.success("Registro atualizado com sucesso.")
                            st.rerun()

        with tab_excluir:
            ids = filtrado["id"].tolist()
            if ids:
                id_excluir = st.selectbox(
                    "Selecione o ID para excluir",
                    ids,
                    key="residuo_id_excluir",
                )
                if st.button("Excluir resíduo", type="primary"):
                    delete_by_id("residuos", int(id_excluir))
                    st.success("Registro excluído com sucesso.")
                    st.rerun()
            else:
                st.info("Nenhum registro disponível para exclusão.")


# =========================
# Melhoria contínua
# =========================
elif menu == "Melhoria Contínua":
    st.subheader("Melhoria Contínua do Processo")

    with st.form("form_melhoria", clear_on_submit=True):
        mc1, mc2 = st.columns(2)
        with mc1:
            data_registro = st.date_input("Data", value=date.today(), key="mc_data")
            obra = st.text_input("Obra", value=OBRA_PADRAO, key="mc_obra")
            problema_identificado = st.text_area("Problema identificado")
            acao_melhoria = st.text_area("Ação de melhoria")
        with mc2:
            responsavel = st.text_input("Responsável")
            prazo = st.date_input("Prazo", value=date.today(), key="mc_prazo")
            status = st.selectbox("Status", STATUS_MELHORIA)
            resultado_esperado = st.text_area("Resultado esperado")

        salvar_mc = st.form_submit_button("Salvar ação de melhoria", type="primary")

        if salvar_mc:
            if (
                not problema_identificado.strip()
                or not acao_melhoria.strip()
                or not responsavel.strip()
                or not resultado_esperado.strip()
            ):
                st.error("Preencha todos os campos da melhoria contínua.")
            else:
                execute_sql(
                    """
                    INSERT INTO melhorias_continuas (
                        data_registro, obra, problema_identificado, acao_melhoria, responsavel,
                        prazo, status, resultado_esperado, criado_em
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        data_registro.isoformat(),
                        obra.strip(),
                        problema_identificado.strip(),
                        acao_melhoria.strip(),
                        responsavel.strip(),
                        prazo.isoformat(),
                        status,
                        resultado_esperado.strip(),
                        datetime.now().isoformat(),
                    ),
                )
                st.success("Ação de melhoria cadastrada com sucesso.")
                st.rerun()

    st.markdown("### Ações cadastradas")
    if df_melhorias.empty:
        st.info("Nenhuma ação cadastrada.")
    else:
        st.dataframe(
            df_melhorias[
                [
                    "id",
                    "data_registro",
                    "obra",
                    "responsavel",
                    "prazo",
                    "status",
                    "resultado_esperado",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

        tab_editar_mc, tab_excluir_mc = st.tabs(["Editar ação", "Excluir ação"])

        with tab_editar_mc:
            ids_mc = df_melhorias["id"].tolist()
            id_editar_mc = st.selectbox(
                "Selecione o ID para editar",
                ids_mc,
                key="melhoria_id_editar",
            )
            melhoria = get_row_by_id("melhorias_continuas", int(id_editar_mc))

            with st.form(f"form_edit_melhoria_{id_editar_mc}"):
                col1, col2 = st.columns(2)
                with col1:
                    data_registro = st.date_input(
                        "Data",
                        value=parse_date(melhoria["data_registro"]),
                        key=f"edit_melhoria_data_{id_editar_mc}",
                    )
                    obra = st.text_input(
                        "Obra",
                        value=text_or_empty(melhoria["obra"]),
                        key=f"edit_melhoria_obra_{id_editar_mc}",
                    )
                    problema_identificado = st.text_area(
                        "Problema identificado",
                        value=text_or_empty(melhoria["problema_identificado"]),
                        key=f"edit_melhoria_prob_{id_editar_mc}",
                    )
                    acao_melhoria = st.text_area(
                        "Ação de melhoria",
                        value=text_or_empty(melhoria["acao_melhoria"]),
                        key=f"edit_melhoria_acao_{id_editar_mc}",
                    )
                with col2:
                    responsavel = st.text_input(
                        "Responsável",
                        value=text_or_empty(melhoria["responsavel"]),
                        key=f"edit_melhoria_resp_{id_editar_mc}",
                    )
                    prazo = st.date_input(
                        "Prazo",
                        value=parse_date(melhoria["prazo"]),
                        key=f"edit_melhoria_prazo_{id_editar_mc}",
                    )
                    status = st.selectbox(
                        "Status",
                        STATUS_MELHORIA,
                        index=option_index(STATUS_MELHORIA, melhoria["status"]),
                        key=f"edit_melhoria_status_{id_editar_mc}",
                    )
                    resultado_esperado = st.text_area(
                        "Resultado esperado",
                        value=text_or_empty(melhoria["resultado_esperado"]),
                        key=f"edit_melhoria_resultado_{id_editar_mc}",
                    )

                salvar_edicao_mc = st.form_submit_button(
                    "Atualizar ação", type="primary"
                )

                if salvar_edicao_mc:
                    if (
                        not problema_identificado.strip()
                        or not acao_melhoria.strip()
                        or not responsavel.strip()
                        or not resultado_esperado.strip()
                    ):
                        st.error(
                            "Preencha todos os campos obrigatórios antes de atualizar."
                        )
                    else:
                        update_melhoria(
                            int(id_editar_mc),
                            data_registro.isoformat(),
                            obra.strip(),
                            problema_identificado.strip(),
                            acao_melhoria.strip(),
                            responsavel.strip(),
                            prazo.isoformat(),
                            status,
                            resultado_esperado.strip(),
                        )
                        st.success("Ação atualizada com sucesso.")
                        st.rerun()

        with tab_excluir_mc:
            ids_mc = df_melhorias["id"].tolist()
            id_excluir_mc = st.selectbox(
                "Selecione o ID para excluir",
                ids_mc,
                key="melhoria_id_excluir",
            )
            if st.button("Excluir ação", type="primary"):
                delete_by_id("melhorias_continuas", int(id_excluir_mc))
                st.success("Ação excluída com sucesso.")
                st.rerun()


# =========================
# Equipe / mão de obra
# =========================
elif menu == "Equipe / Mão de Obra":
    st.subheader("Equipe / Mão de Obra Necessária")

    with st.form("form_equipe", clear_on_submit=True):
        e1, e2, e3 = st.columns(3)
        with e1:
            nome = st.text_input("Nome")
            funcao = st.text_input("Função")
        with e2:
            quantidade = st.number_input(
                "Quantidade de profissionais", min_value=1, step=1
            )
            obra = st.text_input("Obra", value=OBRA_PADRAO, key="eq_obra")
        with e3:
            observacoes = st.text_area("Observações")

        salvar_eq = st.form_submit_button("Salvar equipe", type="primary")
        if salvar_eq:
            if not nome.strip() or not funcao.strip() or not obra.strip():
                st.error("Preencha os campos obrigatórios da equipe.")
            else:
                execute_sql(
                    "INSERT INTO equipe (nome, funcao, quantidade, obra, observacoes) VALUES (?, ?, ?, ?, ?)",
                    (
                        nome.strip(),
                        funcao.strip(),
                        int(quantidade),
                        obra.strip(),
                        observacoes.strip(),
                    ),
                )
                st.success("Registro de equipe salvo com sucesso.")
                st.rerun()

    st.markdown("### Equipe cadastrada")
    if df_equipe.empty:
        st.info("Nenhum integrante cadastrado.")
    else:
        st.dataframe(df_equipe, use_container_width=True, hide_index=True)

        tab_editar_eq, tab_excluir_eq = st.tabs(
            ["Editar integrante", "Excluir integrante"]
        )

        with tab_editar_eq:
            ids_eq = df_equipe["id"].tolist()
            id_editar_eq = st.selectbox(
                "Selecione o ID para editar",
                ids_eq,
                key="equipe_id_editar",
            )
            integrante = get_row_by_id("equipe", int(id_editar_eq))

            with st.form(f"form_edit_equipe_{id_editar_eq}"):
                e1, e2, e3 = st.columns(3)
                with e1:
                    nome = st.text_input(
                        "Nome",
                        value=text_or_empty(integrante["nome"]),
                        key=f"edit_equipe_nome_{id_editar_eq}",
                    )
                    funcao = st.text_input(
                        "Função",
                        value=text_or_empty(integrante["funcao"]),
                        key=f"edit_equipe_funcao_{id_editar_eq}",
                    )
                with e2:
                    quantidade = st.number_input(
                        "Quantidade de profissionais",
                        min_value=1,
                        step=1,
                        value=int(integrante["quantidade"]),
                        key=f"edit_equipe_qtd_{id_editar_eq}",
                    )
                    obra = st.text_input(
                        "Obra",
                        value=text_or_empty(integrante["obra"]),
                        key=f"edit_equipe_obra_{id_editar_eq}",
                    )
                with e3:
                    observacoes = st.text_area(
                        "Observações",
                        value=text_or_empty(integrante["observacoes"]),
                        key=f"edit_equipe_obs_{id_editar_eq}",
                    )

                salvar_edicao_eq = st.form_submit_button(
                    "Atualizar integrante", type="primary"
                )
                if salvar_edicao_eq:
                    if not nome.strip() or not funcao.strip() or not obra.strip():
                        st.error(
                            "Preencha os campos obrigatórios antes de atualizar o integrante."
                        )
                    else:
                        update_equipe(
                            int(id_editar_eq),
                            nome.strip(),
                            funcao.strip(),
                            int(quantidade),
                            obra.strip(),
                            observacoes.strip(),
                        )
                        st.success("Integrante atualizado com sucesso.")
                        st.rerun()

        with tab_excluir_eq:
            ids_eq = df_equipe["id"].tolist()
            id_excluir_eq = st.selectbox(
                "Selecione o ID para excluir",
                ids_eq,
                key="equipe_id_excluir",
            )
            if st.button("Excluir integrante", type="primary"):
                delete_by_id("equipe", int(id_excluir_eq))
                st.success("Integrante excluído com sucesso.")
                st.rerun()


# =========================
# Relatórios
# =========================
elif menu == "Relatórios":
    st.subheader("Relatórios e Exportação")

    if df_residuos.empty:
        st.info("Cadastre resíduos para gerar relatórios.")
    else:
        relatorio = df_residuos.copy()
        relatorio["custo_estimado"] = relatorio["custo_estimado"].astype(float)
        resumo_destinacao = (
            relatorio.groupby(["tipo_destinacao", "unidade"], as_index=False)["quantidade"]
            .sum()
            .sort_values(["tipo_destinacao", "unidade"])
        )
        resumo_destinacao["quantidade"] = resumo_destinacao["quantidade"].map(
            format_number
        )

        st.markdown("### Relatório detalhado de resíduos")
        st.dataframe(relatorio, use_container_width=True, hide_index=True)

        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("### Resumo técnico por destinação e unidade")
            st.dataframe(resumo_destinacao, use_container_width=True, hide_index=True)

        with col_b:
            st.markdown("### Leitura executiva")
            st.info(
                "A operação exige segregação na origem, equipe compatível com o volume gerado, rastreabilidade da destinação e revisão contínua para reduzir perdas e custos."
            )
            st.write(
                "1. Segregar os resíduos por classe e tipo na frente de serviço.\n"
                "2. Identificar áreas e recipientes de armazenamento temporário.\n"
                "3. Destinar recicláveis para empresas e cooperativas licenciadas.\n"
                "4. Reaproveitar internamente materiais em bom estado.\n"
                "5. Registrar ações de melhoria contínua para reduzir desperdícios."
            )

        csv_residuos = relatorio.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "Baixar relatório de resíduos (CSV)",
            data=csv_residuos,
            file_name="relatorio_residuos_construcao.csv",
            mime="text/csv",
        )

        if not df_melhorias.empty:
            csv_melhorias = df_melhorias.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                "Baixar relatório de melhoria contínua (CSV)",
                data=csv_melhorias,
                file_name="relatorio_melhoria_continua.csv",
                mime="text/csv",
            )

        if not df_equipe.empty:
            csv_equipe = df_equipe.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                "Baixar relatório da equipe (CSV)",
                data=csv_equipe,
                file_name="relatorio_equipe_obra.csv",
                mime="text/csv",
            )


st.divider()
st.caption(
    "Desenvolvido para controle operacional de resíduos, destinação e melhoria contínua em obras de construção civil."
)

# Instruções rápidas para execução
st.sidebar.markdown("---")
st.sidebar.markdown("### Como executar")
st.sidebar.code(
    "pip install -r requirements.txt\nstreamlit run app_gestao_residuos_construcao.py"
)
