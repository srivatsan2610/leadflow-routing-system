import pandas as pd
import streamlit as st

import api

st.title("Advisors")
products = api.get("/products")

with st.expander("➕ Add advisor"):
    with st.form("new_advisor", clear_on_submit=True):
        c1, c2 = st.columns(2)
        name, email = c1.text_input("Name"), c2.text_input("Email")
        states = st.text_input("Licensed states (comma separated, e.g. CT, MA)")
        specs = st.multiselect("Specializations", products)
        cap = st.number_input("Max lead capacity", 1, 100, 10)
        if st.form_submit_button("Add"):
            try:
                api.post("/advisors", dict(name=name, email=email, max_capacity=int(cap),
                                           states=[s.strip() for s in states.split(",") if s.strip()],
                                           specializations=specs))
                st.success("Advisor added; waiting leads were re-routed.")
            except api.ApiError as e:
                st.error(str(e))

advisors = api.get("/advisors")
if advisors:
    df = pd.DataFrame(advisors)
    df["states"] = df["states"].map(", ".join)
    df["specializations"] = df["specializations"].map(", ".join)
    df["load"] = df["workload"].astype(str) + " / " + df["max_capacity"].astype(str)
    st.dataframe(df[["id", "name", "email", "states", "specializations", "load", "is_active"]],
                 hide_index=True, width="stretch")

    st.subheader("Manage advisor")
    pick = st.selectbox("Advisor", advisors, format_func=lambda a: f"{a['name']} ({'active' if a['is_active'] else 'disabled'})")
    c1, c2 = st.columns(2)
    new_cap = c1.number_input("Max capacity", 1, 100, pick["max_capacity"])
    if c1.button("Update capacity"):
        try:
            api.patch(f"/advisors/{pick['id']}", {"max_capacity": int(new_cap)})
            st.rerun()
        except api.ApiError as e:
            st.error(str(e))
    label = "Disable advisor" if pick["is_active"] else "Enable advisor"
    if c2.button(label):
        api.patch(f"/advisors/{pick['id']}", {"is_active": not pick["is_active"]})
        st.rerun()
