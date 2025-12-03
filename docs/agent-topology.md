# Agent Topology & Routing Logic

## Overview

This document details the network structure of agents, routing decisions, and the graph-based orchestration that enables nonlinear, adaptive workflows.

## Agent Network Graph

```mermaid
graph TB
    Start([User Input]) --> Orchestrator[Orchestrator/Intake Agent]
    
    Orchestrator --> |Validate & Route| Decision1{Budget Tier?}
    
    Decision1 --> |Economy| ParallelEco[Parallel: Budget + Constraint]
    Decision1 --> |Mid-Range| ParallelMid[Parallel: Budget + Destination + Constraint]
    Decision1 --> |Premium| ParallelPrem[Parallel: All Analysis Agents]
    
    ParallelEco --> Budget[Budget Analyzer]
    ParallelEco --> Constraint[Constraint Validator]
    
    ParallelMid --> Budget
    ParallelMid --> Destination[Destination Research]
    ParallelMid --> Constraint
    
    ParallelPrem --> Budget
    ParallelPrem --> Destination
    ParallelPrem --> Constraint
    ParallelPrem --> Activity[Activity Curator]
    
    Budget --> Sync1{Sync Point}
    Destination --> Sync1
    Constraint --> Sync1
    Activity --> Sync1
    
    Sync1 --> Decision2{Constraints Met?}
    
    Decision2 --> |No| Relax[Constraint Relaxer]
    Relax --> Decision3{Iteration < 3?}
    Decision3 --> |Yes| Orchestrator
    Decision3 --> |No| Fail([Fail Gracefully])
    
    Decision2 --> |Yes| Curator[Activity Curator]
    Curator --> ScenarioGen[Scenario Generator]
    
    ScenarioGen --> Ranker[Ranking & Optimizer]
    
    Ranker --> Decision4{Viable Options?}
    
    Decision4 --> |No| Relax
    Decision4 --> |Yes| Presenter[Presentation Agent]
    
    Presenter --> End([Final Itinerary])
    
    style Start fill:#90EE90
    style End fill:#90EE90
    style Fail fill:#FFB6C1
    style Decision1 fill:#FFE4B5
    style Decision2 fill:#FFE4B5
    style Decision3 fill:#FFE4B5
    style Decision4 fill:#FFE4B5
```

## Routing Decision Points

### Decision Point 1: Initial Budget Tier Routing

**Location**: After orchestrator validates input

**Decision Logic**:
```python
def determine_initial_routing(user_input):
    budget = user_input.total_budget
    duration = user_input.duration_days
    daily_budget = budget / duration
    
    if daily_budget < 150:
        return {
            "tier": "economy",
            "parallel_agents": ["budget_analyzer", "constraint_validator"],
            "skip": ["destination_research", "activity_curator"]
        }
    elif daily_budget < 400:
        return {
            "tier": "mid_range",
            "parallel_agents": ["budget_analyzer", "destination_research", "constraint_validator"],
            "skip": ["activity_curator"]  # Run sequentially later
        }
    else:
        return {
            "tier": "premium",
            "parallel_agents": ["budget_analyzer", "destination_research", 
                               "constraint_validator", "activity_curator"],
            "skip": []
        }
```

**Rationale**:
- Economy tier: Limited budget means fewer options; skip expensive destination research
- Mid-range: Most common path; research destinations but defer activity curation
- Premium: Full parallel execution for comprehensive options

**Token Impact**:
- Economy: ~800 tokens (2 agents)
- Mid-range: ~1500 tokens (3 agents)
- Premium: ~2200 tokens (4 agents)

### Decision Point 2: Constraint Satisfaction Check

**Location**: After initial analysis phase completes

**Decision Logic**:
```python
def check_constraint_satisfaction(analysis_results):
    constraints = analysis_results['constraint_validation']
    destinations = analysis_results.get('destination_research', {}).get('destinations', [])
    
    # Hard constraint check
    viable_destinations = [
        d for d in destinations 
        if constraints.is_viable(d) and d['match_score'] > 0.6
    ]
    
    if len(viable_destinations) == 0:
        return {
            "satisfied": False,
            "reason": "no_viable_destinations",
            "action": "relax_constraints"
        }
    
    # Budget feasibility check
    budget_analysis = analysis_results['budget_analysis']
    if budget_analysis['flexibility_score'] < 0.3:
        return {
            "satisfied": False,
            "reason": "insufficient_budget_flexibility",
            "action": "relax_budget_constraints"
        }
    
    return {
        "satisfied": True,
        "action": "proceed_to_curation"
    }
```

**Routing Outcomes**:
- **Satisfied**: Continue to activity curation → scenario generation
- **Not Satisfied**: Enter iterative refinement loop

### Decision Point 3: Iteration Limit Check

**Location**: When constraint relaxation is needed

**Decision Logic**:
```python
def check_iteration_limit(workflow_context):
    max_iterations = 3
    current_iteration = workflow_context.iteration_count
    
    if current_iteration >= max_iterations:
        return {
            "continue": False,
            "action": "fail_gracefully",
            "message": "Unable to find viable options after maximum iterations"
        }
    
    # Determine relaxation strategy based on iteration
    relaxation_strategy = {
        1: "relax_soft_constraints",      # First try: relax preferences
        2: "expand_destination_radius",   # Second try: broader search
        3: "adjust_budget_allocation"     # Last try: shift budget allocation
    }
    
    return {
        "continue": True,
        "action": "relax_constraints",
        "strategy": relaxation_strategy[current_iteration + 1]
    }
```

**Rationale**:
- Prevent infinite loops
- Progressive constraint relaxation
- Fail gracefully with useful feedback

### Decision Point 4: Viable Options Check

**Location**: After scenario ranking

**Decision Logic**:
```python
def check_viable_options(ranked_scenarios):
    # Filter for minimum quality threshold
    viable_scenarios = [
        s for s in ranked_scenarios 
        if s['score'] > 0.65 and s['budget_fit'] <= 1.05
    ]
    
    if len(viable_scenarios) == 0:
        return {
            "viable": False,
            "reason": "no_scenarios_meet_threshold",
            "action": "relax_and_regenerate"
        }
    
    # Check if top scenario is significantly better than alternatives
    if len(viable_scenarios) > 1:
        score_gap = viable_scenarios[0]['score'] - viable_scenarios[1]['score']
        if score_gap < 0.05:
            # Too close - provide multiple options
            return {
                "viable": True,
                "action": "present_multiple",
                "scenarios": viable_scenarios[:3]
            }
    
    return {
        "viable": True,
        "action": "present_single",
        "scenario": viable_scenarios[0]
    }
```

## Conditional Routing Patterns

### Pattern 1: Budget-Driven Routing

**Scenario**: Different destination research strategies based on budget

```python
def route_destination_research(budget_tier, preferences):
    if budget_tier == "economy":
        return {
            "agent": "destination_research",
            "config": {
                "focus": "budget_destinations",
                "max_destinations": 3,
                "prioritize": "cost",
                "rag_filter": "budget_friendly"
            }
        }
    elif budget_tier == "mid_range":
        return {
            "agent": "destination_research",
            "config": {
                "focus": "balanced",
                "max_destinations": 5,
                "prioritize": "value",
                "rag_filter": "moderate"
            }
        }
    else:  # premium
        return {
            "agent": "destination_research",
            "config": {
                "focus": "premium_options",
                "max_destinations": 7,
                "prioritize": "experience",
                "rag_filter": "all"
            }
        }
```

### Pattern 2: Preference-Based Agent Selection

**Scenario**: Skip or include agents based on user preferences

```python
def select_agents_by_preference(preferences):
    agents = ["budget_analyzer", "destination_research", "constraint_validator"]
    
    # Add specialized agents based on preferences
    if "adventure" in preferences or "activities" in preferences:
        agents.append("activity_curator")
    
    if "food" in preferences or "culinary" in preferences:
        agents.append("culinary_specialist")  # Optional specialized agent
    
    if "family" in preferences:
        agents.append("family_friendly_validator")
    
    return agents
```

### Pattern 3: Data-Driven Parallel vs Sequential

**Scenario**: Decide execution mode based on data volume

```python
def determine_execution_mode(analysis_results):
    destination_count = len(analysis_results.get('destinations', []))
    
    if destination_count <= 2:
        # Few destinations - sequential processing is fine
        return {
            "mode": "sequential",
            "agents": ["activity_curator", "scenario_generator", "ranking_optimizer"]
        }
    else:
        # Many destinations - parallelize curation
        return {
            "mode": "parallel",
            "agents": [
                {
                    "agent": "activity_curator",
                    "parallel_instances": destination_count,
                    "input": "per_destination"
                }
            ],
            "then_sequential": ["scenario_generator", "ranking_optimizer"]
        }
```

## Iterative Refinement Loop

### Loop Structure

```python
class ConstraintRelaxer:
    def __init__(self):
        self.relaxation_strategies = [
            self.relax_soft_constraints,
            self.expand_destination_radius,
            self.adjust_budget_allocation,
        ]
    
    def relax(self, context, iteration):
        if iteration > len(self.relaxation_strategies):
            raise MaxIterationsExceeded()
        
        strategy = self.relaxation_strategies[iteration - 1]
        return strategy(context)
    
    def relax_soft_constraints(self, context):
        """Iteration 1: Relax preference constraints"""
        constraints = context.constraints
        
        # Convert must-haves to preferences
        relaxed = {
            "must_have": constraints["must_have"][:2],  # Keep top 2 only
            "preferences": constraints["must_have"][2:] + constraints["preferences"],
            "cannot_have": constraints["cannot_have"]  # Keep hard nos
        }
        
        return self.update_context(context, relaxed)
    
    def expand_destination_radius(self, context):
        """Iteration 2: Broaden geographic search"""
        current_radius = context.search_radius
        
        expanded = {
            "search_radius": current_radius * 1.5,
            "include_nearby_regions": True,
            "relax_direct_flight_requirement": True
        }
        
        return self.update_context(context, expanded)
    
    def adjust_budget_allocation(self, context):
        """Iteration 3: Reallocate budget priorities"""
        allocation = context.budget_allocation
        
        # Shift from activities to accommodation or vice versa
        adjusted = self.optimize_allocation(allocation, context.preferences)
        
        return self.update_context(context, adjusted)
```

### Loop Tracking

```python
class WorkflowContext:
    def __init__(self):
        self.iteration_history = []
    
    def record_iteration(self, iteration_num, reason, changes):
        self.iteration_history.append({
            "iteration": iteration_num,
            "reason": reason,
            "changes": changes,
            "timestamp": datetime.now(),
            "previous_state": self.snapshot()
        })
    
    def get_loop_summary(self):
        return {
            "total_iterations": len(self.iteration_history),
            "reasons": [i["reason"] for i in self.iteration_history],
            "convergence": self.calculate_convergence()
        }
```

## Parallel Execution Management

### Dependency Graph

```python
class AgentDependencyGraph:
    def __init__(self):
        self.graph = {
            "budget_analyzer": [],  # No dependencies
            "constraint_validator": [],  # No dependencies
            "destination_research": [],  # No dependencies
            "activity_curator": ["destination_research"],  # Needs destinations
            "scenario_generator": ["budget_analyzer", "destination_research", 
                                   "constraint_validator", "activity_curator"],
            "ranking_optimizer": ["scenario_generator"],
            "presentation_agent": ["ranking_optimizer"]
        }
    
    def get_parallel_groups(self, required_agents):
        """Returns agents that can run in parallel"""
        groups = []
        scheduled = set()
        
        while len(scheduled) < len(required_agents):
            # Find agents whose dependencies are satisfied
            ready = [
                agent for agent in required_agents
                if agent not in scheduled 
                and all(dep in scheduled for dep in self.graph[agent])
            ]
            
            if not ready:
                raise CircularDependencyError()
            
            groups.append(ready)
            scheduled.update(ready)
        
        return groups
```

### Execution Coordinator

```python
class ParallelExecutionCoordinator:
    async def execute_parallel_group(self, agents, context):
        """Execute a group of agents in parallel"""
        tasks = [
            self.execute_agent(agent, context) 
            for agent in agents
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle partial failures
        successful = []
        failed = []
        
        for agent, result in zip(agents, results):
            if isinstance(result, Exception):
                failed.append({"agent": agent, "error": result})
            else:
                successful.append({"agent": agent, "result": result})
        
        # Determine if we can continue
        if len(failed) > 0 and any(self.is_critical(f["agent"]) for f in failed):
            raise CriticalAgentFailure(failed)
        
        return {
            "successful": successful,
            "failed": failed,
            "can_continue": len(successful) > 0
        }
```

## Routing Optimization Metrics

### Route Efficiency Score

```python
def calculate_route_efficiency(execution_trace):
    """Measure how optimal the routing decisions were"""
    
    # Count unnecessary agent calls
    unnecessary_calls = count_redundant_agents(execution_trace)
    
    # Measure parallel utilization
    parallel_opportunities = count_parallel_opportunities(execution_trace)
    parallel_utilized = count_parallel_executions(execution_trace)
    parallelization_rate = parallel_utilized / parallel_opportunities
    
    # Measure iteration efficiency
    iterations = execution_trace.get('iterations', 1)
    iteration_penalty = 1.0 - (0.2 * (iterations - 1))
    
    # Calculate composite score
    efficiency_score = (
        (1.0 - unnecessary_calls * 0.1) *  # Penalize unnecessary calls
        parallelization_rate *               # Reward parallel execution
        iteration_penalty                    # Penalize iterations
    )
    
    return {
        "efficiency_score": efficiency_score,
        "unnecessary_calls": unnecessary_calls,
        "parallelization_rate": parallelization_rate,
        "iterations": iterations
    }
```

### Token Efficiency Analysis

```python
def analyze_token_efficiency(execution_trace):
    """Analyze token usage across routing decisions"""
    
    token_breakdown = {
        "by_agent": {},
        "by_phase": {},
        "total": 0
    }
    
    for agent_call in execution_trace['agent_calls']:
        agent = agent_call['agent']
        tokens = agent_call['tokens_used']
        phase = agent_call['phase']
        
        token_breakdown['by_agent'][agent] = \
            token_breakdown['by_agent'].get(agent, 0) + tokens
        token_breakdown['by_phase'][phase] = \
            token_breakdown['by_phase'].get(phase, 0) + tokens
        token_breakdown['total'] += tokens
    
    # Calculate efficiency metrics
    avg_tokens_per_agent = token_breakdown['total'] / len(execution_trace['agent_calls'])
    
    return {
        "breakdown": token_breakdown,
        "average_per_agent": avg_tokens_per_agent,
        "optimization_opportunities": identify_token_waste(token_breakdown)
    }
```

## Graph Visualization

### Actual Execution Trace

```python
def generate_execution_trace_diagram(workflow_context):
    """Generate mermaid diagram of actual execution path"""
    
    trace = workflow_context.execution_path
    
    diagram = "graph LR\n"
    
    for i, step in enumerate(trace):
        if step['type'] == 'parallel':
            # Show parallel execution
            diagram += f"    Step{i}[{step['phase']}]\n"
            for agent in step['agents']:
                diagram += f"    Step{i} --> {agent}\n"
        elif step['type'] == 'decision':
            # Show decision point
            diagram += f"    Decision{i}{{{step['condition']}}}\n"
            diagram += f"    Decision{i} -->|{step['choice']}| Step{i+1}\n"
        else:
            # Show sequential step
            diagram += f"    Step{i}[{step['agent']}] --> Step{i+1}\n"
    
    return diagram
```

## Best Practices

### 1. Route for Efficiency
- Execute independent agents in parallel
- Skip agents when outputs aren't needed
- Use early termination when possible

### 2. Handle Failures Gracefully
- Implement retry logic for transient failures
- Have fallback paths for non-critical agents
- Fail fast for critical agent failures

### 3. Track and Learn
- Log all routing decisions with rationale
- Measure actual vs optimal paths
- Use metrics to refine routing logic

### 4. Balance Complexity
- Simple rule-based routing for clear cases
- LLM-based routing for ambiguous decisions
- Avoid over-engineering routing logic

---

*This topology enables sophisticated, adaptive workflows while maintaining predictability and debuggability.*
