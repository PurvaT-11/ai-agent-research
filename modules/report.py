def generate_report(prompt, evidence_list):

    md = f"# Research Report\n\n"
    md += f"## Research Question\n{prompt}\n\n"

    angles = ["data_quality", "bias", "evaluation"]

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

    return md
