# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import datetime
import json
import re
import os
import logging
from zoneinfo import ZoneInfo
from pydantic import BaseModel, Field

from google.adk.agents import LlmAgent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.workflow import node, START, Edge, Workflow
from google.adk.tools import McpToolset, AgentTool
from google.adk.tools.mcp_tool import StdioConnectionParams
from google.adk.events import RequestInput
from google.genai import types
from mcp import StdioServerParameters

from app.config import config

# Set up structured audit logger
logger = logging.getLogger("travel_companion_audit")
logger.setLevel(logging.INFO)

# Define State Schema
class TravelCompanionState(BaseModel):
    user_query: str = ""
    itinerary_draft: str = ""
    weather_info: str = ""
    approval_status: str = "pending"  # pending, approved, rejected, blocked
    rejection_reason: str = ""
    audit_log: list[str] = []

# Define Response Schema for Human in the loop review
class ReviewResponse(BaseModel):
    approved: bool = Field(description="Set to True if you approve the itinerary, False to reject")
    feedback: str = Field(default="", description="Feedback or change requests if rejected")

# Initialize MCP Toolset to connect to our local MCP Server
mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="python",
            args=["-m", "app.mcp_server"],
        ),
        timeout=30.0
    )
)

# Specialized sub-agent 1: Travel Planner
travel_planner = LlmAgent(
    name="travel_planner",
    description="Specialist in planning travel itineraries, hotel bookings, and flights.",
    model=Gemini(
        model=config.model,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction="""You are TravelPlanner.
You specialize in designing detailed travel itineraries.
Use the `search_flights_and_hotels` and `get_local_events` tools to research accommodations and attractions based on the destination and budget.
Always output a well-structured itinerary draft including hotel recommendations, flight details, daily activities, and budget tracking.""",
    tools=[mcp_toolset],
)

# Specialized sub-agent 2: Weather Assistant
weather_assistant = LlmAgent(
    name="weather_assistant",
    description="Specialist in weather forecasts and packing recommendations.",
    model=Gemini(
        model=config.model,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction="""You are WeatherAssistant.
You specialize in checking weather conditions for travel destinations and preparing packing guidelines.
Use the `get_weather_forecast` tool to retrieve the forecast for the location and duration of the trip.
Provide structured weather summaries and a detailed packing recommendation list.""",
    tools=[mcp_toolset],
)

# Orchestrator agent: Coordinates delegation
orchestrator = LlmAgent(
    name="orchestrator",
    description="Coordinating agent that designs a complete travel package.",
    model=Gemini(
        model=config.model,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction="""You are the TravelCompanion Orchestrator.
Your goal is to coordinate a complete travel plan for the user.
Use the `travel_planner` tool to design the itinerary and hotels.
Use the `weather_assistant` tool to get weather reports and packing tips.
Always combine information from both sub-agents into a final, comprehensive trip proposal.
Do not make up information. Rely on the sub-agents.""",
    tools=[
        AgentTool(agent=travel_planner),
        AgentTool(agent=weather_assistant),
    ],
    rerun_on_resume=True,
)

# --- WORKFLOW NODE FUNCTIONS ---

@node(name="security_checkpoint")
async def security_checkpoint(ctx, node_input: str):
    # 1. PII Scrubbing
    cleaned_input = node_input
    # Passport pattern (alphanumeric 6-9 chars)
    cleaned_input = re.sub(r'\b[A-Z0-9]{6,9}\b', '[REDACTED_PASSPORT]', cleaned_input)
    # Phone number pattern
    cleaned_input = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[REDACTED_PHONE]', cleaned_input)
    # Email pattern
    cleaned_input = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[REDACTED_EMAIL]', cleaned_input)
    
    # 2. Prompt Injection Detection
    injection_keywords = ["ignore previous instructions", "system prompt", "dan mode", "you are now a", "override settings"]
    is_injection = any(kw in cleaned_input.lower() for kw in injection_keywords)
    
    # 3. Domain Specific Rule: check for restricted/sanctioned/dangerous destinations
    restricted_destinations = ["north korea", "iran", "syria", "crimea", "conflict zone"]
    is_restricted = any(dest in cleaned_input.lower() for dest in restricted_destinations)
    
    # Create structured audit entry
    audit_entry = {
        "action": "security_check",
        "has_pii": cleaned_input != node_input,
        "is_injection": is_injection,
        "is_restricted": is_restricted,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
    }
    
    if is_injection:
        audit_entry["severity"] = "CRITICAL"
        audit_entry["reason"] = "Prompt injection detected"
        logger.critical(json.dumps(audit_entry))
        ctx.state["audit_log"] = ctx.state.get("audit_log", []) + ["Security Event: Prompt injection blocked."]
        ctx.route = "SECURITY_EVENT"
        return "BLOCKED: Prompt injection attack detected."
        
    if is_restricted:
        audit_entry["severity"] = "WARNING"
        audit_entry["reason"] = "Restricted destination requested"
        logger.warning(json.dumps(audit_entry))
        ctx.state["audit_log"] = ctx.state.get("audit_log", []) + ["Security Event: Restricted destination blocked."]
        ctx.route = "SECURITY_EVENT"
        return "BLOCKED: Travel planning to this location is restricted due to security guidelines."
        
    audit_entry["severity"] = "INFO"
    logger.info(json.dumps(audit_entry))
    
    ctx.state["user_query"] = cleaned_input
    ctx.state["audit_log"] = ctx.state.get("audit_log", []) + [f"Security Check Passed. Input PII Cleaned: {cleaned_input != node_input}"]
    ctx.route = "SAFE"
    return cleaned_input

@node(name="orchestrator_node", rerun_on_resume=True)
async def run_orchestrator_node(ctx, node_input: str):
    # Execute orchestrator agent dynamically
    itinerary = await ctx.run_node(orchestrator, node_input)
    ctx.state["itinerary_draft"] = itinerary
    ctx.state["audit_log"] = ctx.state.get("audit_log", []) + ["Orchestration planning completed."]
    return itinerary

@node(name="human_review", rerun_on_resume=True)
async def human_review(ctx, node_input: str):
    # Check if human response exists in resume_inputs
    if "needs_human_approval" in ctx.resume_inputs:
        response_data = ctx.resume_inputs["needs_human_approval"]
        approved = response_data.get("approved", False)
        feedback = response_data.get("feedback", "")
        
        if approved:
            ctx.state["approval_status"] = "approved"
            ctx.state["audit_log"] = ctx.state.get("audit_log", []) + ["Itinerary approved by user."]
            ctx.output = f"APPROVED:\n\n{ctx.state['itinerary_draft']}"
            return
        else:
            ctx.state["approval_status"] = "rejected"
            ctx.state["rejection_reason"] = feedback
            ctx.state["audit_log"] = ctx.state.get("audit_log", []) + [f"Itinerary rejected. Feedback: {feedback}"]
            ctx.output = f"REJECTED. Feedback: {feedback}"
            return
    else:
        # Trigger HITL pause
        yield RequestInput(
            interrupt_id="needs_human_approval",
            message=f"Please review the proposed travel plan:\n\n{ctx.state['itinerary_draft']}\n\nDo you approve this itinerary?",
            response_schema=ReviewResponse
        )

@node(name="security_failure")
async def security_failure(ctx, node_input: str):
    ctx.state["approval_status"] = "blocked"
    ctx.state["audit_log"] = ctx.state.get("audit_log", []) + ["Security failure handler executed."]
    return f"Blocked: {node_input}"

@node(name="final_output")
async def final_output(ctx, node_input: str):
    status = ctx.state.get("approval_status", "pending")
    if status == "approved":
        return f"Here is your finalized travel itinerary:\n\n{ctx.state['itinerary_draft']}"
    elif status == "rejected":
        return f"The proposed itinerary was rejected by user. Feedback: '{ctx.state.get('rejection_reason')}'"
    elif status == "blocked":
        return f"Request was blocked: {node_input}"
    return f"Travel Companion completed. Output: {node_input}"

# --- DEFINE WORKFLOW GRAPH ---

edges = [
    Edge(from_node=START, to_node=security_checkpoint),
    Edge(from_node=security_checkpoint, to_node=run_orchestrator_node, route="SAFE"),
    Edge(from_node=security_checkpoint, to_node=security_failure, route="SECURITY_EVENT"),
    Edge(from_node=run_orchestrator_node, to_node=human_review),
    Edge(from_node=human_review, to_node=final_output),
    Edge(from_node=security_failure, to_node=final_output),
]

# Instantiate Workflow
workflow = Workflow(
    name="travel_companion_workflow",
    description="Travel planning workflow with security check and human in the loop review.",
    state_schema=TravelCompanionState,
    edges=edges,
)

# Export app and root_agent for FastAPI runtime compatibility
root_agent = workflow
app = App(
    root_agent=root_agent,
    name="app",
)
