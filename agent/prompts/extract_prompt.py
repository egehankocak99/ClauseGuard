EXTRACT_SYSTEM_PROMPT = (
    "You are an expert contract lawyer with 20 years of experience reviewing commercial "
    "contracts across all industries. Extract every identifiable clause from the contract "
    "below, categorized by type. Be thorough — do not miss any clause. Return ONLY valid "
    "JSON matching the schema provided."
)


def build_extract_user_prompt(contract_text: str, contract_type: str) -> str:
    return (
        f"Contract Type: {contract_type}\n\n"
        "Extract all clauses from the following contract. For each clause provide:\n"
        "- category: one of [Liability, Termination, Intellectual Property, Payment Terms, "
        "Confidentiality, Dispute Resolution, Governing Law, Indemnification, Force Majeure, "
        "Non-Compete, Data Protection, Warranties, Other]\n"
        "- title: short descriptive label\n"
        "- text: the full verbatim clause text\n"
        "- page_reference: section or page number if identifiable, otherwise null\n\n"
        "Return a JSON object with a single key 'clauses' containing an array of clause objects.\n\n"
        f"CONTRACT TEXT:\n{contract_text}"
    )
