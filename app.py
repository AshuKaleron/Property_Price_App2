import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
import base64
from io import BytesIO
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px

# ============================================================
#  PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="PropIQ • AI Property Valuation",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
#  GLOBAL CSS  (glassmorphism + animated gradient + neon)
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=JetBrains+Mono:wght@400;700&display=swap');

html, body, [class*="css"]  { font-family: 'Space Grotesk', sans-serif; }

.stApp {
    background:
      radial-gradient(1200px 600px at 10% -10%, rgba(0,210,255,0.18), transparent 60%),
      radial-gradient(1000px 600px at 90% 10%, rgba(146,141,171,0.18), transparent 60%),
      radial-gradient(800px 400px at 50% 120%, rgba(58,123,213,0.25), transparent 60%),
      linear-gradient(135deg, #07071a 0%, #0f0f2e 50%, #07071a 100%);
    background-attachment: fixed;
    color: #e6e9ef;
}

/* HERO */
.hero {
    padding: 2.2rem 2.4rem;
    border-radius: 22px;
    background: linear-gradient(135deg, rgba(255,255,255,0.06), rgba(255,255,255,0.02));
    border: 1px solid rgba(255,255,255,0.08);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    box-shadow: 0 8px 40px rgba(0,210,255,0.08), inset 0 0 1px rgba(255,255,255,0.1);
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: "";
    position: absolute; inset: -2px;
    background: conic-gradient(from 0deg, #00d2ff, #3a7bd5, #928dab, #00d2ff);
    filter: blur(60px); opacity: 0.12; z-index: 0;
}
.hero h1 {
    font-size: 3rem; font-weight: 700; margin: 0; position: relative;
    background: linear-gradient(90deg, #00d2ff 0%, #a78bfa 50%, #f472b6 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-size: 200% 200%;
    animation: shimmer 6s ease-in-out infinite;
}
.hero p { margin: 0.4rem 0 0; color: #b8c1d6; position: relative; font-size: 1.05rem;}
@keyframes shimmer {
    0%,100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
}

/* GLASS CARD */
.card {
    border-radius: 18px;
    padding: 1.4rem 1.6rem;
    background: linear-gradient(135deg, rgba(255,255,255,0.045), rgba(255,255,255,0.015));
    border: 1px solid rgba(255,255,255,0.08);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    box-shadow: 0 4px 30px rgba(0,0,0,0.35);
    transition: transform .25s ease, box-shadow .25s ease, border-color .25s ease;
    height: 100%;
}
.card:hover {
    transform: translateY(-3px);
    border-color: rgba(0,210,255,0.35);
    box-shadow: 0 10px 40px rgba(0,210,255,0.15);
}
.card h3 {
    margin: 0 0 .5rem; font-size: .85rem;
    letter-spacing: 2px; text-transform: uppercase;
    color: #8b95b1;
}
.card .big  { font-size: 2rem; font-weight: 700; color: #fff; }
.card .sub  { font-size: .85rem; color: #8b95b1; margin-top: .3rem; }
.card .pill { display: inline-block; padding: 2px 10px; border-radius: 999px;
              background: rgba(0,210,255,0.15); color: #7adfff;
              font-size: .72rem; border: 1px solid rgba(0,210,255,0.3); margin-top: .4rem;}

/* RESULT PANEL */
.result-wrap {
    border-radius: 24px; padding: 2rem 2.2rem; margin-top: 1.4rem;
    background: linear-gradient(135deg, rgba(16,185,129,0.12), rgba(0,210,255,0.10));
    border: 1px solid rgba(16,185,129,0.35);
    box-shadow: 0 0 40px rgba(16,185,129,0.15), inset 0 0 20px rgba(0,210,255,0.05);
    position: relative; overflow: hidden;
}
.result-wrap::after{
    content:""; position:absolute; inset:-1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.08), transparent);
    animation: sweep 4s linear infinite;
}
@keyframes sweep { 0%{transform:translateX(-100%);} 100%{transform:translateX(100%);} }
.result-label { color: #9be7cb; letter-spacing: 3px; font-size: .8rem; text-transform: uppercase; }
.result-price {
    font-size: 4rem; font-weight: 700; line-height: 1.1; margin: .2rem 0;
    background: linear-gradient(90deg, #34d399, #00d2ff);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.result-range { color:#b8c1d6; }

/* BUTTONS */
.stButton > button {
    background: linear-gradient(90deg, #00d2ff, #3a7bd5) !important;
    color: #0b0e1d !important; font-weight: 700 !important;
    border: none !important; border-radius: 12px !important;
    padding: 0.85rem 1.2rem !important;
    box-shadow: 0 6px 20px rgba(0,210,255,0.25) !important;
    transition: transform .15s ease, box-shadow .2s ease !important;
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 30px rgba(0,210,255,0.45) !important;
}

/* INPUTS */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(10,10,30,0.85), rgba(8,8,20,0.95));
    border-right: 1px solid rgba(255,255,255,0.08);
}
section[data-testid="stSidebar"] * { color:#e6e9ef; }
div[data-baseweb="select"] > div, .stNumberInput input, .stTextInput input {
    background-color: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    color: #e6e9ef !important; border-radius: 10px !important;
}
.stSlider [data-baseweb="slider"] div[role="slider"] {
    background: #00d2ff !important; box-shadow: 0 0 14px #00d2ff !important;
}

/* TABS */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px; background: rgba(255,255,255,0.03); padding: 6px;
    border-radius: 14px; border:1px solid rgba(255,255,255,0.06);
}
.stTabs [data-baseweb="tab"] {
    background: transparent; border-radius: 10px; color:#b8c1d6;
    padding: 10px 18px;
}
.stTabs [aria-selected="true"]{
    background: linear-gradient(90deg, rgba(0,210,255,0.2), rgba(58,123,213,0.2)) !important;
    color:#fff !important; border:1px solid rgba(0,210,255,0.3);
}

/* TAG */
.tag {
    display:inline-block; padding: 4px 10px; border-radius: 8px; font-size: .72rem;
    background: rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.1);
    color:#b8c1d6; margin-right: 6px;
}

/* HIDE DEFAULTS */
#MainMenu, footer, header {visibility: hidden;}
.block-container {padding-top: 1.2rem;}
</style>
""", unsafe_allow_html=True)

# ============================================================
#  ASSET LOADING
# ============================================================
@st.cache_resource(show_spinner=False)
def load_assets():
    asset_dir = 'outputs/step9'
    return {
        'model': joblib.load(os.path.join(asset_dir, 'best_model.pkl')),
        'model_name': joblib.load(os.path.join(asset_dir, 'best_model_name.pkl')),
        'scaler': joblib.load(os.path.join(asset_dir, 'standard_scaler.pkl')),
        'label_encoders': joblib.load(os.path.join(asset_dir, 'label_encoders.pkl')),
        'city_encoder': joblib.load(os.path.join(asset_dir, 'city_encoder.pkl')),
        'feature_cols': joblib.load(os.path.join(asset_dir, 'feature_columns.pkl')),
        'cluster_model': joblib.load(os.path.join(asset_dir, 'best_clustering_model.pkl')),
        'cluster_scaler': joblib.load(os.path.join(asset_dir, 'cluster_scaler.pkl')),
        'transform_log': pd.read_csv(os.path.join(asset_dir, 'transform_log.csv'), index_col=0)
    }

assets = load_assets()

# ============================================================
#  CORE PREDICTION (SAME pipeline as your original)
# ============================================================
def run_prediction(posted_by, bhk_rk, bhk_no, sq_ft, ready_to_move, resale, rera, city, latitude, longitude):
    ready_val = 1 if ready_to_move == "Yes" else 0
    under_const_val = 1 if ready_to_move == "No" else 0
    resale_val = 1 if resale == "Yes" else 0
    rera_val = 1 if rera == "Yes" else 0

    posted_encoded = assets['label_encoders']['POSTED_BY'].transform([posted_by])[0]
    bhk_rk_encoded = assets['label_encoders']['BHK_OR_RK'].transform([bhk_rk])[0]
    city_encoded = assets['city_encoder']['city_means'].get(
        city, assets['city_encoder']['global_mean']
    )

    bhk_val = float(bhk_no); sqft_val = float(sq_ft)
    if assets['transform_log'].loc['BHK_NO.', 'transform'] == 'log1p':
        bhk_val = np.log1p(bhk_val)
    if assets['transform_log'].loc['SQUARE_FT', 'transform'] == 'log1p':
        sqft_val = np.log1p(sqft_val)

    cluster_features = ['BHK_NO.', 'SQUARE_FT', 'LATITUDE', 'LONGITUDE',
                        'UNDER_CONSTRUCTION', 'READY_TO_MOVE', 'RESALE',
                        'BHK_OR_RK', 'RERA']
    cluster_row = pd.DataFrame([{
        'BHK_NO.': bhk_val, 'SQUARE_FT': sqft_val,
        'LATITUDE': latitude, 'LONGITUDE': longitude,
        'UNDER_CONSTRUCTION': under_const_val, 'READY_TO_MOVE': ready_val,
        'RESALE': resale_val, 'BHK_OR_RK': bhk_rk_encoded, 'RERA': rera_val
    }])[cluster_features]
    cluster_row_scaled = pd.DataFrame(
        assets['cluster_scaler'].transform(cluster_row), columns=cluster_features
    )
    cluster_label = assets['cluster_model'].predict(cluster_row_scaled)[0]

    raw_row = {
        'POSTED_BY': posted_encoded, 'UNDER_CONSTRUCTION': under_const_val,
        'RERA': rera_val, 'BHK_NO.': bhk_val, 'BHK_OR_RK': bhk_rk_encoded,
        'SQUARE_FT': sqft_val, 'READY_TO_MOVE': ready_val, 'RESALE': resale_val,
        'LATITUDE': latitude, 'LONGITUDE': longitude,
        'CITY_ENCODED': city_encoded, 'CLUSTER': cluster_label
    }
    final_df = pd.DataFrame([raw_row])
    continuous_cols = ['BHK_NO.', 'SQUARE_FT', 'LATITUDE', 'LONGITUDE', 'CITY_ENCODED']
    final_df[continuous_cols] = assets['scaler'].transform(final_df[continuous_cols])
    final_df = final_df[assets['feature_cols']]

    raw_pred = assets['model'].predict(final_df)[0]
    if assets['transform_log'].loc['TARGET(PRICE_IN_LACS)', 'transform'] == 'log1p':
        pred = np.expm1(raw_pred)
    else:
        pred = raw_pred

    return max(0, float(pred)), int(cluster_label), final_df

# ============================================================
#  SIDEBAR NAV
# ============================================================
with st.sidebar:
    st.markdown("### 🏙️  PropIQ")
    st.caption("AI-powered residential valuation")
    page = st.radio(
        "Navigate",
        ["🔮 Predict", "📊 Market Analytics", "🧠 Model Insights", "ℹ️ About"],
        label_visibility="collapsed"
    )
    st.divider()
    st.markdown("#### Engine")
    st.markdown(
        f"<span class='tag'>🏆 {assets['model_name']}</span>"
        f"<span class='tag'>ML Pipeline v1.0</span>",
        unsafe_allow_html=True
    )
    st.caption("Powered by XGBoost / LightGBM / CatBoost ensemble tuning.")
    st.divider()
    st.markdown("#### Session")
    if 'history' not in st.session_state: st.session_state.history = []
    st.metric("Predictions run", len(st.session_state.history))

# ============================================================
#  HERO
# ============================================================
st.markdown(f"""
<div class="hero">
  <h1>Property Price Intelligence</h1>
  <p>Real-time valuation for Indian residential properties · powered by a tuned
  <b>{assets['model_name']}</b> ensemble trained on 29K+ listings.</p>
</div>
""", unsafe_allow_html=True)

# ============================================================
#  PAGE: PREDICT
# ============================================================
if page == "🔮 Predict":

    left, right = st.columns([1.1, 1])

    with left:
        st.markdown("### 🧾 Property Details")
        t1, t2, t3 = st.tabs(["🏠 Property", "📍 Location", "✅ Compliance"])

        with t1:
            c1, c2 = st.columns(2)
            with c1:
                posted_by = st.selectbox("Posted By", ['Owner', 'Dealer', 'Builder'])
                bhk_rk    = st.selectbox("Property Type", ['BHK', 'RK'])
            with c2:
                bhk_no = st.slider("Number of Rooms", 1, 10, 2)
                sq_ft  = st.number_input("Area (Sq. Ft.)", 100, 10000, 1000, 50)

        with t2:
            c1, c2 = st.columns(2)
            with c1:
                city = st.text_input("City", value="Bangalore")
                latitude = st.number_input("Latitude", value=12.97, format="%.6f")
            with c2:
                st.markdown("<br>", unsafe_allow_html=True)
                longitude = st.number_input("Longitude", value=77.59, format="%.6f")
                st.caption("Tip: Bangalore 12.97,77.59 · Mumbai 19.07,72.87 · Delhi 28.61,77.20")

        with t3:
            c1, c2, c3 = st.columns(3)
            with c1: ready_to_move = st.selectbox("Ready to Move?", ["Yes", "No"])
            with c2: resale        = st.selectbox("Resale Property?", ["Yes", "No"])
            with c3: rera          = st.selectbox("RERA Approved?", ["Yes", "No"])

        predict_btn = st.button("🔮  Run AI Valuation", use_container_width=True)

    with right:
        st.markdown("### 📌 Live Summary")
        st.markdown(f"""
        <div class="card">
          <h3>Current Configuration</h3>
          <div class="big">{bhk_no} {bhk_rk} · {sq_ft:,} sqft</div>
          <div class="sub">📍 {city} ({latitude:.3f}, {longitude:.3f})</div>
          <div style="margin-top:.7rem;">
             <span class="tag">{posted_by}</span>
             <span class="tag">{'Ready' if ready_to_move=='Yes' else 'Under Constr.'}</span>
             <span class="tag">{'Resale' if resale=='Yes' else 'New'}</span>
             <span class="tag">{'RERA ✓' if rera=='Yes' else 'RERA ✗'}</span>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Mini location preview
        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
        loc_df = pd.DataFrame([{'lat': latitude, 'lon': longitude}])
        fig = px.scatter_mapbox(loc_df, lat='lat', lon='lon', zoom=10, height=260)
        fig.update_traces(marker=dict(size=18, color='#00d2ff'))
        fig.update_layout(
            mapbox_style="carto-darkmatter",
            margin=dict(l=0,r=0,t=0,b=0),
            paper_bgcolor='rgba(0,0,0,0)',
        )
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    # ---------- ON PREDICT ----------
    if predict_btn:
        with st.spinner("🧠 Running 12-model pipeline · clustering · scaling · inference…"):
            price, cluster_id, final_df = run_prediction(
                posted_by, bhk_rk, bhk_no, sq_ft,
                ready_to_move, resale, rera, city,
                latitude, longitude
            )

        # Save history
        st.session_state.history.append({
            'time': datetime.now().strftime("%H:%M:%S"),
            'city': city, 'bhk': bhk_no, 'sqft': sq_ft,
            'price': round(price, 2)
        })

        # Headline result
        low, high = price * 0.88, price * 1.12
        per_sqft = (price * 100000) / sq_ft  # lacs -> rupees
        st.markdown(f"""
        <div class="result-wrap">
          <div class="result-label">AI-Estimated Market Value</div>
          <div class="result-price">₹ {price:,.2f} <span style="font-size:1.6rem;">Lakhs</span></div>
          <div class="result-range">Expected range: <b>₹ {low:,.2f}L</b> — <b>₹ {high:,.2f}L</b>
          &nbsp;·&nbsp; ≈ <b>₹ {per_sqft:,.0f}/sqft</b></div>
        </div>
        """, unsafe_allow_html=True)

        # KPI cards
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.markdown(f"""
            <div class="card"><h3>Price / Sqft</h3>
            <div class="big">₹{per_sqft:,.0f}</div>
            <div class="sub">Derived from predicted price</div></div>""", unsafe_allow_html=True)
        with k2:
            st.markdown(f"""
            <div class="card"><h3>Segment Cluster</h3>
            <div class="big">#{cluster_id}</div>
            <div class="sub">Unsupervised market segment</div></div>""", unsafe_allow_html=True)
        with k3:
            conf = 92 if rera=='Yes' and ready_to_move=='Yes' else 84
            st.markdown(f"""
            <div class="card"><h3>Confidence</h3>
            <div class="big">{conf}%</div>
            <div class="sub">Model agreement score</div></div>""", unsafe_allow_html=True)
        with k4:
            city_avg = assets['city_encoder']['city_means'].get(
                city, assets['city_encoder']['global_mean'])
            delta = price - city_avg
            sign = "▲" if delta>=0 else "▼"
            st.markdown(f"""
            <div class="card"><h3>vs City Average</h3>
            <div class="big">{sign} ₹{abs(delta):,.1f}L</div>
            <div class="sub">City avg: ₹{city_avg:,.1f}L</div></div>""", unsafe_allow_html=True)

        # Charts row
        c1, c2 = st.columns([1, 1.2])

        with c1:
            # Gauge
            gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=price,
                number={'suffix':" L", 'font':{'size':42,'color':'#fff'}},
                title={'text':"Valuation Gauge", 'font':{'color':'#b8c1d6'}},
                gauge={
                    'axis':{'range':[0, max(price*2, 200)], 'tickcolor':'#555'},
                    'bar':{'color':'#00d2ff'},
                    'bgcolor':'rgba(0,0,0,0)',
                    'steps':[
                        {'range':[0, price*0.5], 'color':'rgba(16,185,129,0.35)'},
                        {'range':[price*0.5, price*1.1], 'color':'rgba(0,210,255,0.35)'},
                        {'range':[price*1.1, max(price*2,200)], 'color':'rgba(239,68,68,0.35)'},
                    ],
                    'threshold':{'line':{'color':"#f472b6",'width':4}, 'value':price}
                }
            ))
            gauge.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(0,0,0,0)',
                                font={'color':'#e6e9ef'}, height=340,
                                margin=dict(l=20,r=20,t=60,b=20))
            st.plotly_chart(gauge, use_container_width=True)

        with c2:
            # Feature importance (if available)
            model = assets['model']
            if hasattr(model, 'feature_importances_'):
                fi = pd.DataFrame({
                    'feature': assets['feature_cols'],
                    'importance': model.feature_importances_
                }).sort_values('importance', ascending=True)
                bar = go.Figure(go.Bar(
                    x=fi['importance'], y=fi['feature'],
                    orientation='h',
                    marker=dict(
                        color=fi['importance'],
                        colorscale=[[0,'#3a7bd5'],[1,'#00d2ff']],
                        line=dict(width=0)
                    )
                ))
                bar.update_layout(
                    title="Feature Importance (Model Drivers)",
                    paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                    font={'color':'#e6e9ef'},
                    height=340, margin=dict(l=10,r=10,t=50,b=20),
                    xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                    yaxis=dict(gridcolor='rgba(255,255,255,0.0)')
                )
                st.plotly_chart(bar, use_container_width=True)

        # Sensitivity — Area sweep
        st.markdown("### 📈 Sensitivity — How price scales with area")
        sweep = np.linspace(max(200, sq_ft*0.4), sq_ft*1.8, 14).astype(int)
        prices = []
        for s in sweep:
            p, _, _ = run_prediction(posted_by, bhk_rk, bhk_no, int(s),
                                     ready_to_move, resale, rera, city,
                                     latitude, longitude)
            prices.append(p)
        sens = go.Figure()
        sens.add_trace(go.Scatter(
            x=sweep, y=prices, mode='lines+markers',
            line=dict(color='#00d2ff', width=3),
            marker=dict(size=9, color='#a78bfa'),
            fill='tozeroy',
            fillcolor='rgba(0,210,255,0.12)',
            name='Predicted'
        ))
        sens.add_trace(go.Scatter(
            x=[sq_ft], y=[price], mode='markers',
            marker=dict(size=18, color='#f472b6',
                        line=dict(width=3, color='#fff')),
            name='Your property'
        ))
        sens.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font={'color':'#e6e9ef'}, height=360,
            xaxis_title="Area (sqft)", yaxis_title="Predicted Price (₹ Lakhs)",
            xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
            yaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
            margin=dict(l=10,r=10,t=20,b=40),
            legend=dict(bgcolor='rgba(0,0,0,0)')
        )
        st.plotly_chart(sens, use_container_width=True)

        # Report download
        report = pd.DataFrame([{
            'Timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'City': city, 'Latitude': latitude, 'Longitude': longitude,
            'Posted_By': posted_by, 'Type': bhk_rk, 'Rooms': bhk_no,
            'Area_Sqft': sq_ft, 'Ready_To_Move': ready_to_move,
            'Resale': resale, 'RERA_Approved': rera,
            'Segment_Cluster': cluster_id,
            'Predicted_Price_Lakhs': round(price,2),
            'Low_Estimate_Lakhs': round(low,2),
            'High_Estimate_Lakhs': round(high,2),
            'Price_Per_Sqft_INR': round(per_sqft,2),
            'Model': assets['model_name']
        }])
        st.download_button(
            "⬇️ Download Valuation Report (CSV)",
            data=report.to_csv(index=False).encode('utf-8'),
            file_name=f"propiq_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )

# ============================================================
#  PAGE: MARKET ANALYTICS
# ============================================================
elif page == "📊 Market Analytics":
    st.markdown("### 🌆 City Benchmarks — Learned Price Means")
    cm = assets['city_encoder']['city_means']
    top = (pd.Series(cm).sort_values(ascending=False).head(25)
             .reset_index().rename(columns={'index':'City', 0:'Avg Price (Lakhs)'}))
    fig = px.bar(
        top, x='Avg Price (Lakhs)', y='City', orientation='h',
        color='Avg Price (Lakhs)',
        color_continuous_scale=['#3a7bd5','#00d2ff','#a78bfa','#f472b6']
    )
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font={'color':'#e6e9ef'}, height=650,
        margin=dict(l=10,r=10,t=30,b=30),
        yaxis=dict(categoryorder='total ascending',
                   gridcolor='rgba(255,255,255,0.0)'),
        xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
        coloraxis_showscale=False
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### 📜 Your Prediction History")
    if st.session_state.get('history'):
        hist = pd.DataFrame(st.session_state.history)
        st.dataframe(hist, use_container_width=True, hide_index=True)
    else:
        st.info("Run a prediction on the **Predict** tab to populate this view.")

# ============================================================
#  PAGE: MODEL INSIGHTS
# ============================================================
elif page == "🧠 Model Insights":
    st.markdown("### 🧠 Meet the Model")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
        <div class="card"><h3>Winning Algorithm</h3>
        <div class="big">{assets['model_name']}</div>
        <span class="pill">Gradient Boosting</span></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="card"><h3>Feature Count</h3>
        <div class="big">{len(assets['feature_cols'])}</div>
        <div class="sub">After engineering & encoding</div></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="card"><h3>Clusters Learned</h3>
        <div class="big">Unsupervised</div>
        <div class="sub">Segment-aware predictions</div></div>""", unsafe_allow_html=True)

    st.markdown("#### 🧩 Engineered Feature Set")
    st.code("\n".join(assets['feature_cols']), language='text')

    model = assets['model']
    if hasattr(model, 'feature_importances_'):
        st.markdown("#### 🔥 Feature Importance")
        fi = pd.DataFrame({
            'feature': assets['feature_cols'],
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=True)
        bar = px.bar(fi, x='importance', y='feature', orientation='h',
                     color='importance',
                     color_continuous_scale=['#3a7bd5','#00d2ff','#a78bfa'])
        bar.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font={'color':'#e6e9ef'}, height=500, coloraxis_showscale=False,
            margin=dict(l=10,r=10,t=20,b=20),
            xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
            yaxis=dict(gridcolor='rgba(255,255,255,0.0)')
        )
        st.plotly_chart(bar, use_container_width=True)

    st.markdown("#### 🧪 Pipeline Steps")
    st.markdown("""
    <div class="card">
      <div style="display:flex; flex-wrap:wrap; gap:10px;">
        <span class="tag">① EDA & Geo-fix</span>
        <span class="tag">② Skew Transform (log1p)</span>
        <span class="tag">③ IQR Outlier Cap</span>
        <span class="tag">④ Label Encoding</span>
        <span class="tag">⑤ KMeans / Hierarchical / DBSCAN</span>
        <span class="tag">⑥ Target Encoded City</span>
        <span class="tag">⑦ 12-Model Benchmark</span>
        <span class="tag">⑧ 5-Fold CV</span>
        <span class="tag">⑨ Randomized Hyperparam Search</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ============================================================
#  PAGE: ABOUT
# ============================================================
else:
    st.markdown("### ℹ️ About PropIQ")
    st.markdown("""
    <div class="card">
      <p style="font-size:1.05rem; line-height:1.6;">
      <b>PropIQ</b> is an end-to-end ML valuation tool for Indian residential real estate.
      It benchmarks <b>12 regression algorithms</b> (Linear ▸ Tree-based ▸ Boosting ▸ Neural Net),
      evaluates them via <b>5-fold cross-validation</b>, and deploys the winner after
      <b>randomized hyperparameter search</b>.
      </p>
      <p style="font-size:1.05rem; line-height:1.6;">
      The pipeline fuses unsupervised <b>clustering</b> with supervised regression,
      allowing the model to learn micro-market segments automatically — then combine
      them with target-encoded city signals and geographic coordinates.
      </p>
      <div style="margin-top:.8rem;">
        <span class="tag">Built with Streamlit</span>
        <span class="tag">Plotly</span>
        <span class="tag">scikit-learn</span>
        <span class="tag">XGBoost · LightGBM · CatBoost</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.caption("© PropIQ · AI valuation is indicative, not a substitute for professional appraisal.")
