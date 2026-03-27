import streamlit as st
import joblib
import numpy as np
import os
from datetime import datetime

# Set page config
st.set_page_config(
    page_title="City Prioritization Dashboard",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Paths to ML models
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, 'ml_models')

# Cache model loading
@st.cache_resource
def load_models():
    try:
        priority_model = joblib.load(os.path.join(MODELS_DIR, 'priority_model.pkl'))
        resolution_model = joblib.load(os.path.join(MODELS_DIR, 'resolution_model.pkl'))
        
        le_category = joblib.load(os.path.join(MODELS_DIR, 'le_category.pkl'))
        le_area = joblib.load(os.path.join(MODELS_DIR, 'le_area.pkl'))
        le_severity = joblib.load(os.path.join(MODELS_DIR, 'le_severity.pkl'))
        le_priority = joblib.load(os.path.join(MODELS_DIR, 'le_priority.pkl'))
        
        return {
            'priority_model': priority_model,
            'resolution_model': resolution_model,
            'le_category': le_category,
            'le_area': le_area,
            'le_severity': le_severity,
            'le_priority': le_priority
        }
    except Exception as e:
        st.error(f"Error loading models: {e}")
        return None

def predict_complaint(models, category, area, severity, affected_people, month, day_of_week, is_weekend):
    try:
        # Encode
        category_encoded = models['le_category'].transform([category])[0]
        area_encoded = models['le_area'].transform([area])[0]
        severity_encoded = models['le_severity'].transform([severity])[0]
        
        priority_input = np.array([[category_encoded, area_encoded, severity_encoded, affected_people, month, day_of_week, is_weekend]])
        resolution_input = np.array([[category_encoded, area_encoded, severity_encoded, affected_people]])
        
        # Predict
        priority = models['priority_model'].predict(priority_input)[0]
        days = models['resolution_model'].predict(resolution_input)[0]
        
        # Decode
        priority = models['le_priority'].inverse_transform([priority])[0]
        priority = priority.capitalize()
        
        return priority, round(days, 2)
    except Exception as e:
        st.error(f"Prediction error: {e}")
        return None, None

# Load models
models = load_models()

# Main UI
st.title("🏙️ City Prioritization Dashboard")
st.markdown("### Access Real-Time Urban Intelligence")

if models is None:
    st.error("Failed to load ML models. Please check model files in ml_models directory.")
else:
    # Create tabs
    tab1, tab2 = st.tabs(["📊 Dashboard", "🔮 Predictions"])
    
    with tab1:
        st.markdown("---")
        st.subheader("System Status")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Status", "✅ Active", "Models Loaded")
        with col2:
            st.metric("Priority Model", "✓", "Ready")
        with col3:
            st.metric("Resolution Model", "✓", "Ready")
        with col4:
            current_time = datetime.now().strftime("%H:%M:%S")
            st.metric("Last Updated", current_time, "Just now")
        
        st.markdown("---")
        st.subheader("Available Models")
        st.info("""
        🤖 **Priority Prediction Model**: Determines complaint priority level
        
        ⏱️ **Resolution Model**: Estimates days needed for complaint resolution
        """)
    
    with tab2:
        st.subheader("Make a Prediction")
        
        col1, col2 = st.columns(2)
        
        with col1:
            category = st.selectbox("Complaint Category", models['le_category'].classes_)
            area = st.selectbox("Area/Zone", models['le_area'].classes_)
            severity = st.selectbox("Severity Level", models['le_severity'].classes_)
        
        with col2:
            affected_people = st.number_input("Affected People", min_value=1, max_value=10000, value=1)
            month = st.slider("Month", min_value=1, max_value=12, value=1)
            day_of_week = st.slider("Day of Week (0=Monday, 6=Sunday)", min_value=0, max_value=6, value=0)
            is_weekend = st.checkbox("Is Weekend?", value=False)
        
        # Prediction button
        if st.button("🔮 Predict", use_container_width=True):
            priority, resolution_days = predict_complaint(
                models, category, area, severity, affected_people, month, day_of_week, int(is_weekend)
            )
            
            if priority and resolution_days:
                st.success("✅ Prediction Complete!")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Predicted Priority", priority)
                
                with col2:
                    st.metric("Estimated Resolution Time", f"{resolution_days} days")
                
                # Additional info
                st.markdown("---")
                st.subheader("Prediction Details")
                st.write(f"""
                - **Category**: {category}
                - **Area**: {area}
                - **Severity**: {severity}
                - **Affected People**: {affected_people}
                - **Month**: {month}
                - **Day of Week**: {day_of_week}
                - **Weekend**: {'Yes' if is_weekend else 'No'}
                """)

st.markdown("---")
st.markdown("""
<div style="text-align: center; color: gray; font-size: 12px;">City Prioritization
 Command Center | Powered by Streamlit
</div>
""", unsafe_allow_html=True)
