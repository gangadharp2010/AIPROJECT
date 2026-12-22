from typing import TypedDict, Any
from langgraph.graph import StateGraph, END

class AssessmentState(TypedDict, total=False):
    claim: dict[str, Any]
    damage: dict[str, Any]
    policy: dict[str, Any]
    fraud: dict[str, Any]
    estimate: dict[str, Any]
    decision: dict[str, Any]
    errors: list[str]

def damage_agent(state: AssessmentState):
    # Deterministic synthetic output for demo. Replace with a validated CV model.
    description = state["claim"].get("incident_description", "").lower()
    if any(word in description for word in ["front", "bumper", "headlamp"]):
        parts = [
            {"part": "Front bumper", "severity": "moderate", "confidence": 0.86},
            {"part": "Headlamp assembly", "severity": "inspect", "confidence": 0.68},
        ]
    elif any(word in description for word in ["rear", "trunk", "boot"]):
        parts = [{"part": "Rear bumper", "severity": "moderate", "confidence": 0.81}]
    else:
        parts = [{"part": "Exterior panel", "severity": "minor", "confidence": 0.72}]
    return {"damage": {
        "mode": "SIMULATED",
        "findings": parts,
        "possible_hidden_damage": True,
        "limitations": "Photos cannot confirm structural or mechanical damage.",
        "needs_inspection": any(p["severity"] == "inspect" for p in parts)
    }}

def policy_agent(state: AssessmentState):
    # Demo policy rule only. Production must retrieve the exact policy version
    # and apply approved coverage rules in an authoritative service.
    return {"policy": {
        "mode": "SIMULATED",
        "policy_number": state["claim"].get("policy_number"),
        "coverage_signal": "POTENTIALLY_COVERED",
        "deductible": 500,
        "evidence": ["Demo collision-coverage rule matched"],
        "caveat": "Not a policy interpretation or coverage decision."
    }}

def fraud_agent(state: AssessmentState):
    claim = state["claim"]
    signals = []
    if len(claim.get("incident_description", "")) < 35:
        signals.append("Incident description is brief; request more detail.")
    if not claim.get("image_paths"):
        signals.append("No evidence images attached.")
    return {"fraud": {
        "mode": "SIMULATED",
        "risk_level": "REVIEW" if signals else "LOW",
        "risk_score": 0.28 if signals else 0.08,
        "signals": signals,
        "caveat": "Signals are not proof of fraud and must not trigger automatic rejection."
    }}

def estimate_agent(state: AssessmentState):
    # Demo estimate based on a fixed sample catalogue; replace with approved
    # regional parts/labour/tax catalogues and repairer quotes.
    items = []
    total = 0.0
    price_map = {"Front bumper": 420.0, "Headlamp assembly": 680.0,
                 "Rear bumper": 390.0, "Exterior panel": 250.0}
    for finding in state.get("damage", {}).get("findings", []):
        price = price_map.get(finding["part"], 250.0)
        labour = round(price * 0.35, 2)
        items.append({"part": finding["part"], "parts_cost": price, "labour_cost": labour})
        total += price + labour
    deductible = float(state.get("policy", {}).get("deductible", 500))
    return {"estimate": {
        "currency": "USD",
        "line_items": items,
        "gross_estimate": round(total, 2),
        "deductible_demo": deductible,
        "illustrative_net": round(max(total - deductible, 0), 2),
        "mode": "DEMO_CATALOGUE",
        "caveat": "Illustrative only; not a binding repair quote or settlement amount."
    }}

def decision_agent(state: AssessmentState):
    damage = state.get("damage", {})
    fraud = state.get("fraud", {})
    needs_review = (
        damage.get("needs_inspection", False)
        or fraud.get("risk_level") == "REVIEW"
        or damage.get("possible_hidden_damage", False)
    )
    return {"decision": {
        "recommended_route": "HUMAN_ADJUSTER_REVIEW" if needs_review else "STANDARD_REVIEW",
        "auto_approval": False,
        "reason": "Human review is required for uncertainty, evidence validation and any claim decision.",
        "confidence": "NOT_CALIBRATED"
    }}

def build_graph():
    graph = StateGraph(AssessmentState)
    graph.add_node("damage", damage_agent)
    graph.add_node("policy", policy_agent)
    graph.add_node("fraud", fraud_agent)
    graph.add_node("estimate", estimate_agent)
    graph.add_node("decision", decision_agent)
    graph.set_entry_point("damage")
    graph.add_edge("damage", "policy")
    graph.add_edge("policy", "fraud")
    graph.add_edge("fraud", "estimate")
    graph.add_edge("estimate", "decision")
    graph.add_edge("decision", END)
    return graph.compile()

def run_assessment(claim: dict):
    graph = build_graph()
    result = graph.invoke({"claim": claim, "errors": []})
    return {k: result[k] for k in ["damage", "policy", "fraud", "estimate", "decision"]}
