"""Unit tests for the server's tool, resource, and prompt functions.

The MCPServer decorators return the original functions, so they can be
called directly without starting a server.
"""

import copy
import json

import pytest

import server
from server import (
    PROGRAMS,
    ai_policy,
    cost_per_beneficiary,
    get_program_metrics,
    impact_report,
    program_data,
)


# --- cost_per_beneficiary: normal inputs -----------------------------------

@pytest.mark.parametrize(
    ("expenses", "beneficiaries", "expected"),
    [
        (12000, 300, 40.0),
        (15000, 500, 30.0),
        (100, 1, 100.0),
        (2500.50, 10, 250.05),
        (1_000_000, 3, 333333.33),
    ],
)
def test_cost_per_beneficiary_normal(expenses, beneficiaries, expected):
    assert cost_per_beneficiary(expenses, beneficiaries) == expected


def test_cost_per_beneficiary_returns_float():
    assert isinstance(cost_per_beneficiary(12000, 300), float)


# --- cost_per_beneficiary: calculation accuracy / rounding -----------------

@pytest.mark.parametrize(
    ("expenses", "beneficiaries", "expected"),
    [
        (10, 3, 3.33),      # 3.333... rounds down
        (20, 3, 6.67),      # 6.666... rounds up
        (1, 7, 0.14),       # 0.142857...
        (1, 3, 0.33),
        (99.99, 1, 99.99),
    ],
)
def test_cost_per_beneficiary_rounds_to_two_decimals(
    expenses, beneficiaries, expected
):
    assert cost_per_beneficiary(expenses, beneficiaries) == expected


@pytest.mark.parametrize(
    ("expenses", "beneficiaries"),
    [(10, 3), (12345.678, 91), (7, 13), (0.01, 1)],
)
def test_cost_per_beneficiary_matches_reference_calculation(
    expenses, beneficiaries
):
    result = cost_per_beneficiary(expenses, beneficiaries)
    assert result == pytest.approx(expenses / beneficiaries, abs=0.005)
    assert result == round(result, 2)


# --- cost_per_beneficiary: edge cases --------------------------------------

def test_cost_per_beneficiary_zero_expenses_is_allowed():
    assert cost_per_beneficiary(0, 10) == 0.0


def test_cost_per_beneficiary_single_beneficiary():
    assert cost_per_beneficiary(500, 1) == 500.0


def test_cost_per_beneficiary_tiny_result_rounds_to_zero():
    assert cost_per_beneficiary(1, 1000) == 0.0


def test_cost_per_beneficiary_large_values():
    assert cost_per_beneficiary(10**12, 10**6) == 1_000_000.0


# --- cost_per_beneficiary: invalid inputs ----------------------------------

@pytest.mark.parametrize(
    ("expenses", "beneficiaries"),
    [
        (-1, 10),        # negative expenses
        (-0.01, 10),     # barely negative expenses
        (100, 0),        # zero beneficiaries (would divide by zero)
        (100, -5),       # negative beneficiaries
        (-100, -5),      # both invalid
        (0, 0),          # zero expenses is fine, zero beneficiaries is not
    ],
)
def test_cost_per_beneficiary_invalid_inputs_raise(expenses, beneficiaries):
    with pytest.raises(ValueError, match="Invalid program data."):
        cost_per_beneficiary(expenses, beneficiaries)


# --- get_program_metrics: known programs -----------------------------------

def test_get_program_metrics_education():
    assert get_program_metrics("education") == {
        "beneficiaries": 300,
        "expenses": 12000,
        "volunteer_hours": 450,
        "cost_per_beneficiary": 40.0,
    }


def test_get_program_metrics_food_assistance():
    assert get_program_metrics("food_assistance") == {
        "beneficiaries": 500,
        "expenses": 15000,
        "volunteer_hours": 600,
        "cost_per_beneficiary": 30.0,
    }


@pytest.mark.parametrize("program", sorted(PROGRAMS))
def test_get_program_metrics_includes_all_source_fields(program):
    result = get_program_metrics(program)
    for key, value in PROGRAMS[program].items():
        assert result[key] == value


@pytest.mark.parametrize("program", sorted(PROGRAMS))
def test_get_program_metrics_consistent_with_cost_tool(program):
    data = PROGRAMS[program]
    expected = cost_per_beneficiary(data["expenses"], data["beneficiaries"])
    assert get_program_metrics(program)["cost_per_beneficiary"] == expected


def test_get_program_metrics_does_not_mutate_source_data():
    before = copy.deepcopy(PROGRAMS)
    result = get_program_metrics("education")
    result["expenses"] = 0
    assert PROGRAMS == before
    assert "cost_per_beneficiary" not in PROGRAMS["education"]


def test_get_program_metrics_reflects_rounding(monkeypatch):
    monkeypatch.setitem(
        server.PROGRAMS,
        "test_program",
        {"beneficiaries": 3, "expenses": 10, "volunteer_hours": 0},
    )
    assert get_program_metrics("test_program")["cost_per_beneficiary"] == 3.33


# --- get_program_metrics: unknown programs ---------------------------------

@pytest.mark.parametrize(
    "program",
    [
        "healthcare",
        "",
        "Education",          # lookup is case-sensitive
        "EDUCATION",
        " education",         # no whitespace trimming
        "education ",
        "food assistance",    # space instead of underscore
        "food-assistance",
    ],
)
def test_get_program_metrics_unknown_program_raises(program):
    with pytest.raises(ValueError, match="Program not found."):
        get_program_metrics(program)


# --- resources -------------------------------------------------------------

def test_program_data_is_valid_json_matching_programs():
    assert json.loads(program_data()) == PROGRAMS


def test_ai_policy_contains_core_principles():
    policy = ai_policy()
    for phrase in (
        "Protect confidential information",
        "Verify AI-generated calculations",
        "Require human approval before publishing",
        "Never fabricate impact metrics",
    ):
        assert phrase in policy


# --- prompt ----------------------------------------------------------------

def test_impact_report_includes_program_name():
    assert "Prepare an impact report for education." in impact_report(
        "education"
    )


def test_impact_report_requests_required_sections():
    text = impact_report("food_assistance")
    for phrase in (
        "beneficiaries",
        "expenses",
        "volunteer hours",
        "cost per beneficiary",
        "data limitations",
        "require human review",
    ):
        assert phrase in text
