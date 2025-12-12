# Concrete Pavement Stress Analyzer

## Overview
This application is a **Streamlit-based calculator** designed to verify if an existing concrete pavement can safely withstand a temporary heavy wheel load. It uses the **Westergaard/PCA Edge Stress** method to calculate the maximum edge stress and compares it against the concrete's modulus of rupture (bending strength) with a user-defined Factor of Safety.

## Key Features
- **Material & Geometry Inputs:** Customize concrete compressive strength, slab thickness, and subgrade modulus.
- **Load Analysis:** Input specific wheel loads (e.g., heavy forklifts, temporary truck traffic).
- **Safety Verification:** Automatically calculates the Factor of Safety and calculates a "PASS/FAIL" verdict based on your required safety margin.
- **Detailed Reporting:**
  - View a real-time **Mathematical Breakdown** of the calculation (Modulus of Elasticity, Radius of Relative Stiffness, etc.).
  - **Download Excel Reports** containing a summary and detailed calculation log for documentation.

## Methodology & Assumptions
- **Edge Stress:** Calculated using the simplified Westergaard/PCA formula for a single wheel load at the slab edge (critical loading condition).
- **Modulus of Rupture ($MR$):** Estimated using ACI approximation $MR \approx 9 \sqrt{f'_c}$.
- **Modulus of Elasticity ($E_c$):** Estimated using ACI/AASHTO approximation $E_c \approx 57,000 \sqrt{f'_c}$.
- **Poisson's Ratio:** Assumed to be 0.15.
- **Tire Pressure:** Assumed to be 100 psi for contact area calculation.

## Installation & Running Locally

1. **Clone or Download** this repository.
2. **Install Requirements:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the App:**
   ```bash
   streamlit run pavement_stress_app.py
   ```
4. The application will open in your default web browser (usually at `http://localhost:8501`).

## Deployment
This app is ready for deployment on **Streamlit Community Cloud**:
1. Push this folder to a GitHub repository.
2. Connect your GitHub account to [Streamlit Cloud](https://share.streamlit.io/).
3. Select the repository and the main file `pavement_stress_app.py`.
4. Streamlit will automatically install dependencies from `requirements.txt` and launch the app.
