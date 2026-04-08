from google import genai
from google.genai import types
from dotenv import load_dotenv
import os
from pydantic import BaseModel
from typing import Literal, List
from tools.preprocess import stats
from tools.check_co_fire import cofire
from tools.check_fast_fire import fast_fire
import pandas as pd
import json

load_dotenv(override=True)
api_key = os.getenv("GEMINI_API_KEY")
model = "gemini-2.5-flash-lite"



class AlertRecommendation(BaseModel):
    alert_name: str
    service: str
    action: Literal["keep", "tune", "merge", "delete"]
    reasoning: str

class Report(BaseModel):
    alerts: List[AlertRecommendation]
    slack_message: str
    
def run(summary, fast_fire, co_fire):
    if api_key:
        print(f"Key loaded! Ends with: ...{api_key[-4:]}")
    else:
        print("No key found in environment.")
    client = genai.Client()
    prompt = f"""You are an experienced reliability engineer analyzing alerts for a reliability engineering team to understand what alerts can be modified or removed, 
as well as what patterns exist between alerts, so you can provide targeted alert hygiene recommendations.
For the interval of time covered by the data uploaded by the team, here are the statistics per alert + service combination: {summary.to_markdown()}.
Here are the frequencies of co-firing for each alert pair: {co_fire.to_markdown()}.
Here are the flap rates (what percentage of alerts resolve within 10 minutes or less) for each alert + service combination: {fast_fire.to_markdown()}.
Analyze this information to see, for each alert + service combination, whether it should be kept as is, modified, merged with another alert, or deleted. 
Provide a brief explanation for each decision. Generate only one recommendation per alert + service combination.

Then provide a short summary of all findings that can be shared in Slack.
"""
    response = client.models.generate_content(
    model=model,
    config=types.GenerateContentConfig(
        system_instruction="Return JSON matching the schema. Be direct and provide justifications for your recommendations.",
        response_mime_type="application/json",
        response_schema=Report,  
    ),
    contents=[prompt]
)
    return Report(**json.loads(response.text))

if __name__ == "__main__":
    df = pd.read_csv('sample_data.csv')
    short = df.head(100)
    short.to_csv('evaluation.csv')
    summary = stats(df)
    major_patterns_cofire = cofire(df)
    major_patterns_fast_fire = fast_fire(df)
    results = run(summary, major_patterns_fast_fire, major_patterns_cofire)
    print(results)
