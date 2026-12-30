
from pathlib import Path
import pandas as pd

# Get the project directory
BASE_DIR = Path(__file__).resolve().parent

# Dataset path
DATA = BASE_DIR / "WA_Fn-UseC_-Telco-Customer-Churn.csv"


def load_data():
    # Check if dataset exists
    if not DATA.exists():
        raise FileNotFoundError(
            f"Dataset file not found: {DATA}"
        )

    # Load dataset
    df = pd.read_csv(DATA)

    # Clean TotalCharges column
    df["TotalCharges"] = pd.to_numeric(
        df["TotalCharges"], errors="coerce"
    ).fillna(0)

    # Create churn flag
    df["churn_flag"] = (
        df["Churn"] == "Yes"
    ).astype(int)

    # Convert SeniorCitizen values
    df["SeniorCitizen"] = df["SeniorCitizen"].map({
        0: "No",
        1: "Yes"
    })

    # Create tenure groups
    df["tenure_group"] = pd.cut(
        df["tenure"],
        bins=[-1, 12, 24, 48, 72],
        labels=["0-12", "13-24", "25-48", "49-72"]
    ).astype(str)

    return df
