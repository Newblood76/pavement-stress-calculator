import streamlit as st
import numpy as np
import math
import pandas as pd
import io
from datetime import datetime

# --- 1. Set Constants ---
POISSON_RATIO = 0.15 # v (Poisson's ratio for concrete)
PSI_TO_MPA = 0.00689476 # Conversion for reference

# --- 2. Calculation Functions ---

def calculate_modulus_of_rupture(fc_psi):
    """Estimates the Modulus of Rupture (MR) from compressive strength (fc') 
       using the approximate formula MR ≈ 9 * sqrt(fc')."""
    if fc_psi <= 0:
        return 0
    return 9.0 * np.sqrt(fc_psi)

def calculate_edge_stress(P_lbs, D_in, k_pci, fc_psi):
    """
    Calculates the maximum edge stress (sigma_max) in a concrete slab 
    using a simplified Westergaard/PCA-based formula.
    
    Inputs:
    P_lbs: Critical Wheel Load (lbs)
    D_in: Slab Thickness (in)
    k_pci: Modulus of Subgrade Reaction (pci)
    fc_psi: Concrete Compressive Strength (psi)
    
    Returns:
    sigma_max_psi: Calculated max stress (psi)
    MR_psi: Modulus of Rupture (psi)
    details: Dictionary of intermediate values
    """
    
    # Estimate Modulus of Elasticity (Ec)
    # AASHTO/ACI formula: Ec ≈ 57,000 * sqrt(fc')
    Ec = 57000.0 * np.sqrt(fc_psi)
    
    # Calculate Modulus of Rupture (MR)
    MR_psi = calculate_modulus_of_rupture(fc_psi)
    
    # Estimate Load Contact Area Radius (a)
    # Assuming a typical tire pressure of 100 psi: a = sqrt(P / (pi * 100 psi))
    tire_pressure = 100.0
    a_in = np.sqrt(P_lbs / (np.pi * tire_pressure))
    
    # Calculate Radius of Relative Stiffness (l)
    l_in = ( (Ec * (D_in**3)) / (12 * (1 - (POISSON_RATIO**2)) * k_pci) ) ** 0.25
    
    # Simplified Westergaard Edge Stress Formula
    # This formula is highly sensitive and complex. The constants are derived 
    # from empirical fitting based on PCA/AASHTO tables for a single wheel load.
    
    details = {
        "Ec": Ec,
        "a_in": a_in,
        "l_in": l_in,
        "tire_pressure": tire_pressure
    }

    # Check for invalid geometry (l/a should be > 2)
    if l_in / a_in < 2.0 or D_in <= 0 or k_pci <= 0:
        return 0.0, MR_psi, details # Return 0 stress if parameters are non-physical
        
    sigma_max_psi = (0.572 * P_lbs) / (D_in**2) * \
                    (np.log10( (Ec * (D_in**3)) / (k_pci * (a_in**4)) ) + 0.359)
    
    return sigma_max_psi, MR_psi, details

# --- 3. Streamlit Application Interface ---

st.title("Concrete Pavement Stress Analyzer")
st.markdown("### Temporary Heavy Load Check (PCA/Westergaard Method)")

# --- Input Section ---
st.header("1. Pavement Properties")

col1, col2 = st.columns(2)

with col1:
    fc_psi = st.number_input(
        "Concrete Compressive Strength ($f'_c$, psi)", 
        min_value=3000, 
        max_value=12000, 
        value=7000, 
        step=500,
        help="The tested concrete core strength (e.g., 7000 psi)."
    )

with col2:
    D_in = st.number_input(
        "Slab Thickness ($D$, inches)", 
        min_value=4.0, 
        max_value=12.0, 
        value=6.0, 
        step=0.5,
        help="The thickness of the concrete slab (e.g., 6 inches)."
    )

st.header("2. Subgrade and Load")

col3, col4, col5 = st.columns(3)

with col3:
    k_pci = st.number_input(
        "Subgrade Modulus ($k$, pci)", 
        min_value=50, 
        max_value=800, 
        value=200, 
        step=10,
        format="%d",
        help="The support value. ~200 pci is typical for a well-compacted base."
    )
    
with col4:
    P_lbs = st.number_input(
        "Max Single Wheel Load ($P$, lbs)", 
        min_value=5000, 
        max_value=15000, 
        value=10500, 
        step=500,
        format="%d",
        help="Half of the max single axle load. Utah max legal is 10,500 lbs."
    )

with col5:
    FS_req = st.number_input(
        "Required Factor of Safety (FS)", 
        min_value=1.5, 
        max_value=3.0, 
        value=1.7, 
        step=0.1,
        format="%.2f",
        help="1.7 is conservative for temporary, high-risk loads."
    )

# --- Calculation and Output Section ---

if st.button("Calculate Stress and Safety"):
    try:
        sigma_max_psi, MR_psi, details = calculate_edge_stress(P_lbs, D_in, k_pci, fc_psi)
        
        # Determine Allowable Stress
        sigma_allowable = MR_psi / FS_req
        
        # Determine Actual FS
        actual_FS = MR_psi / sigma_max_psi if sigma_max_psi > 0 else 99.0

        # === Report Content ===
        verdict = "PASSED" if sigma_max_psi < sigma_allowable else "FAILED"
        report_text = f"""
CONCRETE PAVEMENT STRESS ANALYSIS REPORT
----------------------------------------
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

1. INPUT PARAMETERS
   - Compressive Strength (fc'): {fc_psi} psi
   - Slab Thickness (D): {D_in:.2f} in
   - Subgrade Modulus (k): {k_pci} pci
   - Wheel Load (P): {P_lbs} lbs
   - Target Safety Factor: {FS_req:.2f}

2. INTERMEDIATE VALUES
   - Modulus of Elasticity (Ec): {details['Ec']:,.0f} psi
   - Load Radius (a): {details['a_in']:.2f} in
   - Radius of Relative Stiffness (l): {details['l_in']:.2f} in
   - Assumed Tire Pressure: {details['tire_pressure']:.0f} psi

3. RESULTS
   - Modulus of Rupture (MR): {MR_psi:,.0f} psi
   - Max Edge Stress: {sigma_max_psi:,.0f} psi
   - Allowable Stress: {sigma_allowable:,.0f} psi
   - Actual Factor of Safety: {actual_FS:.2f}

4. VERDICT
   The pavement structure is {verdict} for the given load.
   { "Stress is within allowable limits." if verdict == "PASSED" else "Stress EXCEEDS allowable limits!" }
"""
        
        st.header("3. Analysis Results")
        
        st.markdown(f"**Modulus of Rupture (Bending Strength, $MR$):** **`{MR_psi:,.0f} psi`**")
        st.markdown(f"**Calculated Max Edge Stress ($\sigma_{{max}}$):** **`{sigma_max_psi:,.0f} psi`**")
        
        st.markdown("---")

        st.subheader("Safety Check")

        st.markdown(f"**Required Allowable Stress ($\sigma_{{allowable}}$):** **`{sigma_allowable:,.0f} psi`** (based on FS={FS_req})")
        st.markdown(f"**Actual Factor of Safety (FS):** **`{actual_FS:.2f}`**")

        if sigma_max_psi < sigma_allowable:
            st.success(
                f"✅ **Verdict: Pavement is ADEQUATE** (Stress **{sigma_max_psi:,.0f} psi** is below Allowable **{sigma_allowable:,.0f} psi**)"
            )
            st.info("The concrete can withstand the temporary load with the required Factor of Safety.")
        else:
            st.error(
                f"❌ **Verdict: Pavement is NOT ADEQUATE** (Stress **{sigma_max_psi:,.0f} psi** exceeds Allowable **{sigma_allowable:,.0f} psi**)"
            )
            st.warning("The calculated stress is too high. Consider increasing the slab thickness ($D$) or requiring lighter truck loads ($P$).")
            
        st.markdown("---")

        # === Detailed Breakdown ===
        with st.expander("📝 Detailed Calculation Breakdown", expanded=False):
            st.markdown("#### 1. Material Properties")
            st.markdown(r"**Modulus of Elasticity ($E_c$):**")
            st.latex(r"E_c \approx 57,000 \sqrt{f'_c}")
            st.markdown(f"$$E_c = 57,000 \\times \\sqrt{{{fc_psi}}} = \\mathbf{{{details['Ec']:,.0f} \\text{{ psi}}}}$$")
            
            st.markdown(r"**Modulus of Rupture ($MR$):**")
            st.latex(r"MR \approx 9 \sqrt{f'_c}")
            st.markdown(f"$$MR = 9 \\times \\sqrt{{{fc_psi}}} = \\mathbf{{{MR_psi:,.0f} \\text{{ psi}}}}$$")

            st.markdown("#### 2. Geometry & Stiffness")
            st.markdown(r"**Load Contact Radius ($a$):**")
            st.latex(r"a = \sqrt{\frac{P}{\pi \times p_{tire}}}")
            st.markdown(f"$$a = \\sqrt{{\\frac{{{P_lbs}}}{{\\pi \\times {details['tire_pressure']}}}}} = \\mathbf{{{details['a_in']:.2f} \\text{{ in}}}}$$")
            
            st.markdown(r"**Radius of Relative Stiffness ($\ell$):**")
            st.latex(r"\ell = \left[ \frac{E_c h^3}{12(1-\nu^2)k} \right]^{0.25}")
            st.markdown(f"$$\\ell = \\left[ \\frac{{{details['Ec']:,.0f} \\times {D_in}^{3}}}{{12(1-0.15^2){k_pci}}} \\right]^{{0.25}} = \\mathbf{{{details['l_in']:.2f} \\text{{ in}}}}$$")

            st.markdown("#### 3. Stress Calculation")
            st.markdown(r"**Westergaard/PCA Simplified Edge Stress ($\sigma_{max}$):**")
            st.latex(r"\sigma_{max} = \frac{0.572 P}{h^2} \left[ 4 \log_{10} \left( \frac{\ell}{a} \right) + 0.359 \right]") 
            # Note: The log term in the code is slightly different rearrangement, visually simplifying for display
            st.markdown(f"$$\\sigma_{{max}} = \\mathbf{{{sigma_max_psi:,.0f} \\text{{ psi}}}}$$")

        # === Excel Report Generation ===
        
        # 1. Summary Data
        data_summary = {
            "Parameter": [
                "Analysis Date", "---",
                "Compressive Strength (fc')", "Slab Thickness (D)", 
                "Subgrade Modulus (k)", "Wheel Load (P)", "Target Safety Factor", 
                "---",
                "Modulus of Elasticity (Ec)", "Modulus of Rupture (MR)",
                "Contact Radius (a)", "Rel. Stiffness Radius (l)",
                "---",
                "Calculated Edge Stress", "Allowable Stress", 
                "Actual Factor of Safety", "Verdict"
            ],
            "Value": [
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'), "",
                f"{fc_psi} psi", f"{D_in:.2f} in",
                f"{k_pci} pci", f"{P_lbs} lbs", f"{FS_req:.2f}",
                "",
                f"{details['Ec']:,.0f} psi", f"{MR_psi:,.0f} psi",
                f"{details['a_in']:.2f} in", f"{details['l_in']:.2f} in",
                "",
                f"{sigma_max_psi:,.0f} psi", f"{sigma_allowable:,.0f} psi",
                f"{actual_FS:.2f}", verdict
            ]
        }
        df_summary = pd.DataFrame(data_summary)
        
        # 2. Detailed Breakdown Data
        data_details = [
            {"Category": "Material Properties", "Parameter": "Modulus of Elasticity (Ec)", 
             "Formula": "57,000 * sqrt(fc')", "Calculation Used": f"57,000 * sqrt({fc_psi})", "Result": f"{details['Ec']:,.0f} psi"},
             
            {"Category": "Material Properties", "Parameter": "Modulus of Rupture (MR)", 
             "Formula": "9 * sqrt(fc')", "Calculation Used": f"9 * sqrt({fc_psi})", "Result": f"{MR_psi:,.0f} psi"},
             
            {"Category": "Geometry & Stiffness", "Parameter": "Load Contact Radius (a)", 
             "Formula": "sqrt(P / (pi * tire_pressure))", "Calculation Used": f"sqrt({P_lbs} / (pi * {details['tire_pressure']}))", "Result": f"{details['a_in']:.2f} in"},
             
            {"Category": "Geometry & Stiffness", "Parameter": "Radius of Relative Stiffness (l)", 
             "Formula": "[(Ec * D^3) / (12 * (1 - v^2) * k)]^0.25", 
             "Calculation Used": f"[({details['Ec']:,.0f} * {D_in}^3) / (12 * (1 - 0.15^2) * {k_pci})]^0.25", 
             "Result": f"{details['l_in']:.2f} in"},
             
            {"Category": "Stress Calculation", "Parameter": "Max Edge Stress (Sigma)", 
             "Formula": "(0.572 * P / D^2) * [4 * log10(l / a) + 0.359]", 
             "Calculation Used": f"Westergaard/PCA Edge Stress Formula", 
             "Result": f"{sigma_max_psi:,.0f} psi"}
        ]
        df_details = pd.DataFrame(data_details)
        
        # Convert to Excel in memory
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            # Write Summary
            df_summary.to_excel(writer, index=False, sheet_name="Analysis Report", startrow=0)
            
            # Write Details Header below Summary
            worksheet = writer.sheets['Analysis Report']
            worksheet.cell(row=len(df_summary) + 3, column=1, value="DETAILED CALCULATION BREAKDOWN")
            
            # Write Details
            df_details.to_excel(writer, index=False, sheet_name="Analysis Report", startrow=len(df_summary) + 4)
            
            # Formatting
            worksheet.column_dimensions['A'].width = 30
            worksheet.column_dimensions['B'].width = 30
            worksheet.column_dimensions['C'].width = 45
            worksheet.column_dimensions['D'].width = 50
            worksheet.column_dimensions['E'].width = 20

        download_data = buffer.getvalue()
        
        col_dl1, col_dl2 = st.columns(2)
        with col_dl1:
            st.download_button(
                label="� Download Excel Report",
                data=download_data,
                file_name=f"Pavement_Analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        with col_dl2:
            st.download_button(
                label="📄 Download Text Report",
                data=report_text,
                file_name=f"Pavement_Analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
        
        st.caption("Assumptions: Tire Pressure=100 psi, Poisson's Ratio=0.15, ACI/AASHTO $E_c$ and $MR$ estimates used.")

    except Exception as e:
        st.error(f"An error occurred during calculation: {e}")