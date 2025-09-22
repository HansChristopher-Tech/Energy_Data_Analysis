import pandas as pd
import numpy as np
from sklearn import linear_model
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt


# Importing the cleaned datga
df = pd.read_csv(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\CSV\Cleaned_data.csv")

#Create a new dataframe for renewable and non-renewable energy totals in TWH along with Carbon Dioxide Emissions in Tonnes
df["Renewable"] = df["Other renewables (TWh, substituted energy)"] + df["Biofuels (TWh, substituted energy)"] + df["Solar (TWh, substituted energy)"] + df["Wind (TWh, substituted energy)"] + df["Hydropower (TWh, substituted energy)"] 
df["Non - Renewable"] = df["Nuclear (TWh, substituted energy)"] + df["Gas (TWh, substituted energy)"] + df["Oil (TWh, substituted energy)"] + df["Coal (TWh, substituted energy)"] + df["Traditional biomass (TWh, substituted energy)"]
df_grouped_energy = df[["Year","Renewable","Non - Renewable", "Annual Carbon Dioxide Emissions (Tonnes)"]]

#Correlation Analysis on (renewables ↔ emissions, non-renewables ↔ emissions)
def correlation():
    group_1 = np.corrcoef(df["Renewable"], df["Annual Carbon Dioxide Emissions (Tonnes)"])[0, 1]
    group_2 = np.corrcoef(df["Non - Renewable"], df["Annual Carbon Dioxide Emissions (Tonnes)"])[0, 1]
    
    print("Correlation Results:")
    print(f"- Renewable vs Carbon Emissions: {group_1:.3f}")
    print(f"- Non-Renewable vs Carbon Emissions: {group_2:.3f}")
    
    if abs(group_1) > 0.7:
        print("→ Strong correlation between renewables and carbon emissions (though direction matters).")
    else:
        print("→ Weak/moderate correlation between renewables and carbon emissions.")
    
    if abs(group_2) > 0.7:
        print("→ Strong correlation between non-renewables and carbon emissions.")
    else:
        print("→ Weak/moderate correlation between non-renewables and carbon emissions.")

#Scenario Analysis
def scenario():
    # Copy baseline data
    df_scenario = df_grouped_energy.copy()
    
    # Calculate Carbon Intensity (kg CO₂ per kWh)
    df_scenario['Carbon Intensity'] = (
        (df_scenario["Annual Carbon Dioxide Emissions (Tonnes)"] * 1000) /  # tonnes → kg
        (df_scenario["Non - Renewable"] * (10**9))                           # TWh → kWh
    )

    # Mean values across 40 years
    df_mean_carbon = df_scenario["Carbon Intensity"].mean()
    df_mean_energy = df_scenario['Non - Renewable'].mean()

    # Baseline emissions (kg → tonnes)
    baseline = (df_mean_carbon * df_mean_energy) / 1000

    # Generate scenarios
    percentages = []
    reductions = []
    final_values = []

    for i in range(10, 110, 10):  # 10% → 100%
        fraction = i / 100
        reduction = (df_mean_carbon * df_mean_energy * fraction) / 1000   # tonnes
        new_value = baseline - reduction                                 # tonnes

        percentages.append(i)
        reductions.append(reduction)
        final_values.append(new_value)

    # Build DataFrame
    data = {    
        "Replacement (%)" : percentages,
        "Reduction (tonnes CO₂)" : reductions,
        "Final Emissions (tonnes CO₂)" : final_values
    }

    df_result = pd.DataFrame(data)

    print(f"Over the past 40 years, the average annual emissions from non-renewable energy "
          f"were about {baseline:,.2f} tonnes of CO₂.")
    print("The table below shows how emissions could decline if non-renewable energy were "
          "progressively replaced by renewables (10% to 100% replacement):")
    print(df_result)
    
    #Save as CSV
    df_result.to_csv(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\CSV\scenario.csv", index=False)
    print("CSV Files Saved")

#Prediction Analysis
# --- Step 1: BAU Prediction ---
def predict_BAU(df_grouped_energy):
    X = df_grouped_energy[["Year"]]
    
    # Targets
    y_renew = df_grouped_energy["Renewable"]
    y_nonrenew = df_grouped_energy["Non - Renewable"]
    y_emission = df_grouped_energy["Annual Carbon Dioxide Emissions (Tonnes)"]

    # Train models
    reg_renew = LinearRegression().fit(X, y_renew)
    reg_nonrenew = LinearRegression().fit(X, y_nonrenew)
    reg_emission = LinearRegression().fit(X, y_emission)

    # Predict 2024-2053
    future_years = pd.DataFrame({"Year": np.arange(2024, 2054)})
    df_pred = pd.DataFrame({
        "Year": future_years["Year"],
        "Renewable": reg_renew.predict(future_years),
        "Non - Renewable": reg_nonrenew.predict(future_years),
        "Emissions": reg_emission.predict(future_years)
    })

    # Merge with historical
    df_hist = df_grouped_energy.rename(columns={"Annual Carbon Dioxide Emissions (Tonnes)": "Emissions"})
    df_final = pd.concat([df_hist, df_pred], ignore_index=True)

    return df_final

# --- Step 2: Scenario Prediction (50% renewable increase by 2053) ---
def predict_scenario(df_final):
    df_scen = df_final.copy()
    years = df_scen["Year"]
    factor = (years - years.min()) / (years.max() - years.min())  # 0→1 linear scaling
    
    # Apply scenario: +80% renewable, -80% non-renewable
    df_scen["Renewable_Scenario"] = df_scen["Renewable"] * (1 + 0.50 * factor)
    df_scen["NonRenewable_Scenario"] = df_scen["Non - Renewable"] * (1 - 0.50 * factor)
    
    # Adjust emissions proportionally to non-renewable energy
    baseline = df_scen["Non - Renewable"].replace(0, np.nan)
    df_scen["Emissions_Scenario"] = df_scen["Emissions"] * (df_scen["NonRenewable_Scenario"] / baseline)
    
    return df_scen

# --- Step 3: Run BAU + Scenario, save CSVs and plots ---
def run_predictions():
    # BAU
    df_bau = predict_BAU(df_grouped_energy)
    # Scenario
    df_scen = predict_scenario(df_bau)
    
    #Drop Unnecessary Columns
    df_scen = df_scen.drop(columns=["Renewable", "Non - Renewable", "Emissions"])
    
    # Save CSVs
    df_bau.to_csv(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\CSV\BAU_predictions.csv", index=False)
    df_scen.to_csv(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\CSV\Scenario_predictions.csv", index=False)
    print("✅ CSVs saved for BAU and Scenario")

    return df_bau, df_scen

# --- Run everything ---
correlation()
scenario()
df_bau, df_scen = run_predictions()