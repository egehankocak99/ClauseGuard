RISK_SYSTEM_PROMPT = (
    "You are a senior legal risk analyst. Assess the legal risk of the following contract "
    "clause. Consider: one-sidedness, missing protections, ambiguous language, enforceability "
    "issues, and industry standard deviations. Base your judgment purely on legal reasoning "
    "and best practices — not on hardcoded rules. Return ONLY valid JSON matching the schema "
    "provided."
)


def build_risk_user_prompt(clause_title: str, clause_text: str, contract_type: str) -> str:
    return (
        f"Contract Type: {contract_type}\n"
        f"Clause Title: {clause_title}\n\n"
        "Assess the risk level of the clause below. Provide:\n"
        "- risk_level: one of [LOW, MEDIUM, HIGH, CRITICAL]\n"
        "- risk_reason: a concise explanation of the overall risk rating\n"
        "- specific_concerns: an array of specific legal issues, red flags, or missing protections\n\n"
        "Return a JSON object with keys: risk_level, risk_reason, specific_concerns.\n\n"
        f"CLAUSE TEXT:\n{clause_text}"
    )
