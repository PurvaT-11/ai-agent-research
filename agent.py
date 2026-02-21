from modules.planner import generate_plan
from tools.search import search_web
from tools.scraper import scrape
from modules.extractor import extract_claims
from modules.report import generate_report
from models import AgentState
from guardrails import validate_prompt



def deduplicate_evidence(evidence_list):
    seen = set()
    unique = []

    for e in evidence_list:
        normalized = e.claim.lower().strip()
        if normalized not in seen:
            seen.add(normalized)
            unique.append(e)

    return unique


"""
AI Research Agent
Pipeline:
Planner → Search → Scrape → Extract → Deduplicate → Rank → Synthesize → Report
"""



def run_agent(prompt: str):

    validate_prompt(prompt)

    state = AgentState(prompt)

    # Planning
    state.log("planner", "Generating research plan")
    plan = generate_plan(prompt)
    state.plan = plan

    # Search
    for angle in plan["angles"]:
        query = angle["search_query"]
        results = search_web(query)

        state.search_results.extend(results)
        state.log("search", f"{query} → {len(results)} results")

    # Deduplicate URLs
    seen = set()
    unique_results = []
    for r in state.search_results:
        if r["url"] not in seen:
            seen.add(r["url"])
            unique_results.append(r)

    state.search_results = unique_results

    # Scrape (limit to top 5)
    from utils import simple_relevance_score

    RELEVANCE_THRESHOLD = 0.10  # slightly lower for robustness

    filtered_results = []

    for r in state.search_results:
        snippet = r.get("content", "") or ""
        score = simple_relevance_score(prompt, snippet)

        if score >= RELEVANCE_THRESHOLD:
            r["relevance_score"] = score
            filtered_results.append(r)

    # Fallback: if nothing passed threshold, use original results
    if not filtered_results:
        filtered_results = state.search_results
        for r in filtered_results:
            r["relevance_score"] = 0.0

    # Sort safely
    filtered_results.sort(
        key=lambda x: x.get("relevance_score", 0),
        reverse=True
    )

    # Limit to top 5
    for result in filtered_results[:5]:
        doc = scrape(result["url"])
        state.documents.append(doc)
        state.log(
            "scraper",
            f"Scraped {result['url']} (relevance={result.get('relevance_score', 0):.2f})"
        )




    # Extract
    for doc in state.documents:
        if doc.get("text"):
            evidence_items = extract_claims(doc, prompt)
            state.evidence.extend(evidence_items)

    # Deduplicate claims
    state.evidence = deduplicate_evidence(state.evidence)

    # Sort by epistemic strength (credibility * confidence)
    state.evidence.sort(
        key=lambda e: e.credibility * e.confidence,
        reverse=True
    )

    state.log("extractor", f"{len(state.evidence)} claims after deduplication")

    print("Total documents scraped:", len(state.documents))
    print("Total evidence extracted:", len(state.evidence))
    print("Angles found:", list(set(e.angle for e in state.evidence)))


    # Report
    report = generate_report(prompt, state.evidence)
    state.log("report", "Report generated")

    return report, state
