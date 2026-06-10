import pandas as pd
import os
from datetime import datetime

DATA_FILE = "garden_data.csv"

def save_entry(journal_text: str, mood_analysis: dict) -> None:
    new_row = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "time": datetime.now().strftime("%H:%M"),
        "journal": journal_text,
        "mood_score": mood_analysis.get("mood_score", 0),
        "primary_emotion": mood_analysis.get("primary_emotion", "neutral"),
        "energy_level": mood_analysis.get("energy_level", 0.5),
        "garden_element": mood_analysis.get("garden_element", "daisy"),
        "era_label": mood_analysis.get("era_label", "ordinary day")
    }
    
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE)
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    else:
        df = pd.DataFrame([new_row])
    
    df.to_csv(DATA_FILE, index=False)

def load_entries() -> pd.DataFrame:
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    return pd.DataFrame()

def get_stats(df: pd.DataFrame) -> dict:
    if df.empty:
        return {}
    return {
        "total_days": len(df),
        "avg_mood": round(df["mood_score"].mean(), 2),
        "top_emotion": df["primary_emotion"].mode()[0],
        "best_day": df.loc[df["mood_score"].idxmax(), "date"],
        "hardest_day": df.loc[df["mood_score"].idxmin(), "date"],
        "current_era": df.iloc[-1]["era_label"]
    }