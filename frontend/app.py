import pandas as pd
import plotly.express as px
import streamlit as st

import api

st.set_page_config(page_title="LeadFlow", page_icon="📈", layout="wide")
st.title("📈 LeadFlow Dashboard")
st.caption("Demo app with fake data: lead intake, advisor management and automatic routing.")

try:
    d = api.get("/dashboard")
except api.ApiError as e:
    st.error(str(e))
    st.stop()

c = st.columns(4)
c[0].metric("Total leads", d["total_leads"])
c[1].metric("Assigned", d["assigned_leads"])
c[2].metric("Unassigned", d["unassigned_leads"])
c[3].metric("Active advisors", d["active_advisors"])

left, right = st.columns(2)
with left:
    st.subheader("Advisor workload")
    w = pd.DataFrame(d["advisor_workload"])
    if not w.empty:
        w["available"] = (w["capacity"] - w["open_leads"]).clip(lower=0)
        fig = px.bar(w, y="advisor", x=["open_leads", "available"], orientation="h",
                     labels={"value": "Leads", "variable": ""}, barmode="stack")
        st.plotly_chart(fig, width="stretch")
with right:
    st.subheader("Leads by status")
    s = pd.DataFrame({"status": list(d["leads_by_status"]), "count": list(d["leads_by_status"].values())})
    if not s.empty:
        st.plotly_chart(px.pie(s, names="status", values="count", hole=0.45), width="stretch")
