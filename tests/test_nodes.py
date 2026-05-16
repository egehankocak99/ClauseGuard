from __future__ import annotations

import sys
import os
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from ingestion.preprocessor import clean_contract_text, detect_sections, chunk_text
from schemas.clause import Clause, ClauseCategory, RiskLevel
from schemas.report import Recommendation, ClauseAnalysis, RiskReport


def test_clean_contract_text_removes_extra_whitespace():
    raw = "This is  a contract.\n\n\n\nWith extra  spaces."
    cleaned = clean_contract_text(raw)
    assert "  " not in cleaned
    assert "\n\n\n" not in cleaned


def test_clean_contract_text_strips():
    raw = "\n\n  Some text.  \n\n"
    assert clean_contract_text(raw) == "Some text."


def test_detect_sections_returns_list():
    text = "1. INTRODUCTION\nThis is the intro.\n\n2. PAYMENT TERMS\nAll fees are due."
    sections = detect_sections(text)
    assert isinstance(sections, list)
    assert len(sections) >= 1


def test_chunk_text_single_chunk():
    text = "Short contract text."
    chunks = chunk_text(text, max_chars=500)
    assert len(chunks) == 1
    assert chunks[0] == text


def test_chunk_text_splits_large_text():
    text = ("paragraph content. " * 100 + "\n\n") * 20
    chunks = chunk_text(text, max_chars=500)
    assert len(chunks) > 1
    for chunk in chunks:
        assert len(chunk) <= 600


def test_clause_model_valid():
    clause = Clause(
        category=ClauseCategory.LIABILITY,
        title="Limitation of Liability",
        text="Neither party shall be liable for indirect damages.",
        page_reference="Section 7",
    )
    assert clause.category == ClauseCategory.LIABILITY
    assert clause.page_reference == "Section 7"


def test_clause_model_optional_page_ref():
    clause = Clause(
        category=ClauseCategory.TERMINATION,
        title="Termination for Cause",
        text="Either party may terminate with 30 days notice.",
    )
    assert clause.page_reference is None


def test_recommendation_model():
    rec = Recommendation(
        clause_category="Liability",
        issue="No liability cap specified",
        recommendation_text="Add a liability cap equal to 12 months of fees.",
        priority=1,
    )
    assert rec.priority == 1


def test_risk_level_ordering():
    levels = [RiskLevel.LOW, RiskLevel.MEDIUM, RiskLevel.HIGH, RiskLevel.CRITICAL]
    assert all(isinstance(l, RiskLevel) for l in levels)


def test_clause_analysis_model():
    clause = Clause(
        category=ClauseCategory.INDEMNIFICATION,
        title="Indemnification",
        text="Customer indemnifies Provider for all claims.",
    )
    analysis = ClauseAnalysis(
        clause=clause,
        risk_level=RiskLevel.HIGH,
        risk_reason="One-sided indemnification clause.",
        specific_concerns=["No mutual indemnification", "No carve-outs"],
        recommendation=None,
    )
    assert analysis.risk_level == RiskLevel.HIGH
    assert len(analysis.specific_concerns) == 2
