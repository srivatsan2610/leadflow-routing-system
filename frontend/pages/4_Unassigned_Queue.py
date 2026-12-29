import pandas as pd
import streamlit as st

import api

st.title("Unassigned queue")
st.caption("Leads with no eligible advisor (state, product, availability or capacity). Advisors can claim them here.")

if st.button("🔄 Retry automatic routing"):
    st.success(f"Routed {api.post('/assignments/route-unassigned')['assigned']} lead(s).")

leads = api.get("/leads", unassigned=True)
if not leads:
    st.success("Queue is empty.")
    st.stop()

st.dataframe(pd.DataFrame(leads)[["id", "name", "state", "product_interest", "status"]],
             hide_index=True, width="stretch")

advisors = [a for a in api.get("/advisors") if a["is_active"]]
with st.form("claim"):
    lead = st.selectbox("Lead", leads, format_func=lambda l: f"#{l['id']} {l['name']} ({l['state']}, {l['product_interest']})")
    adv = st.selectbox("Claiming advisor", advisors, format_func=lambda a: f"{a['name']} ({a['workload']}/{a['max_capacity']})")
    if st.form_submit_button("Claim lead"):
        try:
            api.post(f"/assignments/{lead['id']}/claim", {"advisor_id": adv["id"]})
            st.success("Claimed.")
            st.rerun()
        except api.ApiError as e:
            st.error(str(e))
