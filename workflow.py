from langgraph.graph import StateGraph, END

from nodes import *

def analyze(transaction: dict, customer: dict):
    """Execute AML workflow with formatted output"""
    initial_state = AMLState(
        transaction=transaction,
        customer=customer,
        risk_score=0,
        alerts=[],
        investigation={},
        llm_analysis={},
        risk_factors=[],
        decision_path=[],
        documents=transaction.get("documents", []),
        pep_status=None,
        sanction_hits=[],
        case_id=None
    )

    workflow = StateGraph(AMLState)

    nodes = [
        ("initial_screening", lambda s: update_path(s, "start")),
        ("crypto_analysis", crypto_risk_analysis),
        ("geo_analysis", geographic_risk_assessment),
        ("document_check", document_analysis),
        ("behavior_check", behavioral_analysis),
        ("sanctions_check", sanctions_screening),
        ("pep_check", pep_screening),
        ("edd", enhanced_due_diligence),
        ("score_risk", risk_scoring),
        ("generate_sar", generate_sar),
        ("human_review", human_review),
    ]

    for name, func in nodes:
        workflow.add_node(name, func)

    workflow.set_entry_point("initial_screening")

    # edge configuration
    workflow.add_conditional_edges(
        "initial_screening",
        route_initial_screening,
        {
            "CRYPTO_TRANSACTION": "crypto_analysis",
            "LARGE_TRANSACTION": "geo_analysis",
            "NEW_ACCOUNT": "edd",
            "STANDARD_FLOW": "document_check"
        }
    )

    workflow.add_conditional_edges(
        "crypto_analysis",
        route_crypto_analysis,
        {
            "HIGH_RISK_CRYPTO": "edd",
            "NORMAL_CRYPTO": "document_check"
        }
    )

    workflow.add_conditional_edges(
        "sanctions_check",
        lambda s: "SANCTION_HIT" if s["sanction_hits"] else "NO_HIT",
        {"SANCTION_HIT": "generate_sar", "NO_HIT": "pep_check"}
    )

    workflow.add_conditional_edges(
        "pep_check",
        lambda s: "PEP_FOUND" if s["pep_status"] else "NO_PEP",
        {"PEP_FOUND": "edd", "NO_PEP": "score_risk"}
    )

    workflow.add_conditional_edges(
        "score_risk",
        lambda s: "HIGH_RISK" if s["risk_score"] >= 65 else "LOW_RISK",
        {"HIGH_RISK": "generate_sar", "LOW_RISK": "human_review"}
    )

    # Connect remaining edges
    workflow.add_edge("geo_analysis", "document_check")
    workflow.add_edge("document_check", "behavior_check")
    workflow.add_edge("behavior_check", "sanctions_check")
    workflow.add_edge("edd", "score_risk")
    workflow.add_edge("generate_sar", END)
    workflow.add_edge("human_review", END)

    app = workflow.compile()

    result = app.invoke(initial_state)

    print(f"Final Risk Score: {result['risk_score']}/100")
    print(f"Decision Path: {' → '.join(result['decision_path'])}")

    if result["alerts"]:
        print("\n🚨 Triggered Alerts:")
        for alert in set(result["alerts"]):
            print(f"- {alert}")

    if result["llm_analysis"]:
        print("\n🔍 LLM Analysis Findings:")
        for key, value in result["llm_analysis"].items():
            print(f"{key.replace('_', ' ').title()}:")
            print(f"  {value}\n")

    if result.get("reporting_status") == "SAR_FILED":
        print(f"\n📄 SAR Generated: {result['case_id']}")

    if "human_review" in result["decision_path"]:
        print("\n⚠️  Requires Human Review")
        print(f"   Deadline: {result.get('review_deadline', 'N/A')}")