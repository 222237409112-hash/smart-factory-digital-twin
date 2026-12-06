
import os
import time
import pandas as pd
import psycopg2
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Smart Factory Digital Twin",
    page_icon="🏭",
    layout="wide"
)

st.title("🏭 Smart Factory — Digital Twin")
st.caption("Plateforme intelligente de surveillance industrielle")

def connect_db():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "database"),
        database=os.getenv("DB_NAME", "factory"),
        user=os.getenv("DB_USER", "admin"),
        password=os.getenv("DB_PASSWORD", "factory123"),
        connect_timeout=5
    )

def load_data():
    with connect_db() as conn:
        return pd.read_sql_query("""
            SELECT *
            FROM sensor_data
            ORDER BY created_at DESC
            LIMIT 500
        """, conn)

# Actualisation automatique toutes les 5 secondes
if st.button("Actualiser les données"):
    st.rerun()

try:
    df = load_data()

    if df.empty:
        st.warning("Aucune donnée. Attends le démarrage du simulateur.")
        st.stop()

    total = len(df)
    anomalies = int(df["anomaly"].sum())
    normal = total - anomalies

    st.subheader("Indicateurs principaux")

    c1, c2, c3 = st.columns(3)
    c1.metric("Total des mesures", total)
    c2.metric("Mesures normales", normal)
    c3.metric("Anomalies détectées", anomalies)

    st.divider()

    st.subheader("Évolution de la température")

    fig = px.line(
        df.sort_values("created_at"),
        x="created_at",
        y="temperature",
        color="machine_id",
        markers=True,
        title="Température des machines"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Analyse des vibrations")

    fig2 = px.scatter(
        df,
        x="temperature",
        y="vibration",
        color="anomaly",
        hover_data=["machine_id", "speed"],
        title="Température et vibration"
    )

    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("État des machines")

    latest = (
        df.sort_values("created_at")
        .groupby("machine_id")
        .tail(1)
    )

    positions = {
        "M1": (0, 0, 0),
        "M2": (5, 0, 0),
        "M3": (2.5, 4, 0)
    }

    fig3 = go.Figure()

    for _, row in latest.iterrows():
        x, y, z = positions[row["machine_id"]]
        color = "red" if row["anomaly"] else "green"

        fig3.add_trace(go.Scatter3d(
            x=[x], y=[y], z=[z],
            mode="markers+text",
            marker=dict(size=18, color=color),
            text=[row["machine_id"]],
            textposition="top center",
            name=row["machine_id"]
        ))

    fig3.update_layout(
        title="Visualisation 3D des machines",
        scene=dict(
            xaxis_title="Position X",
            yaxis_title="Position Y",
            zaxis_title="Position Z"
        ),
        height=500
    )

    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Historique des mesures")
    st.dataframe(df, use_container_width=True)

    st.caption("Vert : fonctionnement normal | Rouge : anomalie")

except Exception as error:
    st.error(f"Erreur : {error}")
    st.info("Vérifie que PostgreSQL et le simulateur sont démarrés.")

