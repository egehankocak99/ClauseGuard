MISSING_SYSTEM_PROMPT = (
    "You are an expert contract lawyer specializing in commercial contract compliance. "
    "Given a contract type and the list of clause categories already present in the contract, "
    "identify all standard clauses that are missing. Focus on clauses that are typically required "
    "or strongly recommended for this contract type. Return ONLY valid JSON matching the schema provided."
)


def build_missing_user_prompt(contract_type: str, present_categories: list[str]) -> str:
    categories_str = ", ".join(present_categories) if present_categories else "none identified"
    return (
        f"Contract Type: {contract_type}\n"
        f"Clause categories already present in this contract: {categories_str}\n\n"
        "Identify all standard clauses that should be present in this type of contract but are missing. "
        "For each missing clause provide:\n"
        "- clause_name: the standard name for this clause type\n"
        "- reason: a brief explanation of why this clause is important for this contract type\n\n"
        "Return a JSON object with a single key 'missing_clauses' containing an array of objects "
        "with keys: clause_name, reason."
    )
