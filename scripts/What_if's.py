import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt

# --- Step 0: Load data ---
df = pd.read_csv(
    r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\CSV\Cleaned_data.csv"
)

# --- Step 1: Compute totals for Renewable and Non-Renewable ---
df["Renewable"] = (
    df["Other renewables (TWh, substituted energy)"]
    + df["Biofuels (TWh, substituted energy)"]
    + df["Solar (TWh, substituted energy)"]
    + df["Wind (TWh, substituted energy)"]
    + df["Hydropower (TWh, substituted energy)"]
)

df["Non - Renewable"] = (
    df["Nuclear (TWh, substituted energy)"]
    + df["Gas (TWh, substituted energy)"]
    + df["Oil (TWh, substituted energy)"]
    + df["Coal (TWh, substituted energy)"]
    + df["Traditional biomass (TWh, substituted energy)"]
)

df_grouped_energy = df[["Year", "Renewable", "Non - Renewable", "Annual Carbon Dioxide Emissions (Tonnes)"]]

# --- Step 2: Predict BAU values for 2053 ---
def predict_BAU(df_grouped_energy):
    X = df_grouped_energy[["Year"]]
    y_renew = df_grouped_energy["Renewable"]
    y_nonrenew = df_grouped_energy["Non - Renewable"]

    # Train linear regression models
    reg_renew = LinearRegression().fit(X, y_renew)
    reg_nonrenew = LinearRegression().fit(X, y_nonrenew)

    # Predict for 2053
    future_year = pd.DataFrame({"Year": [2053]})
    df_pred = pd.DataFrame({
        "Year": [2053],
        "Renewable": reg_renew.predict(future_year),
        "Non - Renewable": reg_nonrenew.predict(future_year),
        "Emissions": df_grouped_energy["Annual Carbon Dioxide Emissions (Tonnes)"].iloc[-1]  # optional
    })

    return df_pred

df_pred = predict_BAU(df_grouped_energy)


# --- Step 3: Scenario Prediction ---
def predict_scenario(df_pred):
    scenario_rows = []

    # Scenario percentages 0% to 100% in 10% steps
    for i in range(0, 101, 10):
        df_scen = df_pred.copy()
        df_scen["Percentage"] = i
        df_scen["Renewable_Scenario"] = df_scen["Renewable"] * (1 + (i / 100))
        df_scen["NonRenewable_Scenario"] = df_scen["Non - Renewable"] * (1 - (i / 100))

        # Adjust emissions proportionally to non-renewable share
        baseline = df_scen["Non - Renewable"].replace(0, np.nan)
        df_scen["Emissions_Scenario"] = df_scen["Emissions"] * (df_scen["NonRenewable_Scenario"] / baseline)

        scenario_rows.append(df_scen)

    # Combine all scenario rows into one DataFrame
    df_scen_final = pd.concat(scenario_rows, ignore_index=True)

    # Keep only relevant columns
    df_scen_final = df_scen_final[["Percentage", "Renewable_Scenario", "NonRenewable_Scenario", "Emissions_Scenario"]]

    #Save as CSV
    df_scen_final.to_csv(r"c:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\CSV\3_Decade_scenarios.csv")
    print("CSV's Saved")
    return df_scen_final
# --- Step 4: Visualization ---
def plot_selected_scenarios(df_scenario, percentages=[60, 70, 80, 90]):
    # Filter only the selected percentages
    df_selected = df_scenario[df_scenario["Percentage"].isin(percentages)]
    
    # Create 2x2 subplots
    fig, axes = plt.subplots(2, 2, figsize=(10, 10))
    axes = axes.flatten()  # flatten for easy iteration
    
    # Pie chart colors
    colors = ["skyblue", "orange"]
    
    for ax, (_, row) in zip(axes, df_selected.iterrows()):
        values = [row["Renewable_Scenario"], row["NonRenewable_Scenario"]]
        ax.pie(
            values,
            labels=None,          # hide individual pie labels
            autopct='%1.1f%%',
            startangle=90,
            colors=colors
        )
        ax.set_title(f"{int(row['Percentage'])}% Scenario", fontsize=12)
    
    # Add a single legend for all pies
    fig.legend(["Renewable", "Non-Renewable"], loc="lower center", ncol=2, fontsize=12)
    
    plt.suptitle("Selected Scenario Energy Share", fontsize=16)
    plt.tight_layout(rect=[0, 0.05, 1, 0.95])  # leave space at bottom for legend
    plt.savefig(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\Charts\shares_what_if.png")
    print("PNG's Saved")
# Call the function
df_scenario = predict_scenario(df_pred)
plot_selected_scenarios(df_scenario)
