import pandas as pd
import numpy as np
from sklearn import linear_model
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt

#Import the newly made csv's

df_bau = pd.read_csv(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\CSV\BAU_predictions.csv")
df_scen = pd.read_csv(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\CSV\Scenario_predictions.csv")
df_Scenario = pd.read_csv(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\CSV\scenario.csv")


# Plot BAU and Conditional Trends
def trend_analysis():
    # Plot Energy
    plt.figure(figsize=(10,6))
    plt.plot(df_bau["Year"], df_bau["Renewable"], label="Businesss as Usual: Renewable", color="green", linestyle="--")
    plt.plot(df_bau["Year"], df_bau["Non - Renewable"], label="Businesss as Usual: Non-Renewable", color="red", linestyle="--")
    plt.plot(df_scen["Year"], df_scen["Renewable_Scenario"], label="Scenario Renewable", color="green")
    plt.plot(df_scen["Year"], df_scen["NonRenewable_Scenario"], label="Scenario Non-Renewable", color="red")
    plt.xlabel("Year")
    plt.ylabel("Energy (TWh)")
    plt.title("Energy Consumption: Businesss as Usual vs Scenario")
    plt.legend()
    plt.grid(True)
    plt.savefig(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\Charts\Energy_BAU_vs_Scenario.png", dpi=300, bbox_inches="tight")

    # Plot Emissions
    plt.figure(figsize=(10,6))
    plt.plot(df_bau["Year"], df_bau["Emissions"], label="Businesss as Usual: Emissions", color="blue", linestyle="--")
    plt.plot(df_scen["Year"], df_scen["Emissions_Scenario"], label="Scenario Emissions", color="blue")
    plt.xlabel("Year")
    plt.ylabel("Emissions (Tonnes)")
    plt.title("Carbon Emissions: Businesss as Usual vs Scenario")
    plt.legend()
    plt.grid(True)
    plt.savefig(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\Charts\Emissions_BAU_vs_Scenario.png", dpi=300, bbox_inches="tight")

    print("PNG's saved!")

# Scenario Comparison
def scenario_Comparison():
    #Total Value
    total = 28.447166
    df_Scenario["Reduction"] = [total - x for x in df_Scenario["Final Emissions (tonnes CO₂)"]]  
    
    # Plot
    plt.figure(figsize=(15,9))
    # Stacked bars
    plt.bar(df_Scenario["Replacement (%)"], df_Scenario["Final Emissions (tonnes CO₂)"], color="skyblue", label="Final Emissions", width=8)
    plt.bar(df_Scenario["Replacement (%)"], df_Scenario["Reduction"], bottom=df_Scenario["Final Emissions (tonnes CO₂)"], color="orange", label="Reduction", width=8)

    # Labels and title
    plt.xlabel("Replacement (%)")
    plt.ylabel("Tonnes CO₂")
    plt.title("Uniform Stacked Bar Chart: Final Emissions vs Reduction")
    plt.xticks(df_Scenario["Replacement (%)"])
    plt.ylim(0, total * 1.05)  # a little extra space at top
    plt.legend()
    plt.grid(axis='y', linestyle='--', alpha=0.7)

    plt.savefig(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\Charts\scenario_Comparison.png", dpi=300, bbox_inches="tight")
    print("PNG's Saved")

#Future Energy Shares
def future_share_subplots():
    # Filtering data
    df_three_decades_scenario = df_scen[df_scen["Year"] == 2053]
    df_three_decades_bau = df_bau[df_bau["Year"] == 2025] 
    
    # Values
    values_scenario = [
        df_three_decades_scenario["Renewable_Scenario"].values[0], 
        df_three_decades_scenario["NonRenewable_Scenario"].values[0]
    ]
    
    values_bau = [
        df_three_decades_bau["Renewable"].values[0], 
        df_three_decades_bau["Non - Renewable"].values[0]
    ]
    
    labels = ["Renewable", "Non-Renewable"]
    colors = ['skyblue', 'orange']
    
    # Subplots
    fig, axes = plt.subplots(1, 2, figsize=(12,6))
    
    # Scenario Pie
    axes[0].pie(
        values_scenario,
        labels=labels,
        autopct='%1.1f%%',
        startangle=90,
        colors=colors
    )
    axes[0].set_title("Scenario 2053")
    
    # BAU Pie
    axes[1].pie(
        values_bau,
        labels=labels,
        autopct='%1.1f%%',
        startangle=90,
        colors=colors
    )
    axes[1].set_title("BAU 2025")
    
    plt.suptitle("Energy Share Comparison: Scenario vs BAU", fontsize=16)
    plt.savefig(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\Charts\shares_bau_scenario", dpi=300, bbox_inches="tight")
    print("PNG's Saved")

trend_analysis()
scenario_Comparison()
future_share_subplots()



