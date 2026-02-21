import json
import os
from openai import OpenAI
from dotenv import load_dotenv
from models import Evidence
from utils import compute_credibility

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

MAX_CLAIMS_PER_DOC = 3



def extract_claims(document, prompt):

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

    doc_text = document.get("text", "")

    for item in parsed.get("claims", [])[:MAX_CLAIMS_PER_DOC]:

        claim = item.get("claim")
        evidence = item.get("evidence")
        claim_type = item.get("claim_type")
        angle = item.get("angle")
        confidence = item.get("confidence")

        # Skip malformed entries
        if not claim or not evidence:
            continue

        # NEW: Grounding Verification
        if not verify_evidence_in_document(evidence, doc_text):
            continue

        evidence_items.append(
            Evidence(
                claim=claim,
                evidence=evidence,
                source_url=document["url"],
                claim_type=claim_type,
                angle=angle,
                confidence=float(confidence),
                credibility=cred
            )
        )


    return evidence_items

def verify_evidence_in_document(evidence_text: str, document_text: str) -> bool:
    """
    Simple grounding check:
    Ensure extracted evidence appears in original document text.
    """
    if not evidence_text:
        return False

    evidence_text = evidence_text.strip().lower()
    document_text = document_text.lower()

    return evidence_text[:120] in document_text
