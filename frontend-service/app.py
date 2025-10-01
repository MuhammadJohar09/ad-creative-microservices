import streamlit as st
import requests
import base64
import io
from PIL import Image

st.set_page_config(page_title="Ad Creative Analyzer", layout="wide")

st.title("🎯 Ad Creative Performance Predictor")
st.markdown("### AI-Powered CTR Prediction & Optimization Recommendations")

# Service URLs
ANALYSIS_SERVICE_URL = "http://analysis-service:8000"
COPY_SERVICE_URL = "http://copy-service:8001"
ML_SERVICE_URL = "http://ml-service:8003"

def check_service_health():
    status = {}
    try:
        response = requests.get(f"{ANALYSIS_SERVICE_URL}/health", timeout=5)
        status['analysis'] = response.status_code == 200
    except:
        status['analysis'] = False
    
    try:
        response = requests.get(f"{COPY_SERVICE_URL}/health", timeout=5)
        status['copy'] = response.status_code == 200
    except:
        status['copy'] = False
        
    try:
        response = requests.get(f"{ML_SERVICE_URL}/health", timeout=5)
        status['ml'] = response.status_code == 200
    except:
        status['ml'] = False
        
    return status

# Sidebar
st.sidebar.title("🔧 Microservices Status")
health_status = check_service_health()

if health_status['analysis']:
    st.sidebar.success("✅ Analysis Service")
else:
    st.sidebar.error("❌ Analysis Service")

if health_status['copy']:
    st.sidebar.success("✅ Copy Service")
else:
    st.sidebar.error("❌ Copy Service")

if health_status['ml']:
    st.sidebar.success("✅ ML Prediction Service")
else:
    st.sidebar.error("❌ ML Prediction Service")

# Main Tabs
tab1, tab2, tab3 = st.tabs(["📈 CTR Prediction", "🖼️ Creative Analysis", "📝 Copy Generation"])

with tab1:
    st.header("Click-Through Rate (CTR) Prediction")
    st.write("Upload your ad creative and get AI-powered CTR prediction with optimization tips")
    
    uploaded_file = st.file_uploader("Upload Ad Creative Image", type=['png', 'jpg', 'jpeg'])
    caption = st.text_area("Ad Caption/Text", placeholder="Enter your ad text here...", help="The text that will appear with your ad")
    
    if uploaded_file is not None and st.button("🚀 Predict CTR Performance", type="primary"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.image(uploaded_file, caption="Your Ad Creative", use_column_width=True)
        
        with col2:
            with st.spinner("Analyzing with AI..."):
                try:
                    # Convert image to base64
                    image_bytes = uploaded_file.getvalue()
                    image_b64 = base64.b64encode(image_bytes).decode('utf-8')
                    
                    # Call ML service for prediction
                    response = requests.post(
                        f"{ML_SERVICE_URL}/predict-ctr",
                        json={
                            "image_data": image_b64,
                            "caption": caption
                        },
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        prediction = response.json()
                        
                        # Display prediction
                        if prediction['ctr_prediction'] == "High":
                            st.success(f"🎯 **Predicted CTR: {prediction['ctr_prediction']}**")
                            st.metric("Confidence", f"{prediction['confidence']:.0%}")
                        elif prediction['ctr_prediction'] == "Medium":
                            st.warning(f"📊 **Predicted CTR: {prediction['ctr_prediction']}**")
                            st.metric("Confidence", f"{prediction['confidence']:.0%}")
                        else:
                            st.error(f"📉 **Predicted CTR: {prediction['ctr_prediction']}**")
                            st.metric("Confidence", f"{prediction['confidence']:.0%}")
                        
                        # Show feature analysis
                        st.subheader("🔍 Feature Analysis")
                        features = prediction['features']
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.metric("Brightness", f"{features['brightness']:.1f}")
                            st.metric("Contrast", f"{features['contrast']:.1f}")
                        
                        with col2:
                            st.metric("Sentiment", f"{features.get('sentiment_score', 0):.2f}")
                            st.metric("Caption Length", features['caption_length'])
                        
                        with col3:
                            st.metric("Has CTA", "✅" if features.get('contains_cta', 0) else "❌")
                        
                        # Show recommendations
                        st.subheader("💡 Optimization Recommendations")
                        for i, recommendation in enumerate(prediction['recommendations'], 1):
                            st.info(f"{i}. {recommendation}")
                    
                    else:
                        st.error("Prediction failed. Please try again.")
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")

with tab2:
    st.header("Creative Analysis")
    st.write("Upload an image for detailed creative analysis")
    
    uploaded_file_analysis = st.file_uploader("Upload Image for Analysis", type=['png', 'jpg', 'jpeg'], key="analysis")
    
    if uploaded_file_analysis is not None and st.button("Analyze Creative", key="analyze_btn"):
        with st.spinner("Analyzing creative..."):
            try:
                # Convert image to base64
                image_bytes = uploaded_file_analysis.getvalue()
                image_b64 = base64.b64encode(image_bytes).decode('utf-8')
                
                # Call analysis service
                response = requests.post(
                    f"{ANALYSIS_SERVICE_URL}/analyze",
                    json={"image_data": image_b64, "analysis_type": "full"},
                    timeout=30
                )
                
                if response.status_code == 200:
                    analysis = response.json()
                    st.success("✅ Analysis Complete!")
                    
                    # Display results
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.image(uploaded_file_analysis, caption="Uploaded Creative", use_column_width=True)
                        
                    with col2:
                        st.subheader("Analysis Results")
                        st.metric("Brightness Score", f"{analysis['brightness_score']:.2f}")
                        
                        st.write("**Detected Elements:**")
                        for element in analysis['elements']:
                            st.write(f"- {element}")
                        
                        st.write("**Best Practices:**")
                        practices = analysis['best_practices']
                        for practice, status in practices.items():
                            if status:
                                st.success(f"✓ {practice.replace('_', ' ').title()}")
                            else:
                                st.error(f"✗ {practice.replace('_', ' ').title()}")
                
                else:
                    st.error("Analysis failed")
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")

with tab3:
    st.header("AI-Powered Ad Copy Generation")
    
    product_desc = st.text_input("Product/Service Description", placeholder="e.g., A new productivity app for remote teams")
    tone = st.selectbox("Tone of Voice", ["professional", "friendly", "urgent", "funny"])
    platform = st.selectbox("Platform", ["facebook", "instagram", "google", "linkedin"])
    variations = st.slider("Number of Variations", 1, 5, 3)
    
    if st.button("Generate Ad Copy") and product_desc:
        with st.spinner("Generating creative copy..."):
            try:
                response = requests.post(
                    f"{COPY_SERVICE_URL}/generate-copy",
                    json={
                        "product_description": product_desc,
                        "tone": tone,
                        "platform": platform,
                        "variations_count": variations
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    copy_data = response.json()
                    st.success("✅ Copy generated successfully!")
                    
                    for i in range(variations):
                        with st.expander(f"Variation #{i+1}", expanded=i==0):
                            st.write(f"**Headline:** {copy_data['headlines'][i]}")
                            st.write(f"**Description:** {copy_data['descriptions'][i]}")
                            st.write(f"**Call-to-Action:** {copy_data['ctas'][i]}")
                            st.markdown("---")
                
                else:
                    st.error("Copy generation failed")
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")

st.sidebar.markdown("---")
st.sidebar.info("""
**AI-Powered Ad Analytics**
- CTR Prediction
- Feature Analysis  
- Optimization Tips
- Microservices Architecture
""")