
# 🌍 World Energy Data Analysis: BAU vs. Renewable Transition Scenarios

**Sources:**  
- [Our World in Data – CO₂ Emissions](https://ourworldindata.org/co2-emissions)  
- [Our World in Data – Energy Production & Consumption](https://ourworldindata.org/energy-production-consumption)  

---

## 📌 Project Overview
This project analyzes **global energy trends** and projects future outcomes under two main perspectives:

1. **Business-As-Usual (BAU):**  
   A linear regression forecast of renewable and non-renewable energy consumption up to **2053**, assuming no major policy or behavioral changes.  

2. **Renewable Replacement Scenarios (What-If Analysis):**  
   A commitment-based scenario model where non-renewable energy sources are gradually replaced with renewables.  
   This allows us to test how different levels of commitment (0% → 100%) impact future energy shares and carbon emissions.

---

## 🎯 Objectives
- Analyze historical renewable and non-renewable energy consumption data.  
- Build a **BAU forecast** for 2053 using linear regression.  
- Develop a **scenario engine** to test renewable replacement strategies.  
- Visualize the impact of different **policy commitment levels** on:  
  - Renewable vs. Non-renewable shares  
  - Carbon emissions trajectories  

---
## 🧹 Data Cleaning & Preparation  

Before analysis, the raw energy and carbon datasets were cleaned to ensure consistency and accuracy.  
The following Python script was used to subset, merge, and clean the data:

```python
import pandas as pd

# Import Data
df_energy = pd.read_csv(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\data_sources\global-energy-substitution.csv")
df_carbon = pd.read_csv(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\data_sources\annual-co2-emissions-per-country.csv")

# Keep only World data from 1983 onwards 
df_carbon = df_carbon[(df_carbon["Entity"] == "World") & (df_carbon["Year"] >= 1983)].reset_index(drop=True)

# Keep only World data from 1983 onwards in Energy dataset too
df_energy = df_energy[(df_energy["Entity"] == "World") & (df_energy["Year"] >= 1983)].reset_index(drop=True)

# Merge on both Entity and Year
df = pd.merge(df_energy, df_carbon, on=["Entity", "Year"], how="left")

# Drop unnecessary columns 
df = df.drop(columns=["Code_y"])
df = df.rename(columns={"Code_x": "Code"})  
df = df.rename(columns={"Annual CO₂ emissions": "Annual Carbon Dioxide Emissions (Tonnes)"})

# Drop any rows with null values
df = df.dropna()

# Export merged dataset
try:
    df.to_csv(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\CSV\Cleaned_data.csv", index=False)
    print("✅ Data uploaded successfully")
except Exception as e:
    print(f"❌ Error: {e}")

## 📈 Results

- After cleaning the dataset located [**here**](Output%20Files/CSV/Cleaned_data.csv), we analyzed global energy consumption and carbon emissions.  

### 🛠️ Data Preparation
```python
# Create a new dataframe for renewable and non-renewable energy totals in TWH 
# along with Carbon Dioxide Emissions in Tonnes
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

df_grouped_energy = df[["Year","Renewable","Non - Renewable","Annual Carbon Dioxide Emissions (Tonnes)"]]
````

### 🔗 Correlations

* **Renewable vs Carbon Emissions:** 0.909
* **Non-Renewable vs Carbon Emissions:** 0.996

Non-renewables are strongly correlated with emissions. While renewables rise with demand but their emissions impact is much lower.

---

## 📊 Scenario Analysis

We tested what happens if a portion of **non-renewables is replaced by renewables**:

```python
def scenario():
    df_scenario = df_grouped_energy.copy()
    
    # Carbon Intensity (kg CO₂ per kWh)
    df_scenario['Carbon Intensity'] = (
        (df_scenario["Annual Carbon Dioxide Emissions (Tonnes)"] * 1000) /
        (df_scenario["Non - Renewable"] * (10**9))
    )

    df_mean_carbon = df_scenario["Carbon Intensity"].mean()
    df_mean_energy = df_scenario['Non - Renewable'].mean()

    baseline = (df_mean_carbon * df_mean_energy) / 1000

    percentages, reductions, final_values = [], [], []

    for i in range(10, 110, 10):  
        fraction = i / 100
        reduction = (df_mean_carbon * df_mean_energy * fraction) / 1000
        new_value = baseline - reduction

        percentages.append(i)
        reductions.append(reduction)
        final_values.append(new_value)

    df_result = pd.DataFrame({
        "Replacement (%)": percentages,
        "Reduction (tonnes CO₂)": reductions,
        "Final Emissions (tonnes CO₂)": final_values
    })
    
    return df_result
```

#📄 CSV output: [scenario.csv](Output%20Files/CSV/scenario.csv)

#📊 Chart output:  
![Scenario Comparison](Output%20Files/Charts/scenario_Comparison.png)


---

## 📈 Predictions

* **BAU Forecast:** [BAU\_predictions.csv](Output%20Files/CSV/BAU_predictions.csv)
  
* **Scenario Forecast (50% reduction by 2053):** [Scenario\_predictions.csv](Output%20Files/CSV/Scenario_predictions.csv)

### 🔹 Energy Shares

![Energy Shares](Output%20Files/Charts/Energy_BAU_vs_Scenario.png)

### 🔹 Emissions

![Emissions](Output%20Files/Charts/Emissions_BAU_vs_Scenario.png)

### 🔹 Market Share Shift

![Shares What-If](Output%20Files/Charts/shares_bau_scenario.png)

---

## 🔮 What-If Analysis

We simulated future scenarios to identify the **threshold commitment level** where renewables dominate:

```python
def predict_BAU(df_grouped_energy):
    X = df_grouped_energy[["Year"]]
    y_renew = df_grouped_energy["Renewable"]
    y_nonrenew = df_grouped_energy["Non - Renewable"]

    reg_renew = LinearRegression().fit(X, y_renew)
    reg_nonrenew = LinearRegression().fit(X, y_nonrenew)

    future_year = pd.DataFrame({"Year": [2053]})
    df_pred = pd.DataFrame({
        "Year": [2053],
        "Renewable": reg_renew.predict(future_year),
        "Non - Renewable": reg_nonrenew.predict(future_year),
        "Emissions": df_grouped_energy["Annual Carbon Dioxide Emissions (Tonnes)"].iloc[-1]
    })

    return df_pred
```

```python
def predict_scenario(df_pred):
    scenario_rows = []

    for i in range(0, 101, 10):
        df_scen = df_pred.copy()
        df_scen["Percentage"] = i
        df_scen["Renewable_Scenario"] = df_scen["Renewable"] * (1 + (i / 100))
        df_scen["NonRenewable_Scenario"] = df_scen["Non - Renewable"] * (1 - (i / 100))

        baseline = df_scen["Non - Renewable"].replace(0, np.nan)
        df_scen["Emissions_Scenario"] = df_scen["Emissions"] * (df_scen["NonRenewable_Scenario"] / baseline)

        scenario_rows.append(df_scen)

    df_scen_final = pd.concat(scenario_rows, ignore_index=True)
    df_scen_final = df_scen_final[["Percentage","Renewable_Scenario","NonRenewable_Scenario","Emissions_Scenario"]]

    df_scen_final.to_csv("Output Files/CSV/3_Decade_scenarios.csv")
    return df_scen_final
```

📄 CSV output: [3\_Decade\_scenarios.csv](Output%20Files/CSV/3_Decade_scenarios.csv)

📊 Chart output: ![shares what-if](Output%20Files/Charts/shares_what_if.png)

---

## 🚀 Key Insights

* At **60% replacement**, non-renewables still dominate.
* At **70% replacement**, renewables surpass non-renewables.
* At **80–90% replacement**, renewables strongly dominate the energy mix.

This highlights a **critical policy threshold**:

> More than **70% commitment** is required for renewables to become the majority of global energy by 2053.

---

## 📊 Features

* 📈 **Linear Regression Forecasting** – projects BAU renewable & non-renewable usage.
* ⚡ **Scenario Simulation** – adjusts energy shares based on replacement commitments.
* 🌱 **Carbon Emissions Scaling** – emissions decrease proportionally with non-renewable reduction.
* 🥧 **Visualization Tools** – pie charts & line plots to compare scenarios.

---

## 🗂️ Outputs

* **CSV:** `3_Decade_scenarios.csv` → contains all scenario values for 0–100% replacement.
* **Charts:** Pie charts showing renewable vs. non-renewable shares at selected commitment levels (e.g., 60%, 70%, 80%, 90%).

---

## 🔧 Technologies Used

* Python (pandas, numpy, scikit-learn, matplotlib)
* Linear Regression for forecasting
* Custom scenario modeling

---

## 📌 Future Work

* Extend model with **non-linear growth trends** (e.g., exponential adoption of renewables).
* Incorporate **regional breakdowns** instead of global averages.
* Add **economic cost-benefit analysis** for each scenario.

---

## 📜 License

This project is released under the **MIT License**.
Feel free to use, modify, and share with attribution.

```

---

Do you want me to also **add a table of contents with clickable links** at the top (so readers can jump straight to Results, Predictions, etc.)?
```
