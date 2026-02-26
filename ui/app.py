"""
KAI — Kisan AI
Streamlit Web Interface
Run: streamlit run ui/app.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import tempfile
from pathlib import Path
from config.settings import SUPPORTED_CROPS, STATE_COORDINATES, SUPPORTED_LANGUAGES

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="KAI — Kisan AI",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #2d5016 0%, #4a7c2c 50%, #6aaa3a 100%);
        padding: 20px 30px;
        border-radius: 12px;
        margin-bottom: 24px;
        color: white;
    }
    .kai-logo { font-size: 2.8rem; font-weight: 800; letter-spacing: 2px; }
    .kai-tagline { font-size: 1rem; opacity: 0.85; margin-top: 4px; }
    .powered-by { font-size: 0.75rem; opacity: 0.7; margin-top: 8px; }
    .urgency-critical { background: #fee2e2; border-left: 4px solid #dc2626; padding: 12px; border-radius: 6px; }
    .urgency-high { background: #ffedd5; border-left: 4px solid #ea580c; padding: 12px; border-radius: 6px; }
    .urgency-moderate { background: #fef9c3; border-left: 4px solid #ca8a04; padding: 12px; border-radius: 6px; }
    .urgency-low { background: #dcfce7; border-left: 4px solid #16a34a; padding: 12px; border-radius: 6px; }
    .agent-badge {
        background: #e0f2fe;
        color: #0369a1;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 0.75rem;
        display: inline-block;
        margin: 2px;
    }
    .metric-card {
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        border-radius: 8px;
        padding: 16px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <div class="kai-logo">🌾 KAI</div>
    <div class="kai-tagline">Kisan AI — Har Kisan Ka AI Saathi</div>
    <div class="powered-by">Powered by Amazon Nova 2 Pro · Nova 2 Lite · Nova Sonic · Nova Multimodal Embeddings</div>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    
    location = st.selectbox(
        "📍 Your State",
        options=list(STATE_COORDINATES.keys()),
        index=0,
    )
    
    language = st.selectbox(
        "🗣️ Language",
        options=list(SUPPORTED_LANGUAGES.keys()),
        format_func=lambda x: SUPPORTED_LANGUAGES[x],
        index=0,
    )
    
    st.markdown("---")
    st.markdown("### 🤖 Nova Models in Use")
    for badge in [
        "Nova 2 Pro → Orchestrator",
        "Nova 2 Pro → Vision (Disease)",
        "Nova 2 Pro → Research (Treatment)",
        "Nova 2 Lite → Weather Advice",
        "Nova 2 Lite → Final Advisory",
        "Nova Sonic → Voice Output",
        "Nova Embeddings → KB Search",
    ]:
        st.markdown(f'<span class="agent-badge">{badge}</span>', unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("### 📞 Helplines")
    st.info("**Kisan Call Center**\n1800-180-1551\n(Free, 24x7, Hindi & regional languages)")
    st.info("**PM-Kisan Helpline**\n155261")

# ── Main Content ──────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["📸 Crop Analysis", "💬 Ask KAI", "📊 Disease Guide"])

# ── Tab 1: Image Analysis ─────────────────────────────────────────────────────
with tab1:
    st.markdown("### Upload a photo of your crop problem")
    st.caption("KAI will analyze it using Amazon Nova's multimodal AI vision")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "📷 Upload crop photo",
            type=["jpg", "jpeg", "png", "webp"],
            help="Take a close-up photo of the affected plant part (leaf, stem, fruit)"
        )
        
        farmer_context = st.text_area(
            "📝 Describe the problem (optional)",
            placeholder="e.g., 'Leaves turning yellow, started 3 days ago, bottom leaves first'",
            height=100,
        )
        
        analyze_btn = st.button("🔍 Analyze My Crop", type="primary", use_container_width=True)
    
    with col2:
        if uploaded_file:
            st.image(uploaded_file, caption="Your uploaded crop photo", use_container_width=True)
        else:
            st.markdown("""
            <div style="background:#f0fdf4; border:2px dashed #86efac; border-radius:12px; 
                        padding:40px; text-align:center; color:#166534;">
                <div style="font-size:3rem">📸</div>
                <div style="margin-top:10px; font-weight:600">Upload a crop photo</div>
                <div style="margin-top:6px; font-size:0.85rem; opacity:0.7">
                    Take a clear photo of the affected leaves, stems, or fruits
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    if analyze_btn and uploaded_file:
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp:
            tmp.write(uploaded_file.read())
            tmp_path = tmp.name
        
        progress_bar = st.progress(0, text="🌾 KAI is analyzing your crop...")
        status = st.empty()
        
        try:
            from agents.orchestrator import KAIOrchestrator
            
            status.info("🔍 Step 1/4: Analyzing crop image with Nova 2 Pro...")
            progress_bar.progress(10)
            
            kai = KAIOrchestrator()
            progress_bar.progress(25, text="📚 Step 2/4: Researching treatment protocols...")
            
            result = kai.analyze(
                image_path=tmp_path,
                query=farmer_context,
                location=location,
                language=language,
                verbose=False,
            )
            
            progress_bar.progress(100, text="✅ Analysis complete!")
            status.empty()
            progress_bar.empty()
            
            if result.error:
                st.error(f"❌ Analysis error: {result.error}")
            else:
                # Urgency banner
                urgency_class = f"urgency-{result.urgency.lower()}" if result.urgency else "urgency-moderate"
                urgency_emoji = {"CRITICAL": "🔴", "HIGH": "🟠", "MODERATE": "🟡", "LOW": "🟢"}.get(result.urgency, "🟡")
                st.markdown(f"""
                <div class="{urgency_class}">
                    <strong>{urgency_emoji} Urgency Level: {result.urgency}</strong>
                    — {result.disease_name or 'Issue detected'}
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown("---")
                
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    st.markdown(f'<div class="metric-card">🌿<br><strong>Crop</strong><br>{result.crop_name or "Detected"}</div>', unsafe_allow_html=True)
                with col_b:
                    st.markdown(f'<div class="metric-card">🦠<br><strong>Disease</strong><br>{result.disease_name or "See advice"}</div>', unsafe_allow_html=True)
                with col_c:
                    st.markdown(f'<div class="metric-card">⏱️<br><strong>Analysis Time</strong><br>{result.processing_time_seconds}s</div>', unsafe_allow_html=True)
                
                st.markdown("---")
                
                with st.expander("🔍 Detailed Diagnosis", expanded=True):
                    st.markdown(result.diagnosis_summary)
                
                with st.expander("💊 Treatment Protocol", expanded=True):
                    st.markdown(result.treatment_info)
                
                with st.expander("🌤️ Weather & Spray Timing", expanded=True):
                    st.markdown(result.weather_info)
                
                with st.expander("📋 KAI's Final Advice", expanded=True):
                    st.markdown(result.final_advice)
                    if result.voice_script:
                        st.markdown("**🔊 Voice Script (for Nova Sonic):**")
                        st.code(result.voice_script, language=None)
                
                st.markdown("**🤖 Agents Used:**")
                for agent in result.agents_used:
                    st.markdown(f'<span class="agent-badge">{agent}</span>', unsafe_allow_html=True)
        
        except Exception as e:
            progress_bar.empty()
            status.empty()
            st.error(f"❌ Error: {str(e)}")
            st.info("💡 Ensure AWS credentials are configured in .env file")
        finally:
            os.unlink(tmp_path)
    
    elif analyze_btn and not uploaded_file:
        st.warning("⚠️ Please upload a crop photo first")

# ── Tab 2: Text Query ─────────────────────────────────────────────────────────
with tab2:
    st.markdown("### 💬 Ask KAI anything about your crops")
    st.caption("No photo needed — just describe your problem in your own words")
    
    query_input = st.text_area(
        "What's the problem with your crop?",
        placeholder="e.g., 'Mere tomato ke patte peele ho rahe hain aur neeche gir rahe hain'\nor: 'My wheat leaves have orange powder on them'",
        height=120,
    )
    
    col1, col2 = st.columns([2, 1])
    with col1:
        ask_btn = st.button("🤖 Ask KAI", type="primary", use_container_width=True)
    with col2:
        st.caption("Response in: " + SUPPORTED_LANGUAGES.get(language, "English"))
    
    if ask_btn and query_input:
        with st.spinner("🌾 KAI is thinking..."):
            try:
                from agents.orchestrator import KAIOrchestrator
                kai = KAIOrchestrator()
                result = kai.analyze(
                    query=query_input,
                    location=location,
                    language=language,
                    verbose=False,
                )
                
                if result.error:
                    st.error(f"❌ {result.error}")
                else:
                    st.markdown("### 📋 KAI's Advice")
                    st.markdown(result.final_advice)
                    
                    with st.expander("🌤️ Weather & Spray Timing"):
                        st.markdown(result.weather_info)
                    
                    with st.expander("💊 Detailed Treatment Info"):
                        st.markdown(result.treatment_info)
            
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.info("💡 Ensure AWS credentials are configured in .env file")
    
    elif ask_btn:
        st.warning("⚠️ Please type your question first")

# ── Tab 3: Disease Guide ──────────────────────────────────────────────────────
with tab3:
    st.markdown("### 📊 Indian Crop Disease Quick Guide")
    st.caption("KAI's built-in knowledge base of common diseases affecting Indian farmers")
    
    import json
    kb_path = Path(__file__).parent.parent / "knowledge_base" / "crop_diseases.json"
    if kb_path.exists():
        with open(kb_path) as f:
            diseases = json.load(f)
        
        selected_crop = st.selectbox(
            "Filter by crop",
            ["All"] + list(set(d["crop"] for d in diseases)),
        )
        
        filtered = diseases if selected_crop == "All" else [d for d in diseases if d["crop"] == selected_crop]
        
        for disease in filtered:
            with st.expander(f"🦠 {disease['name']} — {disease['crop']}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**Symptoms:** {disease['symptoms']}")
                    st.markdown(f"**Season:** {disease['season']}")
                    st.markdown(f"**Favorable Conditions:** {disease['favorable_conditions']}")
                with col2:
                    st.markdown(f"**Chemical Treatment:** {disease['treatment']}")
                    st.markdown(f"**🌿 Organic Option:** {disease['organic_treatment']}")
                    st.markdown(f"**Cost/Acre:** ₹{disease['cost_per_acre_inr']}")
                st.markdown(f"**Prevention:** {disease['prevention']}")
                st.markdown(f"⚠️ **If untreated:** {disease['urgency_if_untreated']}")
    else:
        st.info("Knowledge base loading...")

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style="text-align:center; color:#6b7280; font-size:0.8rem; padding:10px">
    🌾 KAI — Kisan AI | Built for Amazon Nova Hackathon 2025<br>
    Powered by Amazon Nova 2 Pro · Nova 2 Lite · Nova Sonic · Nova Multimodal Embeddings<br>
    <strong>Kisan Call Center: 1800-180-1551 (Free, 24x7)</strong>
</div>
""", unsafe_allow_html=True)
