import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from io import BytesIO

st.set_page_config(page_title="Advanced Geotechnical Log Suite", layout="wide")

st.title("📊 Advanced Geotechnical Log & Stratigraphy Suite")
st.write("Manually sample details, stratigraphy, aur SPT/CPT ka alag alag data enter karein.")

# --- Custom Styling for Lithology ---
LITHOLOGY_DETAILS = {
    "Silty-Sand Interbedded with Gravels": {"color": "#e1c699", "hatch": "..*"},
    "Sandy Gravels / Boulder-Cobble mix layer": {"color": "#bda57a", "hatch": "O."},
    "Mudstone / Claystone (Hinglaj/Parkini Formations)": {"color": "#7f8c8d", "hatch": "---"},
    "Mudstone interbedded with Sandstone layers": {"color": "#95a5a6", "hatch": "-.-"},
    "Standard Sand (SP/SW)": {"color": "#f1c40f", "hatch": "..."},
    "Standard Clay (CH/CL)": {"color": "#3498db", "hatch": "///"}
}

# --- Main Screen Input Fields ---
st.subheader("1. Project Metadata (Manual Input)")
col_m1, col_m2, col_m3 = st.columns(3)
with col_m1:
    project_name = st.text_input("Project Name:", "Infrastructure Development Project")
with col_m2:
    bh_number = st.text_input("Borehole / Test ID:", "BH-03")
with col_m3:
    total_depth = st.number_input("Total Borehole Depth (m):", min_value=1.0, value=15.0, step=0.5)

st.markdown("---")

# --- Selection for Independent Data Entry ---
st.subheader("2. Data Entry Mode Select Karein")
data_mode = st.selectbox(
    "Aap kaunsa data enter karna chahte hain?",
    ["Only SPT Data", "Only CPT Data", "Both SPT & CPT Data"]
)

st.markdown("---")

st.subheader("3. Stratigraphy & Lithology Configuration")
st.write("Har layer ki depth aur lithology manually select karein:")

default_layers = [
    {"Top Depth (m)": 0.0, "Bottom Depth (m)": 3.0, "Lithology": "Silty-Sand Interbedded with Gravels"},
    {"Top Depth (m)": 3.0, "Bottom Depth (m)": 7.5, "Lithology": "Sandy Gravels / Boulder-Cobble mix layer"},
    {"Top Depth (m)": 7.5, "Bottom Depth (m)": 12.0, "Lithology": "Mudstone / Claystone (Hinglaj/Parkini Formations)"},
    {"Top Depth (m)": 12.0, "Bottom Depth (m)": 15.0, "Lithology": "Mudstone interbedded with Sandstone layers"},
]
df_layers_input = pd.DataFrame(default_layers)

edited_layers_df = st.data_editor(
    df_layers_input,
    num_rows="dynamic",
    column_config={
        "Lithology": st.column_config.SelectboxColumn(
            "Lithology Type",
            options=list(LITHOLOGY_DETAILS.keys()),
            required=True
        )
    },
    use_container_width=True
)

st.markdown("---")

st.subheader("4. Testing Points Data Input")

# Dynamic UI inputs based on selection
if data_mode == "Only SPT Data":
    col_d1, col_d2 = st.columns(2)
    with col_d1:
        depth_pts_input = st.text_input("Depths of Testing (m):", "1.5, 3.0, 4.5, 6.0, 7.5, 9.0, 10.5, 12.0, 13.5, 15.0")
    with col_d2:
        spt_n_input = st.text_input("SPT N-Values (Blows/30cm):", "12, 18, 25, 38, 50, 45, 42, 50, 50, 50")
    cpt_qc_input = None

elif data_mode == "Only CPT Data":
    col_d1, col_d2 = st.columns(2)
    with col_d1:
        depth_pts_input = st.text_input("Depths of Testing (m):", "1.5, 3.0, 4.5, 6.0, 7.5, 9.0, 10.5, 12.0, 13.5, 15.0")
    with col_d2:
        cpt_qc_input = st.text_input("CPT Cone Resistance $q_c$ (MPa):", "3.5, 5.2, 8.1, 14.0, 22.5, 18.0, 16.5, 25.0, 26.0, 28.0")
    spt_n_input = None

else: # Both
    col_d1, col_d2, col_d3 = st.columns(3)
    with col_d1:
        depth_pts_input = st.text_input("Depths of Testing (m):", "1.5, 3.0, 4.5, 6.0, 7.5, 9.0, 10.5, 12.0, 13.5, 15.0")
    with col_d2:
        spt_n_input = st.text_input("SPT N-Values (Blows/30cm):", "12, 18, 25, 38, 50, 45, 42, 50, 50, 50")
    with col_d3:
        cpt_qc_input = st.text_input("CPT Cone Resistance $q_c$ (MPa):", "3.5, 5.2, 8.1, 14.0, 22.5, 18.0, 16.5, 25.0, 26.0, 28.0")

try:
    depth_pts = np.array([float(x.strip()) for x in depth_pts_input.split(",")])
    
    # Validation logic based on mode
    input_error = False
    if spt_n_input:
        spt_n = np.array([float(x.strip()) for x in spt_n_input.split(",")])
        if len(depth_pts) != len(spt_n):
            st.error("Error: Depths aur SPT N-Values ki tadad barabar honi chahiye!")
            input_error = True
            
    if cpt_qc_input:
        cpt_qc = np.array([float(x.strip()) for x in cpt_qc_input.split(",")])
        if len(depth_pts) != len(cpt_qc):
            st.error("Error: Depths aur CPT $q_c$ values ki tadad barabar honi chahiye!")
            input_error = True

    if not input_error:
        st.markdown("---")
        st.subheader("📈 Executed Geotechnical Profile Log")
        
        plt.rcParams['font.family'] = 'serif'
        
        # Adjust subplot dynamic grid width ratios according to Mode
        if data_mode == "Only SPT Data":
            fig, (ax_lit, ax_spt) = plt.subplots(1, 2, figsize=(11, 8), sharey=True, gridspec_kw={'width_ratios': [1.5, 2.5]})
        elif data_mode == "Only CPT Data":
            fig, (ax_lit, ax_cpt) = plt.subplots(1, 2, figsize=(11, 8), sharey=True, gridspec_kw={'width_ratios': [1.5, 2.5]})
        else:
            fig, (ax_lit, ax_spt, ax_cpt) = plt.subplots(1, 3, figsize=(15, 8), sharey=True, gridspec_kw={'width_ratios': [1.5, 2, 2]})
        
        # Setup Depth Y-Axis
        ax_lit.set_ylim(total_depth, 0)
        ax_lit.set_ylabel("DEPTH BELOW GROUND LEVEL (m)", fontsize=11, fontweight='bold')
        
        # --- Plot 1: Lithology Column ---
        ax_lit.set_title("STRATIGRAPHY", fontsize=10, fontweight='bold', pad=10)
        ax_lit.set_xticks([])
        ax_lit.set_xlim(0, 1)
        
        for _, row in edited_layers_df.iterrows():
            top = row["Top Depth (m)"]
            bot = row["Bottom Depth (m)"]
            lit_type = row["Lithology"]
            
            if lit_type in LITHOLOGY_DETAILS:
                color = LITHOLOGY_DETAILS[lit_type]["color"]
                hatch = LITHOLOGY_DETAILS[lit_type]["hatch"]
                
                rect = patches.Rectangle((0, top), 1, bot - top, linewidth=1, edgecolor='#2c3e50', facecolor=color, hatch=hatch, alpha=0.8)
                ax_lit.add_patch(rect)
                
                mid_depth = top + (bot - top) / 2
                wrapped_text = lit_type.replace(" / ", "\n").replace(" with ", "\nwith ")
                ax_lit.text(0.5, mid_depth, wrapped_text, ha='center', va='center', fontsize=8, fontweight='bold', color='black',
                            bbox=dict(facecolor='white', alpha=0.7, edgecolor='none', boxstyle='round,pad=0.2'))

        ax_lit.grid(True, which='major', axis='y', linestyle=':', color='#999999')

        # --- Plot 2: SPT (Conditional) ---
        if data_mode in ["Only SPT Data", "Both SPT & CPT Data"]:
            ax_spt.plot(spt_n, depth_pts, marker='o', color='#d35400', linewidth=2, markersize=6, label='SPT N-Value')
            ax_spt.set_xlabel("SPT N-VALUE\n(Blows / 300mm)", fontsize=10, fontweight='bold', labelpad=8)
            ax_spt.set_title("PENETRATION RESISTANCE", fontsize=10, fontweight='bold', pad=10)
            ax_spt.set_xlim(0, max(spt_n) + 10)
            ax_spt.grid(True, which="both", linestyle="--", alpha=0.5, color='#888888')
            ax_spt.axvline(x=50, color='red', linestyle=':', alpha=0.7, label='Refusal (N=50)')
            ax_spt.legend(loc='upper right', fontsize=8)

        # --- Plot 3: CPT (Conditional) ---
        if data_mode in ["Only CPT Data", "Both SPT & CPT Data"]:
            ax_cpt.plot(cpt_qc, depth_pts, marker='s', color='#2980b9', linewidth=2, markersize=6, label='$q_c$ (Cone Resistance)')
            ax_cpt.set_xlabel("CONE RESISTANCE $q_c$\n(MPa)", fontsize=10, fontweight='bold', labelpad=8)
            ax_cpt.set_title("CPT PROFILE", fontsize=10, fontweight='bold', pad=10)
            ax_cpt.set_xlim(0, max(cpt_qc) + 5)
            ax_cpt.grid(True, which="both", linestyle="--", alpha=0.5, color='#888888')
            ax_cpt.legend(loc='upper right', fontsize=8)

        plt.suptitle(f"BOREHOLE PROFILE LOG REPORT\nProject: {project_name} | ID: {bh_number}", fontsize=13, fontweight='bold', y=0.98)
        plt.tight_layout()
        
        st.pyplot(fig)
        
        # --- PDF Export ---
        buf = BytesIO()
        fig.savefig(buf, format="pdf", bbox_inches='tight', dpi=300)
        buf.seek(0)
        
        st.subheader("5. Download Adjusted Report")
        safe_bh = bh_number.replace(" ", "_")
        st.download_button(
            label=f"📥 Download adjusted PDF Log for {bh_number}",
            data=buf,
            file_name=f"Geotechnical_Log_{safe_bh}.pdf",
            mime="application/pdf"
        )

except ValueError:
    st.error("Janab, inputs check karein! Values ko comma (,) se hi alag kijiyega.")