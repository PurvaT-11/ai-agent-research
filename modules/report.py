from collections import defaultdict
import re

def split_sentences(text: str):
    return [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]


def generate_synthesis(evidence_list):
    angle_summary = defaultdict(lambda: {"benefits": 0, "risks": 0})

    for e in evidence_list:
        if e.claim_type == "benefit":
            angle_summary[e.angle]["benefits"] += 1
        elif e.claim_type == "risk":
            angle_summary[e.angle]["risks"] += 1

    synthesis = "Across the analyzed sources, "

    for angle, counts in angle_summary.items():
        synthesis += (
            f"{angle.replace('_',' ')} shows "
            f"{counts['benefits']} documented benefits and "
            f"{counts['risks']} documented risks. "
        )

    synthesis += (
        "Overall, synthetic data appears beneficial when high-quality "
        "and carefully validated, but risks increase when fidelity, "
        "bias controls, and evaluation rigor are insufficient."
    )

    return synthesis

#Faithfulness score 
# 
# faithfulness=supporteds​entences/totals​entences

def compute_faithfulness(synthesis: str, evidence_list):
    sentences = split_sentences(synthesis)

    all_claim_text = " ".join(
        [e.claim.lower() + " " + e.evidence.lower() for e in evidence_list]
    )

    supported = 0

    for s in sentences:
        s_tokens = s.lower().split()
        if any(token in all_claim_text for token in s_tokens[:5]):
            supported += 1

    if not sentences:
        return 1.0

    return supported / len(sentences)



def generate_report(prompt, evidence_list):

    md = f"# Research Report\n\n"
    md += f"## Research Question\n{prompt}\n\n"

    angles = list(set(e.angle for e in evidence_list))


    for angle in angles:
        md += f"\n## {angle.replace('_', ' ').title()}\n"

        angle_items = [e for e in evidence_list if e.angle == angle]

        benefits = [e for e in angle_items if e.claim_type == "benefit"]
        risks = [e for e in angle_items if e.claim_type == "risk"]

        if benefits:
            md += "\n### Benefits\n"
            for e in benefits:
                md += f"\n- **Claim:** {e.claim}\n"
                md += f"  - Evidence: {e.evidence}\n"
                md += f"  - Source: {e.source_url}\n"
                md += f"  - Confidence: {e.confidence}\n"

        if risks:
            md += "\n### Risks\n"
            for e in risks:
                md += f"\n- **Claim:** {e.claim}\n"
                md += f"  - Evidence: {e.evidence}\n"
                md += f"  - Source: {e.source_url}\n"
                md += f"  - Confidence: {e.confidence}\n"

    # ---- Final Synthesis ----
    synthesis = generate_synthesis(evidence_list)
    faithfulness = compute_faithfulness(synthesis, evidence_list)

    md += "\n\n---\n"
    md += "\n## Cross-Angle Synthesis\n"
    md += synthesis + "\n"

    md += "\n## Evaluation Metrics\n"
    md += f"- Faithfulness Score: {faithfulness:.2f}\n"
    md += f"- Total Evidence Items: {len(evidence_list)}\n"

    return md
