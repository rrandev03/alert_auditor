

import streamlit as st
from tools.preprocess import stats
from tools.check_co_fire import cofire
from tools.check_fast_fire import fast_fire
from agent import run
import pandas as pd
import plotly.express as px
from data import generate_data

def color_action(val):
    colors = {"delete": "background-color:#FCEBEB;color:#A32D2D",
              "tune":   "background-color:#FAEEDA;color:#854F0B",
              "keep":   "background-color:#E1F5EE;color:#085041",
              "reassign":"background-color:#E6F1FB;color:#0C447C"}
    return colors.get(val, "")

#st.title('Alert Fatigue Auditor')
st.set_page_config(page_title="Alert Fatigue Auditor", layout="wide", page_icon="🚨")

st.markdown("""
<div style="border: 0px dashed var(--color-border-secondary, #ccc); 
     border-radius: 0px; padding: 1rem; text-align: center;
     background: var(--secondary-background-color);">
    <span style="font-size: 20px;">📂</span>
    <p style="font-size: 20px; font-weight: 500; margin: 4px 0 2px;">First, upload your alert data</p>
    <p style="font-size: 13px; color: gray; margin: 0;">CSV format · 7-day window recommended</p>
</div>
""", unsafe_allow_html=True)

_, center, _ = st.columns([2, 3, 2])
with center:
    uploaded = st.file_uploader("", type="csv", label_visibility="collapsed")
    if uploaded:
        st.session_state.df = pd.read_csv(uploaded)
        st.session_state.data_source = f"📄 {uploaded.name}"
    if "df" in st.session_state:
        source = st.session_state.get("data_source", "Data loaded")
        st.success(f"✅ {source} — {len(st.session_state.df):,} rows ready")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🎲 Mock data", use_container_width=True):
            st.session_state.df = generate_data()
            st.session_state.data_source = "Mock dataset"
            st.rerun()
    with col2:
        if "df" in st.session_state:
            csv = st.session_state.df.to_csv(index=False).encode("utf-8")
            st.download_button("Download CSV", data=csv, file_name="alert_data.csv", mime="text/csv", use_container_width=True)
        else:
            st.button("Download CSV", disabled=True, use_container_width=True)
    with col3:
        if st.button("🔍 Run Audit", type="primary", use_container_width=True):
            if "df" not in st.session_state:
                st.error("Please upload a CSV or generate mock data.")
            else:
                with st.spinner("Auditing..."):
                    time = pd.to_datetime(st.session_state.df['resolved_time'])
                    st.session_state.timeframe = str(time.dt.date.min()) + ' to ' + str(time.dt.date.max())
                    st.session_state.summary = stats(st.session_state.df)
                    st.session_state.summary = st.session_state.summary.rename(columns={'alert_name': 'Alert', 'affected_service': "Service", 'fire_count': 'Times Fired', 'avg_resolution_time': 'Average Resolution Time (min)', 'most_common_action': 'Most Common Action', 'most_common_responder': 'Most Common Responding Team'})
                    st.session_state.patterns_cofire = cofire(st.session_state.df)
                    st.session_state.patterns_fast_fire = fast_fire(st.session_state.df)
                    st.session_state.report = run(st.session_state.summary, st.session_state.patterns_fast_fire, st.session_state.patterns_cofire)

if "report" in st.session_state:
    st.session_state.results_df = pd.DataFrame([
    {
        "Alert": a.alert_name,
        "Service": a.service,
        "Recommendation": a.action,
        "Reasoning": a.reasoning
    }
    for a in st.session_state.report.alerts
])
    st.divider()
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Alerts Audited", len(st.session_state.df))
    col2.metric("High Noise", len(st.session_state.results_df[st.session_state.results_df["Recommendation"] == "delete"]))
    col3.metric("Co-firing Pairs", len(st.session_state.patterns_cofire) / 2)
    col4.metric("Alerts to Keep", len(st.session_state.results_df[st.session_state.results_df["Recommendation"] == "keep"]))

if "summary" in st.session_state:
    chart = st.selectbox("Select chart", [
        "Times Fired per Alert",
        "Avg Resolve Time",
        # "Alerts per Responder",
        # "Most Common Action Taken"
    ])

    if chart == "Times Fired per Alert":
        fig = px.bar(
            st.session_state.summary,
            x="Alert",
            y="Times Fired",
            color="Service",
            barmode="group",
            #labels={"affected_service": "Service", "fire_count": "Times Fired", "alert_name": "Alert"}
        )

    elif chart == "Avg Resolve Time":
        fig = px.bar(
            st.session_state.summary,
            x="Alert",
            y='Average Resolution Time (min)',
            color="Service",
            barmode="group",
            #labels={"affected_service": "Service", "resolution_time": "Avg Resolve Time (min)", "alert_name": "Alert"}
        )

    st.plotly_chart(fig)
    
    st.header(f"Alerting Summary For {st.session_state.timeframe}")
    st.dataframe(st.session_state.summary, hide_index=True)
    
    st.header(f"Alerting Recommendations")
    colors = {
    "delete": "🔴", "tune": "🟡", "keep": "🟢", "reassign": "🔵"
}
    st.session_state.results_df = st.session_state.results_df.sort_values(by='Recommendation')
    for _, row in st.session_state.results_df.iterrows():
        icon = colors.get(row['Recommendation'], "⚪")
        with st.expander(f"{icon} {row['Alert']} — {row['Service']} · {row['Recommendation'].upper()}"):
            st.markdown(row['Reasoning'])
#     st.dataframe(st.session_state.results_df.style.map(color_action, subset=["Recommendation"]), hide_index=True, use_container_width=True, column_config={
#         "Alert": st.column_config.TextColumn(width="medium"),
#         "Service": st.column_config.TextColumn(width="small"),
#         "Recommendation": st.column_config.TextColumn(width="small"),
#         "Reasoning": st.column_config.TextColumn(width="large")
#     }
# )
    
    st.header(f'Slack Summary')
    st.info(st.session_state.report.slack_message)