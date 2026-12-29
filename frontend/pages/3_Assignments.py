import pandas as pd
import streamlit as st

import api

st.title("Assignments")
rows = api.get("/assignments")
if not rows:
    st.info("No assignments yet.")
    st.stop()

st.dataframe(pd.DataFrame(rows)[["lead_id", "lead_name", "advisor_name", "method", "reason", "assigned_at"]],
             hide_index=True, width="stretch")

st.subheader("Details, history and reassignment")
pick = st.selectbox("Lead", rows, format_func=lambda r: f"#{r['lead_id']} {r['lead_name']} → {r['advisor_name']}")
st.info(f"**Why {pick['advisor_name']}?** {pick['reason']}")

hist = api.get(f"/assignments/{pick['lead_id']}/history")
st.dataframe(pd.DataFrame(hist)[["changed_at", "from_advisor", "to_advisor", "method", "reason"]],
             hide_index=True, width="stretch")

advisors = [a for a in api.get("/advisors") if a["is_active"] and a["id"] != pick["advisor_id"]]
with st.form("reassign"):
    target = st.selectbox("Reassign to", advisors, format_func=lambda a: f"{a['name']} ({a['workload']}/{a['max_capacity']})")
    reason = st.text_input("Reason", "Manual reassignment")
    if st.form_submit_button("Reassign") and target:
        try:
            api.post(f"/assignments/{pick['lead_id']}/reassign", {"advisor_id": target["id"], "reason": reason})
            st.success("Reassigned.")
            st.rerun()
        except api.ApiError as e:
            st.error(str(e))
