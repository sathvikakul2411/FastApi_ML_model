import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/predict"

st.set_page_config(
    page_title="Insurance Premium Predictor",
    page_icon="💠",
    layout="centered",
)

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(ellipse at 12% 8%, rgba(14, 165, 233, 0.20), transparent 34%),
            radial-gradient(ellipse at 90% 92%, rgba(139, 92, 246, 0.20), transparent 38%),
            #080f1d;
        color: #e2e8f0;
        font-family: Inter, ui-sans-serif, system-ui, sans-serif;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 900px;
        margin-top: 2rem;
        padding: 2.5rem 3rem 3rem;
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 24px;
        background: rgba(15, 23, 42, 0.88);
        box-shadow: 0 24px 70px rgba(0, 0, 0, 0.35);
    }

    h1 {
        color: #f8fafc;
        letter-spacing: -0.035em;
        font-size: 2.5rem;
    }

    [data-testid="stWidgetLabel"] p {
        color: #cbd5e1;
        font-weight: 600;
    }

    .stNumberInput input,
    .stTextInput input {
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
        background: #111c2f !important;
        color: #f1f5f9 !important;
    }

    .stSelectbox [data-baseweb="select"] > div {
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
        background: #111c2f !important;
        color: #f1f5f9 !important;
    }

    .stSelectbox [data-baseweb="select"] * {
        color: #f1f5f9 !important;
    }

    .stButton > button {
        min-height: 3rem;
        border: 0;
        border-radius: 10px;
        background: linear-gradient(100deg, #0284c7, #7c3aed);
        color: white;
        font-weight: 700;
        transition: filter 150ms ease, transform 150ms ease;
    }

    .stButton > button:hover {
        filter: brightness(1.12);
        transform: translateY(-1px);
        color: white;
    }

    @media (max-width: 640px) {
        [data-testid="stMainBlockContainer"] {
            margin-top: 0.5rem;
            padding: 1.5rem 1rem 2rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Insurance Premium Category Predictor")
st.markdown("Enter your details below:")

# Input fields
age = st.number_input("Age", min_value=1, max_value=119, value=30)
weight = st.number_input("Weight (kg)", min_value=1.0, value=65.0)
height = st.number_input("Height (m)", min_value=0.5, max_value=2.5, value=1.7)
income_lpa = st.number_input("Annual Income (LPA)", min_value=0.1, value=10.0)
smoker = st.selectbox("Are you a smoker?", options=[True, False])
city = st.text_input("City", value="Mumbai")
occupation = st.selectbox(
    "Occupation",
    ['retired', 'freelancer', 'student', 'government_job', 'business_owner', 'unemployed', 'private_job']
)

if st.button("Predict Premium Category"):
    input_data = {
        "age": age,
        "weight": weight,
        "height": height,
        "income_lpa": income_lpa,
        "smoker": smoker,
        "city": city,
        "occupation": occupation
    }

    try:
        response = requests.post(API_URL, json=input_data, timeout=30)
        response.raise_for_status()
        result = response.json()
        st.success(
            f"Predicted Insurance Premium Category: **{result['predicted_category']}**"
        )

    except requests.exceptions.ConnectionError:
        st.error("❌ Could not connect to the FastAPI server. Make sure it's running.")
    except requests.exceptions.InvalidURL as exc:
        st.error(f"Invalid FastAPI URL: {exc}")
    except requests.exceptions.HTTPError as exc:
        st.error(f"FastAPI request failed: {exc}")
        if exc.response is not None:
            st.write(exc.response.text)
    except (KeyError, ValueError) as exc:
        st.error(f"Unexpected response from the FastAPI server: {exc}")
