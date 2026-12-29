import pandas as pd
import streamlit as st

import api

st.title("Leads")
STATUSES = ["New", "Contacted", "Qualified", "Converted", "Lost"]
products = api.get("/products")

with st.expander("➕ Add new lead"):
    with st.form("new_lead", clear_on_submit=True):
        c1, c2 = st.columns(2)
        name, email = c1.text_input("Name"), c2.text_input("Email")
        phone, state = c1.text_input("Phone"), c2.text_input("State (2 letters)", max_chars=2)
        product = st.selectbox("Product interest", products)
        notes = st.text_area("Notes")
        if st.form_submit_button("Create & route"):
            try:
                lead = api.post("/leads", dict(name=name, email=email, phone=phone or None,
                                               state=state, product_interest=product, notes=notes or None))
                st.success(f"Created. Assigned to {lead['advisor_name']}." if lead["advisor_name"]
                           else "Created. No eligible advisor, so it is in the unassigned queue.")
            except api.ApiError as e:
                st.error(str(e))

f1, f2 = st.columns(2)
status_f = f1.selectbox("Status filter", ["All"] + STATUSES)
state_f = f2.text_input("State filter", max_chars=2)
params = {k: v for k, v in {"status": None if status_f == "All" else status_f, "state": state_f or None}.items() if v}
leads = api.get("/leads", **params)

if leads:
    df = pd.DataFrame(leads)[["id", "name", "email", "state", "product_interest", "status", "advisor_name"]]
    st.dataframe(df.rename(columns={"advisor_name": "advisor"}), hide_index=True, width="stretch")

    st.subheader("Update lead")
    pick = st.selectbox("Lead", leads, format_func=lambda l: f"#{l['id']} {l['name']} ({l['status']})")
    with st.form("edit"):
        c1, c2 = st.columns(2)
        status = c1.selectbox("Status", STATUSES, index=STATUSES.index(pick["status"]))
        phone = c2.text_input("Phone", pick["phone"] or "")
        email = c1.text_input("Email", pick["email"])
        state = c2.text_input("State", pick["state"], max_chars=2)
        product = st.selectbox("Product", products, index=products.index(pick["product_interest"])
                               if pick["product_interest"] in products else 0)
        notes = st.text_area("Notes", pick["notes"] or "")
        if st.form_submit_button("Save"):
            try:
                api.patch(f"/leads/{pick['id']}", dict(status=status, phone=phone or None, email=email,
                                                       state=state, product_interest=product, notes=notes or None))
                st.success("Saved.")
                st.rerun()
            except api.ApiError as e:
                st.error(str(e))
else:
    st.info("No leads match.")
