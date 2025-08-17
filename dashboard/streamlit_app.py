import os, requests, pandas as pd, streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Intelligent Task Assignment", layout="wide")
st.title("🧠 Intelligent Task Assignment Dashboard")

with st.sidebar:
    st.markdown("### Settings")
    api = st.text_input("API URL", API_URL)
    st.markdown("---")
    st.caption("Upload CSV with columns: estimated_hours, complexity, urgency, priority")
    file = st.file_uploader("Training data (.csv)", type=["csv"])
    if st.button("Train model", type="primary"):
        if file:
            files = {"file": (file.name, file.getvalue(), "text/csv")}
            r = requests.post(f"{api}/train", files=files, timeout=120)
            st.success(r.json())
        else:
            st.warning("Please upload a CSV first.")

st.subheader("Make a prediction")
col1, col2, col3, col4 = st.columns(4)
with col1: est = st.number_input("estimated_hours", min_value=0.0, value=4.0)
with col2: comp = st.slider("complexity", 1, 5, 3)
with col3: urg = st.slider("urgency", 1, 5, 3)
with col4:
    if st.button("Predict"):
        payload = {"estimated_hours": est, "complexity": comp, "urgency": urg}
        r = requests.post(f"{api}/predict", json=payload, timeout=30)
        res = r.json()
        st.metric("Predicted priority", res.get("priority"))
        st.json(res)

st.subheader("Iterative queries (browse tasks)")
with st.form("qform"):
    owner = st.text_input("owner (optional)")
    min_priority = st.selectbox("min_priority", [None,1,2,3,4,5])
    page = st.number_input("page", min_value=1, value=1, step=1)
    page_size = st.selectbox("page_size", [5,10,20,50,100], index=1)
    submitted = st.form_submit_button("Query")
if submitted:
    params = {"page": page, "page_size": page_size}
    if owner: params["owner"] = owner
    if min_priority is not None: params["min_priority"] = min_priority
    r = requests.get(f"{api}/tasks/query", params=params, timeout=30)
    data = r.json()
    if data:
        st.dataframe(pd.DataFrame(data))
    else:
        st.info("No results.")

st.subheader("Health & Monitoring")
cols = st.columns(3)
with cols[0]:
    try:
        r = requests.get(f"{api}/health", timeout=10)
        st.success(r.json())
    except Exception as e:
        st.error(f"Health check failed: {e}")
with cols[1]:
    st.caption("Prometheus metrics (raw)")
    try:
        r = requests.get(f"{api}/metrics", timeout=10)
        st.code(r.text[:1200] + ("..." if len(r.text) > 1200 else ""))
    except Exception as e:
        st.error(f"Metrics fetch failed: {e}")
with cols[2]:
    st.caption("Seed sample data (docker exec api python -m app.seed)")
    st.write("Use the command in README to seed.")        
