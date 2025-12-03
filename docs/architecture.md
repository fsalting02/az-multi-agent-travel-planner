# System Architecture

## Overview

The Azure Multi-Agent Travel Planner implements a sophisticated multi-agent system using graph-based orchestration patterns. This document details the system architecture, agent design, and workflow orchestration.

## Architecture Principles

### 1. Agent Specialization
Each agent has a single, well-defined responsibility:
- Reduces prompt complexity per agent
- Enables parallel execution where appropriate
- Simplifies testing and validation
- Allows independent optimization of each component

### 2. Loose Coupling
Agents communicate through structured data contracts:
- Standardized input/output schemas using Pydantic
- No direct agent-to-agent dependencies
- Orchestrator manages all routing and state
- Easy to add, modify, or remove agents

### 3. Adaptive Workflow
The system adjusts execution paths dynamically:
- Conditional routing based on intermediate results
- Iterative refinement loops for constraint satisfaction
- Parallel execution where dependencies allow
- Early termination when conditions are met

## System Components

### 1. Orchestrator (Intake Agent)

**Responsibility**: Workflow coordination and routing

**Key Functions**:
- Validates user input
- Determines initial execution path
- Manages agent invocation sequence
- Handles state transitions
- Implements retry logic
- Tracks workflow metrics

**Routing Logic**:
```python
if budget < 2000:
    budget_tier = "economy"
    parallel_agents = ["budget_analyzer", "constraint_validator"]
elif budget < 5000:
    budget_tier = "mid_range"
    parallel_agents = ["budget_analyzer", "destination_research", "constraint_validator"]
else:
    budget_tier = "premium"
    parallel_agents = ["all"]  # Full parallel execution
```

**State Management**:
- Maintains workflow state using state machine pattern
- Tracks iteration count for loop prevention
- Stores intermediate results for context passing
- Logs all transitions for debugging and analysis

### 2. Budget Analyzer Agent

**Responsibility**: Financial feasibility analysis

**Inputs**:
```json
{
  "total_budget": 5000,
  "duration_days": 7,
  "traveler_count": 2,
  "destination_preferences": ["beach", "cultural"],
  "accommodation_preference": "hotel"
}
```

**Processing**:
1. Calculates daily budget per person
2. Determines budget tier classification
3. Estimates allocation percentages:
   - Accommodation: 40-50%
   - Activities: 20-30%
   - Food: 15-20%
   - Transport: 10-15%
4. Identifies budget constraints and limitations

**Outputs**:
```json
{
  "budget_tier": "mid_range",
  "daily_budget_per_person": 357.14,
  "allocation": {
    "accommodation": 2000,
    "activities": 1250,
    "food": 1000,
    "transport": 750
  },
  "constraints": ["avoid_luxury_hotels", "moderate_dining"],
  "flexibility_score": 0.6
}
```

**Prompt Strategy**: 
- Focused financial analysis prompt (~150 tokens)
- Uses structured output format
- Minimal chain-of-thought (simple calculations)

### 3. Destination Research Agent

**Responsibility**: Gather and analyze destination options

**Inputs**:
```json
{
  "budget_tier": "mid_range",
  "preferences": ["beach", "cultural"],
  "duration_days": 7,
  "departure_location": "New York",
  "travel_dates": {
    "start": "2024-06-15",
    "end": "2024-06-22"
  },
  "constraints": ["no_visa_required", "direct_flights_preferred"]
}
```

**Processing**:
1. RAG query to destination knowledge base
2. Filter by budget tier and preferences
3. Consider seasonal factors and travel advisories
4. Parallel research of top 5 candidates
5. Gather pricing data for flights/accommodation

**Outputs**:
```json
{
  "destinations": [
    {
      "location": "Cancun, Mexico",
      "match_score": 0.92,
      "estimated_flight_cost": 450,
      "accommodation_range": "80-150/night",
      "season": "optimal",
      "highlights": ["beaches", "mayan ruins", "water sports"],
      "considerations": ["hurricane season approaching"]
    },
    // ... 4 more destinations
  ],
  "research_confidence": 0.85
}
```

**Prompt Strategy**:
- Medium complexity prompt with RAG context (~300 tokens)
- Structured research template
- Parallel execution for multiple destinations

### 4. Constraint Validator Agent

**Responsibility**: Validate feasibility and compliance

**Inputs**:
```json
{
  "destinations": [...],
  "budget_allocation": {...},
  "user_constraints": {
    "must_have": ["beach_access", "family_friendly"],
    "cannot_have": ["long_flights", "visa_requirements"],
    "preferences": ["direct_flights", "resort_amenities"]
  },
  "travel_dates": {...}
}
```

**Processing**:
1. Hard constraint validation (must_have, cannot_have)
2. Soft constraint scoring (preferences)
3. Date-specific checks (weather, events, peak season)
4. Safety and travel advisory verification
5. Accessibility assessment

**Outputs**:
```json
{
  "validation_results": [
    {
      "destination": "Cancun, Mexico",
      "hard_constraints_met": true,
      "soft_constraint_score": 0.78,
      "issues": [],
      "warnings": ["approaching hurricane season"],
      "overall_viability": 0.85
    }
  ],
  "recommendations": ["proceed", "warning", "reject"]
}
```

**Prompt Strategy**:
- Rule-based validation with LLM oversight (~200 tokens)
- Structured checklist format
- Fast execution for filtering

### 5. Activity Curator Agent

**Responsibility**: Select and organize activities

**Inputs**:
```json
{
  "destination": "Cancun, Mexico",
  "duration_days": 7,
  "preferences": ["cultural", "adventure", "relaxation"],
  "activity_budget": 1250,
  "traveler_profile": {
    "count": 2,
    "ages": [35, 33],
    "interests": ["history", "food", "water_sports"]
  }
}
```

**Processing**:
1. RAG query for destination activities
2. Filter by preferences and budget
3. Balance activity types (cultural, adventure, relaxation)
4. Consider timing and logistics
5. Create daily schedule with alternatives

**Outputs**:
```json
{
  "activities": [
    {
      "day": 1,
      "morning": {
        "name": "Chichen Itza Tour",
        "type": "cultural",
        "cost": 120,
        "duration": "4 hours"
      },
      "afternoon": {...},
      "evening": {...}
    }
  ],
  "total_cost": 1180,
  "alternatives_provided": true
}
```

**Prompt Strategy**:
- Creative curation prompt with context (~250 tokens)
- Balance between structure and creativity
- RAG-enhanced with activity database

### 6. Scenario Generator Agent

**Responsibility**: Create complete itinerary options

**Inputs**:
- All previous agent outputs
- User preferences
- Budget allocation
- Validated destinations

**Processing**:
1. Synthesize information from all agents
2. Generate 3-5 complete itinerary scenarios
3. Each scenario includes:
   - Destination details
   - Flight options
   - Accommodation recommendations
   - Daily activity schedule
   - Meal suggestions
   - Total cost breakdown
4. Ensure variety in scenario approaches

**Outputs**:
```json
{
  "scenarios": [
    {
      "id": "scenario_1",
      "title": "Cultural Beach Explorer",
      "destination": "Cancun, Mexico",
      "total_cost": 4850,
      "daily_itinerary": [...],
      "highlights": [...],
      "unique_features": ["emphasis on Mayan culture"]
    }
  ]
}
```

**Prompt Strategy**:
- Most complex prompt in system (~400 tokens)
- Uses chain-of-thought reasoning
- Creative synthesis of all inputs
- Structured output format

### 7. Ranking & Optimization Agent

**Responsibility**: Score and rank scenarios

**Inputs**:
```json
{
  "scenarios": [...],
  "user_preferences": {...},
  "constraints": {...},
  "optimization_criteria": {
    "budget_fit": 0.3,
    "preference_match": 0.4,
    "activity_variety": 0.2,
    "logistics_ease": 0.1
  }
}
```

**Processing**:
1. Apply weighted scoring model
2. Calculate composite scores
3. Rank scenarios
4. Identify tradeoffs
5. Provide explanation for rankings

**Outputs**:
```json
{
  "ranked_scenarios": [
    {
      "scenario_id": "scenario_1",
      "rank": 1,
      "score": 0.89,
      "strengths": ["perfect budget fit", "high cultural content"],
      "tradeoffs": ["less beach time than alternatives"],
      "recommendation": "best_overall"
    }
  ],
  "explanation": "Scenario 1 ranks highest due to optimal balance..."
}
```

**Prompt Strategy**:
- Analytical prompt with chain-of-thought (~300 tokens)
- Explicit scoring criteria
- Explanation generation required

### 8. Presentation Agent

**Responsibility**: Format final output for user

**Inputs**:
- Top-ranked scenario(s)
- Detailed itinerary
- Cost breakdowns
- Booking recommendations

**Processing**:
1. Format itinerary in user-friendly layout
2. Add helpful context and tips
3. Include booking links/recommendations
4. Provide alternatives and modifications
5. Add personalized touches based on preferences

**Outputs**:
```json
{
  "itinerary": {
    "title": "Your 7-Day Cultural Beach Escape to Cancun",
    "summary": "...",
    "days": [...],
    "cost_summary": {...},
    "booking_recommendations": [...],
    "tips": [...],
    "alternatives": [...]
  },
  "format": "markdown"
}
```

**Prompt Strategy**:
- User-centric formatting prompt (~200 tokens)
- Natural language generation
- Helpful tone and style

## Workflow Orchestration

### State Machine Design

```
States:
- INIT: Initial state
- ANALYZING: Running budget/constraint/destination analysis
- CURATING: Activity and scenario curation
- OPTIMIZING: Ranking and optimization
- REFINING: Constraint relaxation loop
- COMPLETE: Final output ready
- FAILED: Unrecoverable error

Transitions:
INIT → ANALYZING (user input received)
ANALYZING → CURATING (constraints met)
ANALYZING → REFINING (constraints not met)
CURATING → OPTIMIZING (scenarios generated)
OPTIMIZING → COMPLETE (viable options found)
OPTIMIZING → REFINING (no viable options, iteration < 3)
OPTIMIZING → FAILED (no viable options, iteration >= 3)
REFINING → ANALYZING (constraints relaxed)
```

### Parallel Execution

The system identifies independent agents and executes them concurrently:

```python
# Phase 1: Parallel Analysis
async def parallel_analysis_phase(user_input):
    tasks = [
        budget_analyzer.analyze(user_input),
        constraint_validator.validate(user_input),
        destination_research.research(user_input)
    ]
    results = await asyncio.gather(*tasks)
    return results

# Phase 2: Sequential with conditional routing
async def curation_phase(analysis_results):
    if analysis_results['budget_tier'] == 'economy':
        # Simplified curation for economy
        return await activity_curator.curate_basic(analysis_results)
    else:
        # Full curation for mid-range and premium
        return await activity_curator.curate_full(analysis_results)
```

### Iterative Refinement Loop

```python
iteration = 0
max_iterations = 3

while iteration < max_iterations:
    scenarios = await scenario_generator.generate(context)
    ranked = await ranking_optimizer.rank(scenarios)
    
    if ranked['viable_options_count'] > 0:
        # Success - present results
        return await presentation_agent.format(ranked)
    
    # No viable options - relax constraints
    iteration += 1
    context = await constraint_relaxer.relax(context, iteration)
    
# Max iterations reached - fail gracefully
return error_response("Unable to find viable options")
```

## Data Flow

### Context Object Structure

```python
class WorkflowContext:
    # User input
    user_input: UserInput
    
    # Intermediate results
    budget_analysis: Optional[BudgetAnalysis]
    destination_research: Optional[DestinationResearch]
    constraint_validation: Optional[ConstraintValidation]
    activity_curation: Optional[ActivityCuration]
    scenarios: Optional[List[Scenario]]
    rankings: Optional[Rankings]
    
    # Workflow state
    current_state: WorkflowState
    iteration_count: int
    execution_path: List[str]  # Track which agents were called
    
    # Metadata
    start_time: datetime
    token_usage: Dict[str, int]
    errors: List[str]
```

### Token Optimization

**Context Passing Strategy**:
- Only pass necessary context to each agent
- Use structured summaries instead of full results
- Implement context windowing for long workflows
- Cache static knowledge (destination data, activity catalogs)

**Example**:
```python
# Instead of passing full results
budget_analyzer_output = {
    "detailed_breakdown": {...},  # 500 tokens
    "analysis_reasoning": {...},  # 300 tokens
    "alternative_scenarios": {...}  # 200 tokens
}

# Pass only essential summary
budget_summary = {
    "budget_tier": "mid_range",
    "daily_budget": 357.14,
    "constraints": ["avoid_luxury_hotels"]
}  # 50 tokens
```

## Monitoring & Observability

### Key Metrics Tracked

1. **Performance Metrics**:
   - End-to-end latency
   - Per-agent execution time
   - Token usage per agent and total
   - Parallel execution efficiency

2. **Quality Metrics**:
   - Routing accuracy (did we take optimal path?)
   - Iteration rate (how often do we loop?)
   - Constraint satisfaction rate
   - User satisfaction scores

3. **Cost Metrics**:
   - Total tokens per workflow
   - API call costs
   - Cost per successful itinerary

### Logging Strategy

```python
# Structured logging for each agent invocation
log_entry = {
    "timestamp": "2024-06-01T10:30:00Z",
    "workflow_id": "wf_123456",
    "agent": "budget_analyzer",
    "execution_time_ms": 245,
    "tokens_used": 456,
    "input_size_bytes": 1024,
    "output_size_bytes": 512,
    "success": true,
    "routing_decision": "continue_to_curating"
}
```

## Security Considerations

1. **Input Validation**: All user inputs sanitized and validated
2. **Output Filtering**: Agent outputs checked for inappropriate content
3. **Rate Limiting**: Prevent abuse through workflow rate limits
4. **Data Privacy**: No PII stored beyond workflow execution
5. **API Key Management**: Secure key storage and rotation

## Scalability Considerations

1. **Horizontal Scaling**: Stateless agents enable horizontal scaling
2. **Caching**: Destination and activity data cached with TTL
3. **Async Processing**: All I/O operations are asynchronous
4. **Load Balancing**: Multiple agent instances with load balancing
5. **Queue-Based**: Support for async/queue-based processing for high load

---

*This architecture balances complexity, performance, and maintainability while demonstrating sophisticated multi-agent orchestration patterns.*
