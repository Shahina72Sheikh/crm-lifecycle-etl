
import pandas as pd

files = ["leads", "activities", "opportunities", "orders", "tickets"]

for file in files:
    print("\n==========", file.upper(), "==========")

    data = pd.read_csv("data/raw/" + file + ".csv")

    print("Total Rows:", len(data))
    print("Columns:", list(data.columns))
    print(data.head(3).to_string(index=False))
    print("\nMissing Values:")
    print(data.isnull().sum())
