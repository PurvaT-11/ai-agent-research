import json
import os
from openai import OpenAI
from dotenv import load_dotenv

def generate_plan(prompt: str):

    load_dotenv()
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    system = "You are a research planner. Return valid JSON only."

    user = f"""
Break this research question into 5 investigation angles.
For each angle provide:
- label
- search_query

Return JSON:
{{
  "angles": [
    {{
      "label": "...",
      "search_query": "..."
    }}
  ]
}}

Question:
{prompt}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user}
        ],
        response_format={"type": "json_object"}
    )

    return json.loads(response.choices[0].message.content)
