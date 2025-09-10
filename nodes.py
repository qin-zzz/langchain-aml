import asyncio
import re
from typing import TypedDict, List, Optional

from config import *
from utils import *

class AMLState(TypedDict):
    transaction: dict
    customer: dict
    risk_score: int
    alerts: List[str]
    investigation: dict
    llm_analysis: dict
    risk_factors: List[str]
    decision_path: List[str]
    reporting_status: Optional[str]
    documents: List[str]
    pep_status: Optional[bool]
    sanction_hits: List[str]
    case_id: Optional[str]
    transaction_count: int

def update_path(state: AMLState, step: str) -> AMLState:
    return {**state, "decision_path": state["decision_path"] + [step]}

async def async_document_analysis(state: AMLState) -> AMLState:
    """Enhanced document analysis with pattern recognition"""
    state = update_path(state, "document_analysis")
    if not state.get("documents"):
        return {**state, "alerts": state["alerts"] + ["MISSING_DOCUMENTS"]}

    analysis = await llm.ainvoke(
        f"""Analyze these documents for AML risks. Respond with RISK CODES from:
        - INVOICE_MISMATCH
        - PHANTOM_SHIPMENT
        - PROHIBITED_GOODS
        - SHELL_COMPANY
        - DARKNET_CONNECTION
        - TRADE_BASED_LAUNDERING

        Documents: {state['documents']}"""
    )

    risk_codes = re.findall(r"[A-Z_]{4,}", analysis.content)
    return {**state,
            "llm_analysis": {**state.get("llm_analysis", {}), "document_risks": risk_codes},
            "risk_factors": state["risk_factors"] + risk_codes}

def document_analysis(state: AMLState) -> AMLState:
    return asyncio.run(async_document_analysis(state))

def geographic_risk_assessment(state: AMLState) -> AMLState:
    """Check all jurisdictions in transaction path"""
    state = update_path(state, "geo_analysis")
    tx = state["transaction"]
    risk_factors = []

    locations = [tx["origin_country"], tx["destination_country"]] + \
                tx.get("intermediate_countries", [])

    for country in locations:
        if country in high_risk_countries:
            risk_factors.append(f"HIGH_RISK_{country}")
        if country in tax_havens:
            risk_factors.append(f"TAX_HAVEN_{country}")

    return {**state, "risk_factors": state["risk_factors"] + risk_factors}

def behavioral_analysis(state: AMLState) -> AMLState:
    """Enhanced structuring detection"""
    state = update_path(state, "behavior_analysis")
    history = state["customer"]["transaction_history"]
    current = state["transaction"]

    # Structuring detection
    recent_txs = [tx for tx in history
                 if (current["timestamp"] - tx["timestamp"]).days < 1]
    recent_txs.append(current)

    structuring_alerts = []
    if len(recent_txs) > 3 and all(tx["amount"] < 10000 for tx in recent_txs):
        structuring_alerts.append("STRUCTURING_PATTERN")
    if len(recent_txs) > 5 and statistics.stdev(tx["amount"] for tx in recent_txs) < 500:
        structuring_alerts.append("UNIFORM_TRANSACTIONS")

    return {**state, "alerts": state["alerts"] + structuring_alerts}

def crypto_risk_analysis(state: AMLState) -> AMLState:
    """Cryptocurrency-specific risk assessment"""
    state = update_path(state, "crypto_analysis")
    if state["transaction"].get("asset_type") != "CRYPTO":
        return state

    details = state["transaction"].get("crypto_details", {})
    risks = []

    if details.get("mixer_used"):
        risks.append("CRYPTO_MIXER")
    if details.get("darknet_market") in darknet_markets:
        risks.append("DARKNET_CONNECTION")
    if details.get("wallet_age_days", 0) < 7:
        risks.append("NEW_WALLET")

    return {**state, "risk_factors": state["risk_factors"] + risks}

def sanctions_screening(state: AMLState) -> AMLState:
    state = update_path(state, "sanctions_check")
    hits = check_sanctions_list(state["transaction"]["parties"])
    return {**state, "sanction_hits": hits}

def pep_screening(state: AMLState) -> AMLState:
    state = update_path(state, "pep_check")
    is_pep = check_pep_database(state["customer"]["name"])
    return {**state, "pep_status": is_pep}

async def async_enhanced_due_diligence(state: AMLState) -> AMLState:
    state = update_path(state, "enhanced_dd")
    analysis = await llm.ainvoke(
        f"""Conduct deep AML investigation. Consider:
        - PEP status: {state['pep_status']}
        - Sanctions hits: {state['sanction_hits']}
        - Risk factors: {state['risk_factors']}
        Provide critical risk indicators in UPPERCASE."""
    )
    critical_risks = re.findall(r"\b[A-Z_]+\b", analysis.content)
    return {**state,
            "risk_factors": state["risk_factors"] + critical_risks,
            "llm_analysis": {**state["llm_analysis"], "edd_report": analysis.content}}

def enhanced_due_diligence(state: AMLState) -> AMLState:
    return asyncio.run(async_enhanced_due_diligence(state))

def risk_scoring(state: AMLState) -> AMLState:
    """Weighted risk scoring"""
    score = 0

    # Critical factors
    score += 40 * len(state["sanction_hits"])
    score += 35 if state["pep_status"] else 0

    # Risk factors
    crypto_risks = len([rf for rf in state["risk_factors"] if "CRYPTO" in rf])
    score += 25 * crypto_risks

    jurisdiction_risks = len([rf for rf in state["risk_factors"] if "HIGH_RISK" in rf])
    score += 20 * jurisdiction_risks

    document_risks = len(state["llm_analysis"].get("document_risks", []))
    score += 15 * document_risks

    # Behavioral alerts
    score += 10 * len(state["alerts"])

    return {**state, "risk_score": min(score, 100)}

def generate_sar(state: AMLState) -> AMLState:
    """SAR generation"""
    state = update_path(state, "sar_generation")
    return {**state,
            "reporting_status": "SAR_FILED",
            "case_id": generate_case_id(),
            "sar_timestamp": datetime.datetime.now()}

def human_review(state: AMLState) -> AMLState:
    """Human review handling"""
    state = update_path(state, "human_review")
    return {**state,
            "review_status": "PENDING",
            "review_deadline": datetime.datetime.now() + datetime.timedelta(hours=24)}


# Conditional Routing
def route_initial_screening(state: AMLState) -> str:
    tx = state["transaction"]
    if tx.get("asset_type") == "CRYPTO":
        return "CRYPTO_TRANSACTION"
    if tx["amount"] > 100000:
        return "LARGE_TRANSACTION"
    if state["customer"]["account_age_days"] < 7:
        return "NEW_ACCOUNT"
    return "STANDARD_FLOW"

def route_crypto_analysis(state: AMLState) -> str:
    if any("CRYPTO" in rf for rf in state["risk_factors"]):
        return "HIGH_RISK_CRYPTO"
    return "NORMAL_CRYPTO"
