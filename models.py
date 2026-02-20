from dataclasses import dataclass, asdict
from typing import List
import time


@dataclass
class Evidence:
    claim: str
    evidence: str
    source_url: str
    claim_type: str  # risk | benefit
    angle: str       # data_quality | bias | evaluation
    confidence: float
    credibility: float


class AgentState:
    def __init__(self, prompt: str):
        self.prompt = prompt
        self.plan = None
        self.search_results = []
        self.documents = []
        self.evidence: List[Evidence] = []
        self.trace = []
        self.start_time = time.time()

    def log(self, step: str, info: str):
        self.trace.append({
            "step": step,
            "info": info,
            "timestamp": time.time()
        })

    def summary(self):
        return {
            "total_time_s": round(time.time() - self.start_time, 2),
            "search_results": len(self.search_results),
            "documents_scraped": len(self.documents),
            "evidence_items": len(self.evidence),
            "trace_steps": len(self.trace)
        }
