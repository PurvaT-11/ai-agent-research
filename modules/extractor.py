import json
import os
from openai import OpenAI
from dotenv import load_dotenv
from models import Evidence
from utils import compute_credibility



MAX_CLAIMS_PER_DOC = 3


def extract_claims(document, prompt):

    load_dotenv()
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    system = """
You extract high-quality research claims strictly about:
- Using synthetic data to train or fine-tune large language models.

You MUST:
- Focus only on data quality, bias, or evaluation.
- Avoid general LLM productivity or education claims.
- Return at most 3 strong claims.

Return valid JSON only.
"""

    user = f"""
Research Question:
{prompt}

Document Content:
{document["text"][:8000]}

Return JSON format:

{{
  "claims": [
    {{
      "claim": "...",
      "evidence": "...",
      "claim_type": "risk | benefit",
      "angle": "data_quality | bias | evaluation",
      "confidence": 0.85
    }}
  ]
}}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user}
        ],
        response_format={"type": "json_object"}
    )

    parsed = json.loads(response.choices[0].message.content)

    evidence_items = []

    cred = compute_credibility(document["url"])

    for item in parsed.get("claims", [])[:MAX_CLAIMS_PER_DOC]:
        evidence_items.append(
            Evidence(
                claim=item["claim"],
                evidence=item["evidence"],
                source_url=document["url"],
                claim_type=item["claim_type"],
                angle=item["angle"],
                confidence=float(item["confidence"]),
                credibility=cred
            )
        )

    return evidence_items
