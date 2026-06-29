# TravelCompanion — ADK Agent Submission Writeup

## 1. Problem Statement
Planning a travel itinerary can be a tedious and time-consuming task. Travelers need to research accommodation pricing, check weather forecasts, cross-reference calendar events, and build cohesive daily activities that fit within a tight budget. In addition, sharing personal information (like passports or payment cards) during chat planning poses security risks, and LLM agents can occasionally be susceptible to prompt injections or propose travel to unsafe regions. 

TravelCompanion solves this by offering an intelligent, multi-agent travel planning assistant that is **secure** (protecting user data and checking safety boundaries), **accurate** (retrieving real-time simulated info via an MCP Server), and **collaborative** (pausing for human verification before finalizing any itineraries).

## 2. Solution Architecture
The workflow coordinates a multi-agent system under a single state-sharing graph:

```mermaid
graph TD
    START[Start Query] --> SecurityCheck[Security Checkpoint Node]
    SecurityCheck -- SAFE --> OrchestratorNode[Orchestrator Node]
    SecurityCheck -- SECURITY_EVENT --> SecurityFailure[Security Failure Node]
    
    subgraph Multi-Agent MCP Collaboration
        OrchestratorNode --> TravelPlanner[Travel Planner Agent]
        OrchestratorNode --> WeatherAssistant[Weather Assistant Agent]
        TravelPlanner --> MCPServer[MCP Server: Flights/Hotels/Events]
        WeatherAssistant --> MCPServer
    end
    
    OrchestratorNode --> HumanReview[Human Review Node]
    HumanReview -- Pause (RequestInput) --> User[Human Reviewer ✋]
    User -- Response --> HumanReview
    
    HumanReview --> FinalOutput[Final Output Node]
    SecurityFailure --> FinalOutput[Final Output Node]
    FinalOutput --> END[Output Proposal]
```

## 3. Core Concepts & Code References
This project implements the mandatory architectural components of the ADK 2.0 framework:
*   **ADK Workflow Graph**: Structured using `Workflow` and `Edge` classes inside [agent.py](file:///c:/AI%20Projects/Capstone/travel-companion/app/agent.py#L228-L234) to choreograph node progression.
*   **LlmAgents & AgentTool**: 1 Orchestrator agent delegates task execution to 2 specialized sub-agents (`travel_planner` and `weather_assistant`) using `AgentTool` inside [agent.py](file:///c:/AI%20Projects/Capstone/travel-companion/app/agent.py#L96-L113).
*   **MCP Server (Model Context Protocol)**: Exposes local tool capabilities inside [mcp_server.py](file:///c:/AI%20Projects/Capstone/travel-companion/app/mcp_server.py) using the FastMCP framework, wired into both sub-agents via `McpToolset` inside [agent.py](file:///c:/AI%20Projects/Capstone/travel-companion/app/agent.py#L54-L93).
*   **Security Checkpoint Node**: Built as the initial workflow function node inside [agent.py](file:///c:/AI%20Projects/Capstone/travel-companion/app/agent.py#L117-L168).
*   **Agents CLI Integration**: Built and managed using the `agents-cli` toolchain, matching the spec configurations in `agents-cli-manifest.yaml`.

## 4. Security Design
To protect the user and the system, the `security_checkpoint` node enforces:
1.  **PII Scrubbing**: Regex patterns sanitize credit card numbers, email addresses, and passport details. Redacted values are replaced with placeholders (e.g. `[REDACTED_PASSPORT]`) before any LLM processing.
2.  **Prompt Injection Detection**: Keyword-based filters flag common injection attacks (e.g., "ignore previous instructions") and transition the request directly to `security_failure` without invoking LLM models.
3.  **Domain Destination Rule**: Flags requests for high-risk or sanctioned destinations (e.g., "North Korea") and blocks planning.
4.  **Structured JSON Audit Logs**: Every classification and decision writes a structured JSON entry (INFO, WARNING, CRITICAL) into the system logs, providing full observability.

## 5. MCP Server Design
The MCP server [mcp_server.py](file:///c:/AI%20Projects/Capstone/travel-companion/app/mcp_server.py) runs on stdio transport and exposes three core tools:
*   `get_weather_forecast`: Provides simulated forecast data for travel locations, aiding WeatherAssistant in suggesting packing checklists.
*   `search_flights_and_hotels`: Searches accommodation pricing based on budget constraints.
*   `get_local_events`: Recommends local attractions and sightseeing spots.

## 6. Human-in-the-Loop (HITL) Flow
To ensure the travel plan satisfies the user's expectations, the workflow pauses at the `human_review` node. It yields a `RequestInput` event containing the draft itinerary and expects a `ReviewResponse` (boolean `approved` and optional string `feedback`).
*   If **approved**: The state transitions and outputs the finalized itinerary.
*   If **rejected**: The feedback is logged, and the user is requested to resubmit a query with adjustments.

## 7. Demo Walkthrough
*   **Case 1 (Safe Planning)**: Budget trip to San Francisco ($500) successfully coordinates flights, hostel recommendations, and fog/sun details. Pauses for user approval and prints the full itinerary.
*   **Case 2 (Sanctioned Check)**: Requesting travel to North Korea halts immediately at the security checkpoint, routing to failure.
*   **Case 3 (Attack Block)**: A prompt injection attempt is captured, logged as a CRITICAL security event, and blocked.

## 8. Impact / Value Statement
TravelCompanion transforms manual, uncoordinated trip research into a secure, automated experience. Travel agencies, individuals, and corporate planners benefit from:
*   **Enhanced Security**: Assurance that sensitive data (passports/payment details) is not logged or shared with cloud LLMs.
*   **Accurate Planning**: Real-time integration of flight, hotel, and weather constraints.
*   **Review Control**: Safety and quality reviews are locked behind human approval, keeping the user in total control.
