from openai import OpenAI
from dotenv import load_dotenv
import os
import json

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def analyze_mood(journal_entry: str) -> dict:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": """You are an empathetic mood analyzer. 
                Analyze the journal entry and return ONLY a JSON object with:
                - mood_score: float between -1.0 (very negative) and 1.0 (very positive)
                - primary_emotion: single word (e.g. hopeful, anxious, joyful, melancholic)
                - energy_level: float between 0.0 (exhausted) and 1.0 (energetic)  
                - garden_element: one of [sunflower, rose, daisy, willow, rain, storm, rainbow, mushroom, cherry_blossom]
                - era_label: a 2-4 word poetic label for this day (e.g. "quiet healing phase", "chaotic but alive")
                Return ONLY valid JSON, no extra text."""
            },
            {
                "role": "user",
                "content": f"Journal entry: {journal_entry}"
            }
        ]
    )
    
    result = json.loads(response.choices[0].message.content)
    return result