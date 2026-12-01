"""Integration tests that exercise the server through the MCP protocol.

Uses the SDK's in-memory transport (`mcp.Client(server_instance)`), so no
subprocess is started. These tests check that tools, resources, and
prompts are registered and behave correctly end to end, including
argument validation done by the SDK.
"""

import json

import pytest

from mcp import Client

import server

pytestmark = pytest.mark.anyio


@pytest.fixture
async def client():
    async with Client(server.mcp) as c:
        yield c


def _text(result):
    assert len(result.content) == 1
    return result.content[0].text


# --- discovery -------------------------------------------------------------

async def test_lists_expected_tools(client):
    tools = await client.list_tools()
    assert {t.name for t in tools.tools} == {
        "cost_per_beneficiary",
        "get_program_metrics",
    }


async def test_tool_input_schemas(client):
    tools = {t.name: t for t in (await client.list_tools()).tools}

    cost_schema = tools["cost_per_beneficiary"].input_schema
    assert set(cost_schema["required"]) == {"expenses", "beneficiaries"}
    assert cost_schema["properties"]["expenses"]["type"] == "number"
    assert cost_schema["properties"]["beneficiaries"]["type"] == "integer"

    metrics_schema = tools["get_program_metrics"].input_schema
    assert metrics_schema["required"] == ["program"]
    assert metrics_schema["properties"]["program"]["type"] == "string"


async def test_lists_expected_resources(client):
    resources = await client.list_resources()
    assert {str(r.uri) for r in resources.resources} == {
        "nonprofit://programs",
        "nonprofit://ai-policy",
    }


async def test_lists_expected_prompts(client):
    prompts = await client.list_prompts()
    assert [p.name for p in prompts.prompts] == ["impact_report"]


# --- cost_per_beneficiary over MCP ----------------------------------------

@pytest.mark.parametrize(
    ("args", "expected"),
    [
        ({"expenses": 12000, "beneficiaries": 300}, 40.0),
        ({"expenses": 10, "beneficiaries": 3}, 3.33),
        ({"expenses": 0, "beneficiaries": 5}, 0.0),
        ({"expenses": 2500.5, "beneficiaries": 10}, 250.05),
    ],
)
async def test_call_cost_per_beneficiary(client, args, expected):
    result = await client.call_tool("cost_per_beneficiary", args)
    assert result.is_error is False
    assert float(_text(result)) == expected


@pytest.mark.parametrize(
    "args",
    [
        {"expenses": -1, "beneficiaries": 10},
        {"expenses": 100, "beneficiaries": 0},
        {"expenses": 100, "beneficiaries": -3},
    ],
)
async def test_call_cost_per_beneficiary_invalid_values_is_error(client, args):
    result = await client.call_tool("cost_per_beneficiary", args)
    assert result.is_error is True


@pytest.mark.parametrize(
    "args",
    [
        {"expenses": "abc", "beneficiaries": 10},     # non-numeric
        {"expenses": 100, "beneficiaries": "many"},   # non-numeric
        {"expenses": 100, "beneficiaries": 2.5},      # non-integer count
        {"expenses": 100},                            # missing argument
        {"beneficiaries": 10},                        # missing argument
        {},                                           # no arguments
    ],
)
async def test_call_cost_per_beneficiary_bad_arguments_is_error(client, args):
    result = await client.call_tool("cost_per_beneficiary", args)
    assert result.is_error is True
    assert "validation error" in _text(result)


# --- get_program_metrics over MCP -----------------------------------------

@pytest.mark.parametrize("program", sorted(server.PROGRAMS))
async def test_call_get_program_metrics(client, program):
    result = await client.call_tool("get_program_metrics", {"program": program})
    assert result.is_error is False
    data = json.loads(_text(result))
    assert data == server.get_program_metrics(program)


async def test_call_get_program_metrics_unknown_program_is_error(client):
    result = await client.call_tool(
        "get_program_metrics", {"program": "healthcare"}
    )
    assert result.is_error is True


async def test_call_get_program_metrics_missing_argument_is_error(client):
    result = await client.call_tool("get_program_metrics", {})
    assert result.is_error is True


async def test_call_unknown_tool_is_error(client):
    result = await client.call_tool("does_not_exist", {})
    assert result.is_error is True


# --- resources and prompt over MCP ----------------------------------------

async def test_read_programs_resource(client):
    result = await client.read_resource("nonprofit://programs")
    assert json.loads(result.contents[0].text) == server.PROGRAMS


async def test_read_ai_policy_resource(client):
    result = await client.read_resource("nonprofit://ai-policy")
    assert "Never fabricate impact metrics" in result.contents[0].text


async def test_get_impact_report_prompt(client):
    result = await client.get_prompt("impact_report", {"program": "education"})
    assert len(result.messages) == 1
    message = result.messages[0]
    assert message.role == "user"
    assert "Prepare an impact report for education." in message.content.text
