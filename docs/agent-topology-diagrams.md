# Agent Topology Diagram

This file contains the visual representation of the multi-agent system topology using Mermaid diagram syntax. You can render this on GitHub or using any Mermaid-compatible viewer.

## Complete System Topology

```mermaid
graph TD
    Start([User Input]) --> Orchestrator[Orchestrator Agent]
    
    Orchestrator --> Phase1{Phase 1: Analysis}
    
    Phase1 --> BudgetAnalyzer[Budget Analyzer]
    Phase1 --> ConstraintValidator[Constraint Validator]
    
    BudgetAnalyzer --> Decision1{Budget Feasibility?}
    ConstraintValidator --> Decision1
    
    Decision1 -->|High 0.8-1.0| PremiumPath[Premium Path]
    Decision1 -->|Medium 0.5-0.79| StandardPath[Standard Path]
    Decision1 -->|Low <0.5| BudgetPath[Budget Path]
    Decision1 -->|Very Low <0.3| RelaxLoop{Constraint Relaxation?}
    
    RelaxLoop -->|Iteration < 3| Phase1
    RelaxLoop -->|Iteration >= 3| SuggestBudget[Suggest Budget Increase]
    
    PremiumPath --> DestResearch[Destination Research Agent]
    StandardPath --> DestResearch
    BudgetPath --> DestResearch
    
    DestResearch --> RAG[(Azure AI Search<br/>Vector Database)]
    RAG --> DestResearch
    
    DestResearch --> ActivityCurator[Activity Curator Agent]
    
    ActivityCurator --> Decision2{Viable Destinations?}
    
    Decision2 -->|Yes| ItineraryGen[Itinerary Generator]
    Decision2 -->|No| RelaxLoop
    
    ItineraryGen --> Scenarios[Generate 3-5 Scenarios]
    
    Scenarios --> Decision3{Viable Scenarios?}
    
    Decision3 -->|>= 3 Scenarios| ScoringAgent[Scoring Agent]
    Decision3 -->|1-2 Scenarios| ItineraryGen
    Decision3 -->|0 Scenarios| RelaxLoop
    
    ScoringAgent --> Presentation[Presentation Agent]
    
    Presentation --> Output([User-Friendly<br/>Travel Plan])
    
    %% Styling
    classDef orchestration fill:#4A90E2,stroke:#2E5C8A,stroke-width:3px,color:#fff
    classDef analysis fill:#50C878,stroke:#2E7D4E,stroke-width:2px,color:#fff
    classDef research fill:#9B59B6,stroke:#6C3483,stroke-width:2px,color:#fff
    classDef generation fill:#E67E22,stroke:#A04000,stroke-width:2px,color:#fff
    classDef decision fill:#F39C12,stroke:#B7750E,stroke-width:2px,color:#000
    classDef data fill:#34495E,stroke:#1C2833,stroke-width:2px,color:#fff
    classDef endpoint fill:#E74C3C,stroke:#A93226,stroke-width:3px,color:#fff
    
    class Orchestrator orchestration
    class BudgetAnalyzer,ConstraintValidator analysis
    class DestResearch,ActivityCurator research
    class ItineraryGen,ScoringAgent,Presentation generation
    class Decision1,Decision2,Decision3,RelaxLoop decision
    class RAG data
    class Start,Output endpoint
```

## Parallel Execution Visualization

```mermaid
graph LR
    subgraph "Phase 1: Parallel Analysis"
        A1[Budget Analyzer] -.->|Parallel| A2[Constraint Validator]
    end
    
    subgraph "Phase 2: Parallel Research"
        B1[Destination 1 Research] -.->|Parallel| B2[Destination 2 Research]
        B2 -.->|Parallel| B3[Destination 3 Research]
    end
    
    subgraph "Phase 3: Sequential Generation"
        C1[Itinerary Generator] --> C2[Scoring Agent] --> C3[Presentation Agent]
    end
    
    A1 --> Sync1([Sync Point 1])
    A2 --> Sync1
    Sync1 --> B1
    B1 --> Sync2([Sync Point 2])
    B2 --> Sync2
    B3 --> Sync2
    Sync2 --> C1
```

## Decision Flow Detail

```mermaid
flowchart TD
    Start([Budget Analysis Result]) --> Check{Feasibility Score}
    
    Check -->|>= 0.8| Route1[Premium Path]
    Check -->|0.5 - 0.79| Route2[Standard Path]
    Check -->|0.3 - 0.49| Route3[Budget Path]
    Check -->|< 0.3| RelaxConstraints[Relax Constraints]
    
    Route1 --> Dest1[High-End Destinations]
    Route2 --> Dest2[Mid-Range Destinations]
    Route3 --> Dest3[Budget Destinations]
    
    RelaxConstraints --> Iteration{Iteration Count}
    Iteration -->|< 3| Modify[Modify Constraints]
    Iteration -->|>= 3| Fail[Return Budget Increase Suggestion]
    
    Modify --> Start
    
    Dest1 --> Merge([Continue Workflow])
    Dest2 --> Merge
    Dest3 --> Merge
```

## Agent Communication Flow

```mermaid
sequenceDiagram
    participant User
    participant Orchestrator
    participant Budget as Budget Analyzer
    participant Validator as Constraint Validator
    participant Research as Destination Research
    participant Curator as Activity Curator
    participant Generator as Itinerary Generator
    participant Scorer as Scoring Agent
    participant Present as Presentation
    
    User->>Orchestrator: Submit Request
    
    par Parallel Analysis
        Orchestrator->>Budget: Analyze Budget
        Orchestrator->>Validator: Validate Constraints
    end
    
    Budget-->>Orchestrator: Budget Analysis
    Validator-->>Orchestrator: Validation Result
    
    Orchestrator->>Research: Find Destinations (with route)
    Research->>Research: RAG Query
    Research-->>Orchestrator: Top Destinations
    
    Orchestrator->>Curator: Curate Activities
    Curator-->>Orchestrator: Activity Options
    
    Orchestrator->>Generator: Generate Itineraries
    Generator-->>Orchestrator: 3-5 Scenarios
    
    alt Scenarios Viable
        Orchestrator->>Scorer: Rank Scenarios
        Scorer-->>Orchestrator: Ranked Results
        Orchestrator->>Present: Format Output
        Present-->>User: Travel Plan
    else No Viable Scenarios
        Orchestrator->>Orchestrator: Relax Constraints
        Orchestrator->>Generator: Retry Generation
    end
```

## State Transitions

```mermaid
stateDiagram-v2
    [*] --> Pending: User Request
    
    Pending --> Analyzing: Start Workflow
    
    Analyzing --> Routing: Analysis Complete
    
    Routing --> Researching: Route Selected
    Routing --> Analyzing: Constraint Relaxation
    
    Researching --> Curating: Destinations Found
    Researching --> Analyzing: No Destinations
    
    Curating --> Generating: Activities Ready
    
    Generating --> Scoring: Scenarios Created
    Generating --> Analyzing: No Viable Scenarios
    
    Scoring --> Presenting: Ranking Complete
    
    Presenting --> Completed: Plan Ready
    
    Completed --> [*]
    
    Analyzing --> Failed: Max Iterations
    Failed --> [*]
```

## Token Flow Visualization

```mermaid
graph LR
    subgraph "Low Token Usage (< 1000)"
        A1[Orchestrator<br/>~500 tokens]
        A2[Budget Analyzer<br/>~800 tokens]
        A3[Constraint Validator<br/>~900 tokens]
        A4[Scoring Agent<br/>~1200 tokens]
    end
    
    subgraph "Medium Token Usage (1000-2500)"
        B1[Activity Curator<br/>~1500 tokens]
        B2[Presentation<br/>~2000 tokens]
    end
    
    subgraph "High Token Usage (> 2500)"
        C1[Destination Research<br/>~2800 tokens<br/>includes RAG]
        C2[Itinerary Generator<br/>~3500 tokens]
    end
    
    Total[Total: 15,000-20,000 tokens<br/>Cost: $0.05-0.06]
    
    A1 --> Total
    A2 --> Total
    A3 --> Total
    A4 --> Total
    B1 --> Total
    B2 --> Total
    C1 --> Total
    C2 --> Total
```

## Error Handling Flow

```mermaid
flowchart TD
    Execute[Execute Agent] --> Success{Success?}
    
    Success -->|Yes| Log[Log Success]
    Success -->|No| ErrorType{Error Type}
    
    ErrorType -->|Timeout| Retry1{Retry Count < 3?}
    ErrorType -->|API Error| Retry2{Retry Count < 3?}
    ErrorType -->|Validation| Fallback[Use Fallback Logic]
    ErrorType -->|Data Error| Cache[Try Cached Data]
    
    Retry1 -->|Yes| Wait1[Exponential Backoff]
    Retry1 -->|No| Fail1[Mark as Failed]
    
    Retry2 -->|Yes| Wait2[Exponential Backoff]
    Retry2 -->|No| Fail2[Mark as Failed]
    
    Wait1 --> Execute
    Wait2 --> Execute
    
    Fallback --> Success2{Success?}
    Success2 -->|Yes| Log
    Success2 -->|No| Fail3[Mark as Failed]
    
    Cache --> Success3{Success?}
    Success3 -->|Yes| Log
    Success3 -->|No| Fail4[Mark as Failed]
    
    Log --> Complete([Continue Workflow])
    Fail1 --> Alert[Alert Orchestrator]
    Fail2 --> Alert
    Fail3 --> Alert
    Fail4 --> Alert
    Alert --> Handle[Error Recovery]
```

---

## How to Render These Diagrams

### On GitHub
Simply push this file to your repository. GitHub automatically renders Mermaid diagrams in Markdown files.

### Using Online Tools
1. Copy the Mermaid code block
2. Visit https://mermaid.live/
3. Paste the code
4. Export as SVG or PNG

### In VS Code
Install the "Markdown Preview Mermaid Support" extension

### In Documentation
Use Mermaid CLI: `mmdc -i diagram.mmd -o diagram.png`

---

These diagrams provide visual representation of:
- Complete system topology with routing logic
- Parallel execution patterns
- Decision points and loops
- Agent communication sequences
- State transitions
- Token usage distribution
- Error handling flows

Perfect for presentations, documentation, and portfolio showcases!
