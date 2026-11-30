
import json
from mcp.server import MCPServer

mcp = MCPServer("Nonprofit Impact Assistant")

PROGRAMS = {
    "education": {
        "beneficiaries": 300,
        "expenses": 12000,
        "volunteer_hours": 450
    },
    "food_assistance": {
        "beneficiaries": 500,
        "expenses": 15000,
        "volunteer_hours": 600
    }
}


@mcp.tool()
def cost_per_beneficiary(
    expenses: float, beneficiaries: int
) -> float:
    """Calculate program cost per beneficiary."""
    if expenses < 0 or beneficiaries <= 0:
        raise ValueError("Invalid program data.")

    return round(expenses / beneficiaries, 2)


@mcp.tool()
def get_program_metrics(program: str) -> dict:
    """Retrieve nonprofit program metrics."""
    if program not in PROGRAMS:
        raise ValueError("Program not found.")

    data = PROGRAMS[program]

    return {
        **data,
        "cost_per_beneficiary": round(
            data["expenses"] / data["beneficiaries"], 2
        )
    }


@mcp.resource("nonprofit://programs")
def program_data() -> str:
    """Retrieve synthetic program data."""
    return json.dumps(PROGRAMS, indent=2)


@mcp.resource("nonprofit://ai-policy")
def ai_policy() -> str:
    """Retrieve responsible AI policy."""
    return """
    - Protect confidential information.
    - Verify AI-generated calculations.
    - Require human approval before publishing.
    - Never fabricate impact metrics.
    """


@mcp.prompt()
def impact_report(program: str) -> str:
    """Create an impact reporting prompt."""
    return f"""
    Prepare an impact report for {program}.
    Include beneficiaries, expenses, volunteer hours,
    cost per beneficiary, and data limitations.
    Use verified data and require human review.
    """
