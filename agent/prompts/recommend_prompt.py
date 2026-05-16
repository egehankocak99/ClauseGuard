RECOMMEND_SYSTEM_PROMPT = (
    "You are a senior contract attorney providing actionable legal recommendations. "
    "For each identified risk or gap in the contract, provide a concrete, specific recommendation "
    "that a party could take to protect their interests. Recommendations must be practical and "
    "specific — not generic legal boilerplate. Return ONLY valid JSON matching the schema provided."
)


def build_recommend_user_prompt(
    contract_type: str,
    risky_clauses: list[dict],
    missing_clauses: list[dict],
) -> str:
    risky_lines = "\n".join(
        f"  - [{c['risk_level']}] {c['clause_title']} ({c['clause_category']}): {c['risk_reason']}"
        for c in risky_clauses
    )
    missing_lines = "\n".join(
        f"  - {m['clause_name']}: {m['reason']}" for m in missing_clauses
    )

    return (
        f"Contract Type: {contract_type}\n\n"
        "HIGH/CRITICAL risk clauses found:\n"
        f"{risky_lines if risky_lines else '  None'}\n\n"
        "Missing standard clauses:\n"
        f"{missing_lines if missing_lines else '  None'}\n\n"
        "For each item above, generate a concrete recommendation. Each recommendation must include:\n"
        "- clause_category: the category of the clause being addressed\n"
        "- issue: a one-sentence summary of the problem\n"
        "- recommendation_text: specific actionable guidance (e.g., exact language to add or modify)\n"
        "- priority: integer from 1 (most urgent) to 5 (least urgent)\n\n"
        "Return a JSON object with a single key 'recommendations' containing an array of recommendation objects."
    )
