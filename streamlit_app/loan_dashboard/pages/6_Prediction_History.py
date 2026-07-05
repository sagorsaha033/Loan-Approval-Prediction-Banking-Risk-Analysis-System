import streamlit as st

from utils import styling, database

st.set_page_config(page_title="Prediction History", page_icon="🕒", layout="wide")
styling.inject_css()
database.init_db()

st.title("🕒 Prediction History")
st.caption("Every prediction made through the Loan Prediction page, stored in SQLite.")

history = database.get_all_predictions()

if history.empty:
    st.info("No predictions logged yet. Make a prediction on the Loan Prediction page to see it here.", icon="ℹ️")
    st.stop()

st.subheader(f"{len(history)} Predictions Logged")

# --- Filters ---
with st.expander("🔍 Search & Filter", expanded=True):
    f1, f2, f3 = st.columns(3)
    with f1:
        prediction_filter = st.multiselect(
            "Prediction", options=sorted(history["prediction"].unique()),
            default=sorted(history["prediction"].unique())
        )
    with f2:
        risk_filter = st.multiselect(
            "Risk Level", options=sorted(history["risk_level"].unique()),
            default=sorted(history["risk_level"].unique())
        )
    with f3:
        property_filter = st.multiselect(
            "Property Area", options=sorted(history["property_area"].unique()),
            default=sorted(history["property_area"].unique())
        )

    search_text = st.text_input("Search (matches any text field)", "")

filtered = history[
    history["prediction"].isin(prediction_filter)
    & history["risk_level"].isin(risk_filter)
    & history["property_area"].isin(property_filter)
]

if search_text:
    mask = filtered.astype(str).apply(lambda row: row.str.contains(search_text, case=False, na=False)).any(axis=1)
    filtered = filtered[mask]

st.dataframe(
    filtered.style.format({"probability": "{:.1%}"}),
    width="stretch",
    hide_index=True,
)

st.divider()

col_export, col_delete_one, col_delete_all = st.columns(3)

with col_export:
    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        "📥 Export Filtered Results to CSV",
        data=csv,
        file_name="prediction_history_export.csv",
        mime="text/csv",
        width="stretch",
    )

with col_delete_one:
    if len(filtered) > 0:
        record_to_delete = st.selectbox(
            "Select a record ID to delete", options=filtered["id"].tolist()
        )
        if st.button("🗑️ Delete Selected Record", width="stretch"):
            database.delete_prediction(int(record_to_delete))
            st.success(f"Deleted record #{record_to_delete}.")
            st.rerun()

with col_delete_all:
    st.write("")  # spacing alignment
    if st.button("⚠️ Clear All History", width="stretch"):
        st.session_state["confirm_clear_all"] = True

if st.session_state.get("confirm_clear_all"):
    st.warning("This will permanently delete **all** prediction history. Are you sure?")
    conf1, conf2 = st.columns(2)
    if conf1.button("Yes, delete everything", type="primary"):
        database.delete_all_predictions()
        st.session_state["confirm_clear_all"] = False
        st.success("All prediction history cleared.")
        st.rerun()
    if conf2.button("Cancel"):
        st.session_state["confirm_clear_all"] = False
        st.rerun()
