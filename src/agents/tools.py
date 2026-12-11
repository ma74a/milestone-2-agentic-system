from langchain_core.tools import tool

from pathlib import Path
import json
from typing import List, Dict
import re

from core.rules import (
    compute_financial_metrics,
    evaluate_signoff_requirements,
    get_doa_tier
)
from infra.congif import get_settings

MAX_WEB_SEARCH_CHARS=1000

def load_policies(policies_path: Path | None=None) -> List[Dict]:
    """load corporate policies from json"""
    path = policies_path or get_settings().policies_path

    with open(policies_path, 'r') as f:
        return json.load(f)


def search_policies_text(
    topic: str,
    policies_path: Path | None = None
) -> str:
    """Match a topic query against policies.json and return readable clauses"""
    policies = load_policies(policies_path=policies_path)
    tokens = {
        word.lower()
        for word in re.findall(r"\b\w+\b", topic)
        if len(word) > 2
    }

    scored = []
    for policy in policies:
        haystack = ' '.join(
            [
                policy.get("topic", ""),
                policy.get("rule", ""),
                ' '.join(policy.get("clauses", []))
            ]
        ).lower()

        hits = sum(1 for tok in tokens if tok in haystack)
        if hits > 0:
            scored.append((hits, policy))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    top_items = [item for _, item in scored[:3]] or policies[:3]
    lines = [
        (
            f"[{policy['id']}] {policy['topic']} - "
            f"{policy['rule']}\n"
            + "\n".join(policy.get("clauses", []))
        )
        for policy in top_items
    ]

    return "\n".join(lines)

@tool
def check_policy(topic: str, ) -> str:
    """look up internal delegation of autorty and regularity complaince tools"""
    return search_policies_text(topic=topic, )


@tool
def calculate_financials(
    amount: float,
    expected_annual_benefits: float,
    project_years: int,
    discount_rate: float=0.10
) -> str:
    """Calculate excat DOA APPROVAL TIER,
    NVP (10% discount), ROI, PAYBACK MONTHS"""
    metrics = compute_financial_metrics(
        amount=amount,
        expected_annual_benefits=expected_annual_benefits,
        project_years=project_years
    )
    doa_tier = get_doa_tier(amount=amount)

    return json.dump({"doa_tier": doa_tier, **metrics}, indent=2)


@tool
def search_web(query: str) -> str:
    """search web for vendor reputation, SaaS complaince or marketing pricing"""
    try:
        from ddgs import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
        if not results:
            return f"NO results for {query}"
        formatted = [
            (
                f"- {r.get('title', 'Result')}: "
                f"{r.get('body', '')} "
                f"URL: {r.get('href', '')}"
            )
            for r in results
        ]

        return "\n".join(formatted)[:MAX_WEB_SEARCH_CHARS]

    except Exception as e:
        return f"Error during web search: {str(e)}"
