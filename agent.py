from modules.planner import generate_plan
from tools.search import search_web
from tools.scraper import scrape
from modules.extractor import extract_claims
from modules.report import generate_report
from models import AgentState


def deduplicate_evidence(evidence_list):
    seen = set()
    unique = []

    for e in evidence_list:
        normalized = e.claim.lower().strip()
        if normalized not in seen:
            seen.add(normalized)
            unique.append(e)

    return unique


def run_agent(prompt: str):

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
    for result in state.search_results[:5]:
        doc = scrape(result["url"])
        state.documents.append(doc)
        state.log("scraper", f"Scraped {result['url']}")

    # Extract
    for doc in state.documents:
        if doc.get("text"):
            evidence_items = extract_claims(doc, prompt)
            state.evidence.extend(evidence_items)

    # Deduplicate claims
    state.evidence = deduplicate_evidence(state.evidence)

    # Sort by epistemic strength
    state.evidence.sort(
        key=lambda e: e.credibility * e.confidence,
        reverse=True
    )

    state.log("extractor", f"{len(state.evidence)} claims after deduplication")

    # Report
    report = generate_report(prompt, state.evidence)
    state.log("report", "Report generated")

    return report, state
