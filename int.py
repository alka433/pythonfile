import streamlit as st
import pandas as pd
import numpy as np

st.title("Intelligent Manufacturing Process Selection Tool")

# -------- Step 1: User Priority Input --------
st.header("Set Priority Weights (Total must be 1)")
priorities = {}
priorities["Shape Complexity"] = st.number_input("Shape Complexity", min_value=0.0, max_value=1.0, value=0.15, step=0.01)
priorities["Dimensional Accuracy"] = st.number_input("Dimensional Accuracy", min_value=0.0, max_value=1.0, value=0.20, step=0.01)
priorities["Surface Finish"] = st.number_input("Surface Finish", min_value=0.0, max_value=1.0, value=0.10, step=0.01)
priorities["Strength"] = st.number_input("Strength", min_value=0.0, max_value=1.0, value=0.20, step=0.01)
priorities["Production Volume"] = st.number_input("Production Volume", min_value=0.0, max_value=1.0, value=0.15, step=0.01)
priorities["Tooling Cost"] = st.number_input("Tooling Cost", min_value=0.0, max_value=1.0, value=0.10, step=0.01)
priorities["Material Wastage"] = st.number_input("Material Wastage", min_value=0.0, max_value=1.0, value=0.05, step=0.01)
priorities["Large Part Capabilities"] = st.number_input("Large Part Capabilities", min_value=0.0, max_value=1.0, value=0.05, step=0.01)

# -------- Step 2: Component Specifications --------
st.header("Enter Component Specifications")
material = st.selectbox("Material", ["Ferrous", "Non-Ferrous", "Plastic", "Polymer", "Ceramic"])
production_volume = st.number_input("Production Volume (pcs)", min_value=1, value=1000)
weight = st.number_input("Component Weight (kg)", min_value=0.001, value=1.0)
length = st.number_input("Length (m)", min_value=0.001, value=0.1)
width = st.number_input("Width (m)", min_value=0.001, value=0.1)
height = st.number_input("Height/Thickness (m)", min_value=0.001, value=0.05)
min_thickness = st.number_input("Min Section Thickness (m)", min_value=0.0001, value=0.005)
tolerance = st.number_input("Tolerance (mm)", min_value=0.001, value=0.2)
surface_finish = st.number_input("Surface Finish (Ra µm)", min_value=0.1, value=3.0)
budget = st.number_input("Budget per Part (₹)", min_value=1, value=10000)

# -------- Step 3: Manufacturing Processes Data --------
process_data = [
    {"Process": "Casting", "Materials": ["Ferrous","Non-Ferrous"], "Volume": (1,50000),
     "Weight": (0.1,20000), "Length": (0.01,20), "Width": (0.01,5), "Height": (0.005,5),
     "Min_Thickness": (0.005,0.1), "Tolerance": (0.1,2), "Surface": (1,12), "Budget": 16000},
    {"Process": "Forging (Open / Closed Die)", "Materials": ["Ferrous","Non-Ferrous"], "Volume": (50,50000),
     "Weight": (0.1,10000), "Length": (0.1,15), "Width": (0.1,5), "Height": (0.01,5),
     "Min_Thickness": (0.005,0.05), "Tolerance": (0.1,1), "Surface": (3,12), "Budget": 50000},
    {"Process": "Powder Metallurgy", "Materials": ["Ferrous","Non-Ferrous","Polymer","Ceramic"], "Volume": (1,5000),
     "Weight": (0.01,10), "Length": (0.01,0.3), "Width": (0.01,0.3), "Height": (0.005,0.2),
     "Min_Thickness": (0.001,0.01), "Tolerance": (0.05,0.2), "Surface": (1,6), "Budget": 8000},
    {"Process": "Additive Manufacturing", "Materials": ["Ferrous","Non-Ferrous","Plastic","Polymer","Ceramic"], "Volume": (1,1000),
     "Weight": (0.01,100), "Length": (0.01,1), "Width": (0.01,1), "Height": (0.01,0.5),
     "Min_Thickness": (0.001,0.01), "Tolerance": (0.05,0.5), "Surface": (5,25), "Budget": 25000},
    {"Process": "Extrusion", "Materials": ["Ferrous","Non-Ferrous","Plastic","Polymer"], "Volume": (50,50000),
     "Weight": (0.1,500), "Length": (0.1,float('inf')), "Width": (0.01,0.5), "Height": (0.01,0.5),
     "Min_Thickness": (0.005,0.05), "Tolerance": (0.1,0.5), "Surface": (3,12), "Budget": 5000},
    {"Process": "Sheet Metal Forming", "Materials": ["Ferrous","Non-Ferrous"], "Volume": (50,50000),
     "Weight": (0.1,100), "Length": (0.1,3), "Width": (0.1,1.5), "Height": (0.001,0.2),
     "Min_Thickness": (0.001,0.01), "Tolerance": (0.05,0.5), "Surface": (1.6,6), "Budget": 10000},
    {"Process": "Molding", "Materials": ["Plastic","Polymer"], "Volume": (50,50000),
     "Weight": (0.01,50), "Length": (0.01,2), "Width": (0.01,1), "Height": (0.001,0.5),
     "Min_Thickness": (0.001,0.01), "Tolerance": (0.05,0.2), "Surface": (0.8,3.2), "Budget": 4000},
    {"Process": "Wire Drawing", "Materials": ["Ferrous","Non-Ferrous"], "Volume": (50,50000),
     "Weight": (0.001,10), "Length": (0.001,float('inf')), "Width": (0.0001,0.05), "Height": (None,None),
     "Min_Thickness": (0.0001,0.01), "Tolerance": (0.01,0.05), "Surface": (0.2,1.6), "Budget": 1000},
    {"Process": "Tube Drawing", "Materials": ["Ferrous","Non-Ferrous","Plastic"], "Volume": (50,50000),
     "Weight": (0.01,50), "Length": (0.01,10), "Width": (0.01,0.5), "Height": (0.001,0.05),
     "Min_Thickness": (0.001,0.01), "Tolerance": (0.01,0.1), "Surface": (0.2,3.2), "Budget": 3000},
]

# -------- Step 4: Fuzzy Compatibility Function --------
def fuzzy_score(x, limits):
    vmin_abs, vmin_des, vmax_des, vmax_abs = limits
    if x < vmin_abs or x > vmax_abs:
        return 0
    elif vmin_des <= x <= vmax_des:
        return 1
    elif vmin_abs < x < vmin_des:
        return (x - vmin_abs) / (vmin_des - vmin_abs)
    elif vmax_des < x < vmax_abs:
        return (vmax_abs - x) / (vmax_abs - vmax_des)
    return 0

# -------- Step 5: Compute Process Score --------
def score_process(proc):
    if material not in proc["Materials"]:
        return 0
    score = 0
    # Shape Complexity (dim_ratio simplified)
    dim_ratio = max(length, width, height)/min(length, width, height)
    score += (max(0,1-(dim_ratio-1)/10) * priorities["Shape Complexity"])
    # Dimensional Accuracy
    tol_min, tol_max = proc["Tolerance"]
    score += (max(0,1-(tolerance-tol_min)/(tol_max-tol_min+1e-6)) * priorities["Dimensional Accuracy"])
    # Surface Finish
    surf_min, surf_max = proc["Surface"]
    score += (max(0,1-(abs(surface_finish - surf_min)/(surf_max - surf_min +1e-6))) * priorities["Surface Finish"])
    # Strength (approximated by budget)
    score += (min(budget/proc["Budget"],1) * priorities["Strength"])
    # Production Volume
    vol_min, vol_max = proc["Volume"]
    score += (max(0,min(production_volume,vol_max)/vol_max) * priorities["Production Volume"])
    # Tooling Cost
    score += (min(proc["Budget"]/budget,1) * priorities["Tooling Cost"])
    # Material Wastage
    score += (max(0,1-min_thickness/proc["Min_Thickness"][1]) * priorities["Material Wastage"])
    # Large Part Capabilities
    score += (min(max(length,width,height)/10,1) * priorities["Large Part Capabilities"])
    return score

# -------- Step 6: Evaluate Processes --------
results = []
for proc in process_data:
    s = score_process(proc)
    if s > 0:
        results.append({"Process": proc["Process"], "Score": round(s,3)})

results_df = pd.DataFrame(results).sort_values(by="Score", ascending=False)

st.header("Recommended Manufacturing Processes")
if not results_df.empty:
    st.dataframe(results_df)
else:
    st.write("No suitable manufacturing process found for the given input.")

