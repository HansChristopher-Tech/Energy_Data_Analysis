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

#Drop any rows with null values
df = df.dropna()

# Export merged dataset
try:
    df.to_csv(r"C:\Users\Hans Christopher\Documents\DATA ANALYST TOOLS\PYTHON\Worl Energy Data Analysis\Output Files\CSV\Cleaned_data.csv", index=False)
    print("✅ Data uploaded successfully")
except Exception as e:
    print(f"❌ Error: {e}")