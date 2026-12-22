import os
import requests
import streamlit as st
from datetime import date

API = os.getenv("API_BASE_URL", "http://localhost:8000")
st.set_page_config(page_title="Vehicle Claims AI Demo", page_icon="🚗", layout="wide")

def api_get(path):
    response = requests.get(f"{API}{path}", timeout=20)
    response.raise_for_status()
    return response.json()

def money(value, currency="USD"):
    return f"{currency} {value:,.2f}"

st.title("🚗 Vehicle Damage Assessment & Claims")
st.caption("Agentic AI workflow demo · Synthetic assessments · Human approval required")
st.warning("Demo environment: damage, policy and fraud outputs are simulated. They are not real claim decisions.")

with st.sidebar:
    st.subheader("Demo controls")
    st.write("Backend:", API)
    if st.button("Check API health"):
        try:
            st.success(api_get("/health"))
        except Exception as exc:
            st.error(str(exc))
    st.markdown("---")
    st.caption("Workflow: Intake → Evidence → Specialist agents → Adjuster review")

tab_new, tab_review, tab_history = st.tabs(["➕ New claim", "🧑‍💼 Adjuster review", "📋 Claims history"])

with tab_new:
    st.subheader("1. Claim intake")
    with st.form("claim_form"):
        c1, c2 = st.columns(2)
        with c1:
            claimant_name = st.text_input("Claimant name", "Alex Morgan")
            claimant_email = st.text_input("Email", "alex@example.com")
            vehicle_make = st.text_input("Vehicle make", "Toyota")
            vehicle_model = st.text_input("Vehicle model", "Camry")
            vehicle_year = st.number_input("Vehicle year", 1980, 2035, 2022)
        with c2:
            registration_number = st.text_input("Registration number", "DEMO-1234")
            policy_number = st.text_input("Policy number", "POL-DEMO-1001")
            incident_date = st.date_input("Incident date", date.today())
            incident_location = st.text_input("Incident location", "Demo Street, Example City")
        incident_description = st.text_area(
            "Incident description",
            "Low-speed front collision in city traffic. Front bumper and right headlamp appear damaged.",
            height=110
        )
        uploaded_files = st.file_uploader(
            "Upload vehicle photos (JPG, PNG, WEBP; max 10 MB each)",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True
        )
        submitted = st.form_submit_button("Create claim", type="primary")

    if submitted:
        try:
            image_paths = []
            if uploaded_files:
                upload_response = requests.post(
                    f"{API}/uploads",
                    files=[("files", (f.name, f.getvalue(), f.type)) for f in uploaded_files],
                    timeout=60
                )
                upload_response.raise_for_status()
                image_paths = upload_response.json()["image_paths"]

            payload = {
                "claimant_name": claimant_name,
                "claimant_email": claimant_email,
                "vehicle_make": vehicle_make,
                "vehicle_model": vehicle_model,
                "vehicle_year": int(vehicle_year),
                "registration_number": registration_number,
                "incident_date": incident_date.isoformat(),
                "incident_location": incident_location,
                "incident_description": incident_description,
                "policy_number": policy_number,
                "image_paths": image_paths
            }
            response = requests.post(f"{API}/claims", json=payload, timeout=30)
            response.raise_for_status()
            claim = response.json()
            st.session_state["active_claim_id"] = claim["id"]
            st.success(f"Claim created: {claim['id']}")
            st.info("Open the Adjuster review tab and run the assessment.")
        except Exception as exc:
            st.error(f"Could not create claim: {exc}")

    active_id = st.session_state.get("active_claim_id")
    if active_id:
        st.info(f"Current claim: **{active_id}**")

with tab_review:
    st.subheader("2. Run agentic assessment")
    claim_id = st.text_input("Claim ID", st.session_state.get("active_claim_id", ""))
    col_a, col_b = st.columns([1, 3])
    with col_a:
        run_button = st.button("Run assessment", type="primary", disabled=not claim_id)
    if run_button:
        try:
            with st.spinner("Running LangGraph specialist workflow..."):
                response = requests.post(f"{API}/claims/{claim_id}/assess", timeout=90)
                response.raise_for_status()
                st.session_state["review_record"] = response.json()
        except Exception as exc:
            st.error(f"Assessment failed: {exc}")

    if claim_id and st.button("Load claim"):
        try:
            st.session_state["review_record"] = api_get(f"/claims/{claim_id}")
        except Exception as exc:
            st.error(str(exc))

    record = st.session_state.get("review_record")
    if record and record.get("id") == claim_id:
        st.markdown(f"### {record['id']} · Status: `{record['status']}`")
        st.json(record["claim"])
        assessment = record.get("assessment")
        if assessment:
            damage = assessment["damage"]
            policy = assessment["policy"]
            fraud = assessment["fraud"]
            estimate = assessment["estimate"]
            decision = assessment["decision"]

            st.markdown("#### Specialist agent results")
            a1, a2 = st.columns(2)
            with a1:
                st.markdown("**Damage assessment**")
                st.metric("Findings", len(damage["findings"]))
                st.json(damage)
                st.markdown("**Policy review**")
                st.json(policy)
            with a2:
                st.markdown("**Fraud triage**")
                st.metric("Risk signal", fraud["risk_level"])
                st.json(fraud)
                st.markdown("**Workflow recommendation**")
                st.json(decision)

            st.markdown("#### Repair estimate")
            st.metric("Illustrative gross estimate", money(estimate["gross_estimate"], estimate["currency"]))
            st.metric("Illustrative net after demo deductible", money(estimate["illustrative_net"], estimate["currency"]))
            st.dataframe(estimate["line_items"], use_container_width=True)

            st.divider()
            st.markdown("#### 3. Human adjuster action")
            st.caption("This demo action records workflow review only. It does not authorize payment or reject a claim.")
            with st.form("human_review_form"):
                reviewer = st.text_input("Reviewer", "Demo Adjuster")
                decision_choice = st.selectbox(
                    "Review outcome",
                    ["APPROVE_FOR_NEXT_STAGE", "REQUEST_MORE_INFO", "ESCALATE"]
                )
                notes = st.text_area("Review notes", "Reviewed demo evidence and agent outputs.")
                review_submit = st.form_submit_button("Record review")
            if review_submit:
                try:
                    result = requests.post(
                        f"{API}/claims/{claim_id}/human-review",
                        json={"decision": decision_choice, "reviewer": reviewer, "notes": notes},
                        timeout=30
                    )
                    result.raise_for_status()
                    st.session_state["review_record"] = result.json()
                    st.success(f"Review recorded. New status: {result.json()['status']}")
                except Exception as exc:
                    st.error(str(exc))
        else:
            st.info("No assessment yet. Click Run assessment.")

with tab_history:
    st.subheader("Recent claims")
    if st.button("Refresh claims"):
        try:
            rows = api_get("/claims")
            if rows:
                st.dataframe([
                    {"Claim ID": x["id"], "Status": x["status"], "Created": x["created_at"],
                     "Claimant": x["claim"].get("claimant_name"),
                     "Vehicle": f"{x['claim'].get('vehicle_year')} {x['claim'].get('vehicle_make')} {x['claim'].get('vehicle_model')}"}
                    for x in rows
                ], use_container_width=True)
            else:
                st.info("No claims created yet.")
        except Exception as exc:
            st.error(str(exc))
