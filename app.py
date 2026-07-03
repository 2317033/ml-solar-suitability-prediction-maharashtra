import streamlit as st
import pandas as pd
import plotly.express as px
import nbformat
from datetime import datetime
from PIL import Image
import json
from streamlit_lottie import st_lottie

# --- Page Config ---
st.set_page_config(page_title="Solar Energy Analysis", page_icon="🌞", layout="wide")

st.markdown(
    """
    <h1 style="text-align: center;animation: colorchange 3s infinite alternate ease-in-out;">
        Solar Suitability Evaluation System
    </h1>
    <h2 style="text-align: center;">Discover Maharashtra's Solar Hotspots!</h2>

    <style>
    @keyframes colorchange {
    0% { color: darkgreen; }
    50% { color: darkblue; }
    100% { color: darkorange; }
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Load Lottie Animation
@st.cache_data
def load_lottie(filepath):
    with open(filepath, "r") as f:
        return json.load(f)

solar_animation = load_lottie("solar_sun.json")  

# Display Lottie Animation
st_lottie(solar_animation, speed=1, height=300, key="solar") 

st.markdown("""
### Welcome to your solar exploration journey!
This interactive dashboard helps you:
- 🏆 View the top 10 locations with highest solar potential
- 🗺️ Explore district-wise solar potential 
- 📊 Compare different talukas using detailed analytics
- 💰 Calculate solar installation feasibility
""")

# --- Load and Process Notebook Data ---
@st.cache_data  # Caching for better performance
def load_notebook():
    try:
        with open("solarinstallation.ipynb", 'r', encoding='utf-8') as f:
            return nbformat.read(f, as_version=4)
    except Exception as e:
        st.error(f"🚫 Oops! Couldn't access the data: {str(e)}")
        return None

def extract_top_talukas(nb):
    top_talukas_data = None
    all_talukas_data = None
    
    for cell in nb.cells:
        if cell.cell_type == 'code':
            try:
                exec(cell.source, globals())
                
                for var_name, var_value in globals().items():
                    if isinstance(var_value, pd.DataFrame):
                        if 'Taluka' in var_value.columns and 'Suitability (%)' in var_value.columns:
                            top_talukas_data = var_value.nlargest(10, 'Suitability (%)')
                            all_talukas_data = var_value
                            break
                            
            except Exception as e:
                continue
    
    return top_talukas_data, all_talukas_data

# --- Solar Energy Report Section ---
st.header("📊 Solar Energy Production & Benefits")
st.markdown("""
- **Current Solar Power Generation in Maharashtra:** 5,000+ MW  
- **Projected Growth:** 15% annually  
- **Benefits:** Cost savings, low maintenance, and clean energy!
""")

# Growth Graph
solar_data = pd.DataFrame({
    "Year": [2020, 2021, 2022, 2023, 2024],
    "Energy (MW)": [3000, 3500, 4200, 5000, 5800]
})

growth_fig = px.line(solar_data, x="Year", y="Energy (MW)", markers=True, title="Solar Energy Growth in Maharashtra")
st.plotly_chart(growth_fig)

# --- Main App ---
with st.spinner("🌞 Crunching the solar data..."):
    nb = load_notebook()
    if nb:
        top_talukas, all_talukas = extract_top_talukas(nb)
        
        if top_talukas is not None:
            # Display table with enhanced styling
            st.header("📊 Top 10 Solar Potential Locations")
            st.markdown("These locations show high potential for solar energy harvesting!")
            styled_df = top_talukas.style.background_gradient(subset=['Suitability (%)'], cmap='YlGn')
            st.dataframe(styled_df, use_container_width=True)
            
            # Create and display interactive bar chart
            fig = px.bar(top_talukas, 
                        x='Taluka', 
                        y='Suitability (%)',
                        title='🌟 Solar Suitability Analysis',
                        color='Suitability (%)',
                        color_continuous_scale='RdYlGn',
                        hover_data=['District'])
            
            fig.update_layout(
                xaxis_title="Taluka",
                yaxis_title="Suitability Score (%)",
                xaxis_tickangle=-45,
                xaxis={'ticktext': [f"{taluka}  ({district})" for taluka, district in zip(top_talukas['Taluka'], top_talukas['District'])],
                       'tickvals': list(range(len(top_talukas)))},
                hoverlabel=dict(bgcolor="white")
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Display highest potential location
            best_taluka = top_talukas.iloc[0]
            st.info(f"""
            ### 📍 Highest Solar Potential Location
            **{best_taluka['Taluka']}** in {best_taluka['District']} district shows the highest potential with 
            **{best_taluka['Suitability (%)']}%** suitability score.
            """)

            # District-wise Analysis Section
            st.markdown("---")
            st.header("🔍 Explore Your District's Solar Potential")
            
            # Enhanced district selection
            districts = sorted(all_talukas['District'].unique())
            selected_district = st.selectbox("Choose your district of interest", districts, 
                                          help="Select a district to see detailed solar suitability analysis")
            
            district_data = all_talukas[all_talukas['District'] == selected_district].sort_values('Suitability (%)', ascending=False)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader(f"📍 {selected_district} District Analysis")
                styled_district_df = district_data[['Taluka', 'Suitability (%)']].style.background_gradient(subset=['Suitability (%)'], cmap='YlGn')
                st.dataframe(styled_district_df, use_container_width=True)
                
            with col2:
                district_fig = px.bar(district_data,
                                    x='Taluka',
                                    y='Suitability (%)',
                                    title=f'Solar Potential Map: {selected_district}',
                                    color='Suitability (%)',
                                    color_continuous_scale='RdYlGn')
                
                district_fig.update_layout(
                    xaxis_title="Taluka",
                    yaxis_title="Suitability Score (%)",
                    xaxis_tickangle=-45,
                    hoverlabel=dict(bgcolor="white")
                )
                
                st.plotly_chart(district_fig, use_container_width=True)

            # Interactive Map using JPG image
            st.header("🗺️ Solar Suitability Map")
            st.markdown("Explore Maharashtra's solar potential geographically")
            
            try:
                solar_map = Image.open("hYPPx-solar-hotspot-suitability-nbsp-.png")
                # Resize image to maintain aspect ratio with medium dimensions
                solar_map = solar_map.resize((800, 600))
                st.image(solar_map, caption="Maharashtra Solar Potential Map", use_container_width=False)
            except Exception as e:
                st.error(f"Could not load the solar map image: {str(e)}")

            # Solar Installation Feasibility Calculator
            st.header("📟 Solar Installation Feasibility Calculator")
            st.markdown("Enter details to calculate the best solar installation location & ROI.")

            budget = st.number_input("💰 Budget (₹)", min_value=50000, value=50000)
            land_area = st.number_input("📏 Land Area (sq. meters)", min_value=10, value=10)
            power_demand = st.number_input("⚡ Power Demand (kW)", min_value=1, value=1)

            if st.button("Calculate Feasibility"):
                # Basic calculations
                avg_cost_per_kw = 50000  # Average cost per kW in INR
                max_power = budget / avg_cost_per_kw
                area_needed = power_demand * 10  # Rough estimate: 10 sq meters per kW
                
                st.subheader("Feasibility Analysis Results:")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Maximum Power Possible", f"{max_power:.1f} kW")
                
                with col2:
                    st.metric("Area Required", f"{area_needed:.1f} sq.m")
                
                with col3:
                    roi_years = budget / (power_demand * 8 * 365 * 10)  # Assuming 8 hrs/day, ₹10/unit
                    st.metric("Estimated ROI (Years)", f"{roi_years:.1f}")
                
                # Feasibility verdict
                if land_area >= area_needed and budget >= power_demand * avg_cost_per_kw:
                    st.success("✅ Your project is feasible! The land area and budget are sufficient for your power requirements.")
                else:
                    if land_area < area_needed:
                        st.warning(f"⚠️ You need {area_needed - land_area:.1f} more sq. meters of land for your power requirements.")
                    if budget < power_demand * avg_cost_per_kw:
                        st.warning(f"⚠️ You need ₹{(power_demand * avg_cost_per_kw - budget):,.2f} more budget for your power requirements.")
                
        else:
            st.error("🔍 We couldn't find the solar suitability data. Please check the data source.")
    else:
        st.error("⚠️ Houston, we have a problem! Please make sure the data file is available and properly formatted.")

# --- Footer ---
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <h4>🌞 Empowering Maharashtra's Solar Future 🌞</h4>
    <p>Making data-driven decisions for a sustainable tomorrow!!</p>  
</div>
""", unsafe_allow_html=True)
st.caption(f"Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
