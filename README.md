# Azure Multi-Agent Travel Planner

An intelligent travel itinerary planning system demonstrating sophisticated multi-agent orchestration with nonlinear, adaptive workflows using Azure AI Foundry.

## 🎯 Project Overview

This project showcases a production-ready multi-agent system that processes user preferences and constraints through a dynamic, adaptive workflow to generate personalized travel itineraries. The system demonstrates:

- **Nonlinear Processing**: Agents dynamically determine next steps based on intermediate results
- **Conditional Routing**: Different execution paths based on data characteristics and outcomes
- **Iterative Refinement**: Agents loop back to revisit earlier steps when constraints aren't met
- **Parallel Processing**: Multiple agents working simultaneously for efficient data gathering

## 🏗️ Architecture

The system employs a graph-based agent orchestration pattern with the following specialized agents:

```
User Input
    ↓
┌─────────────────────────────────────────┐
│  Intake Agent (Orchestrator)            │
│  - Validates input                      │
│  - Routes to appropriate analysis path  │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│  Parallel Analysis Phase                │
│  ┌──────────────────┐ ┌───────────────┐│
│  │ Budget Analyzer  │ │ Destination   ││
│  │ Agent            │ │ Research Agent││
│  └──────────────────┘ └───────────────┘│
│  ┌──────────────────┐ ┌───────────────┐│
│  │ Constraint       │ │ Activity      ││
│  │ Validator Agent  │ │ Curator Agent ││
│  └──────────────────┘ └───────────────┘│
└─────────────────────────────────────────┘
    ↓
Decision Point: Budget Tier & Feasibility
    ↓
┌─────────────────────────────────────────┐
│  Scenario Generator Agent               │
│  - Creates 3-5 itinerary options        │
│  - Considers budget, preferences, dates │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│  Ranking & Optimization Agent           │
│  - Scores scenarios                     │
│  - Applies preference weights           │
└─────────────────────────────────────────┘
    ↓
Viable Options? NO → Loop back to relax constraints
    ↓ YES
┌─────────────────────────────────────────┐
│  Presentation Agent                     │
│  - Formats results                      │
│  - Provides explanations                │
└─────────────────────────────────────────┘
```

## 🚀 Key Features

### Dynamic Workflow Characteristics

- **Adaptive Routing**: System automatically adjusts workflow based on:
  - Budget tier (Economy, Mid-range, Premium)
  - Destination complexity (Domestic, Regional, International)
  - Constraint satisfaction levels
  
- **Iterative Refinement**: 
  - Automatic constraint relaxation when no viable options found
  - Progressive optimization through feedback loops
  - Maximum 3 iteration cycles to prevent infinite loops

- **Parallel Processing**:
  - Destination research across multiple locations simultaneously
  - Concurrent activity curation and pricing analysis
  - Budget validation runs in parallel with constraint checking

### Prompt Engineering Strategy

The system balances prompt complexity vs. agent specialization:

- **Specialized Agents**: Each agent has a focused, well-defined role with optimized prompts
- **Lightweight Routing**: Orchestrator uses simple decision logic rather than complex LLM routing
- **Context Passing**: Minimal context carried between agents to reduce token usage
- **Chain-of-Thought**: Critical decisions (ranking, optimization) use CoT reasoning

## 📁 Project Structure

```
azure-multiagent-travel-planner/
├── docs/
│   ├── architecture.md              # Detailed system architecture
│   ├── agent-topology.md            # Agent network design and routing logic
│   ├── prompt-engineering.md        # Prompt library and optimization rationale
│   ├── optimization-decisions.md    # Prompt vs. topology tradeoff analysis
│   └── deployment-guide.md          # Production deployment instructions
├── azure-ai-foundry/
│   ├── agent-configs/               # Azure AI Foundry agent definitions
│   ├── workflow-definitions/        # Workflow orchestration configs
│   └── setup-guide.md               # Azure AI Foundry setup instructions
├── python-production/
│   ├── agents/                      # Production Python implementation
│   ├── orchestration/               # Graph-based orchestration engine
│   ├── utils/                       # Shared utilities
│   ├── tests/                       # Test suite
│   ├── config/                      # Configuration files
│   └── requirements.txt
├── examples/
│   ├── sample-inputs/               # Example user inputs
│   ├── sample-outputs/              # Generated itineraries
│   └── workflow-traces/             # Execution traces showing routing
└── notebooks/                       # Jupyter notebooks for exploration
```

## 🛠️ Technology Stack

### Azure Services
- **Azure AI Foundry** (formerly Azure AI Studio) - Prototype development
- **Azure OpenAI Service** - GPT-4 for agent reasoning
- **Azure AI Search** - RAG implementation for destination data
- **Azure Functions** - Production deployment option

### Python Libraries
- **LangChain / LangGraph** - Agent orchestration framework
- **Pydantic** - Data validation and settings management
- **Azure SDK for Python** - Azure service integration
- **FastAPI** - REST API for production deployment
- **pytest** - Testing framework

## 📊 Optimization Philosophy

This project demonstrates thoughtful prompt-topology optimization:

### When to Use Complex Prompts
- Critical decision points (ranking, optimization)
- Tasks requiring nuanced reasoning
- Single-agent scenarios where splitting would add overhead

### When to Use Multiple Agents
- Parallelizable tasks (destination research, activity curation)
- Clear domain separation (budget vs. activities vs. logistics)
- Iterative workflows requiring state management

### Token Efficiency Strategies
- Specialized agents with focused system prompts (~200 tokens each)
- Minimal context passing between agents
- Structured outputs to reduce parsing complexity
- Caching of static knowledge (destination databases, activity catalogs)

## 🚦 Getting Started

### Prerequisites
- Azure subscription with OpenAI access
- Python 3.9+
- Azure CLI installed and configured

### Quick Start - Azure AI Foundry Prototype

```bash
# Clone the repository
git clone https://github.com/yourusername/azure-multiagent-travel-planner.git
cd azure-multiagent-travel-planner

# Follow setup guide
cd azure-ai-foundry
# See setup-guide.md for detailed instructions
```

### Quick Start - Python Production Version

```bash
# Install dependencies
cd python-production
pip install -r requirements.txt

# Configure Azure credentials
cp config/deployment_config.yaml.example config/deployment_config.yaml
# Edit config file with your Azure OpenAI endpoint and key

# Run example
python examples/run_example.py
```

## 📈 Performance Metrics

The system tracks and optimizes for:

- **Token Efficiency**: Average tokens per complete workflow
- **Routing Accuracy**: Percentage of optimal path selections
- **Iteration Rate**: Average loops before constraint satisfaction
- **End-to-End Latency**: Time from input to final output
- **Output Quality**: User satisfaction scores on generated itineraries

## 🧪 Testing Strategy

Comprehensive testing framework including:

- **Unit Tests**: Individual agent validation
- **Integration Tests**: Multi-agent workflow scenarios
- **Routing Tests**: Conditional path validation across different inputs
- **Performance Tests**: Token usage and latency benchmarks
- **Trustworthiness Tests**: Output validation and fact-checking

## 🔄 Workflow Examples

### Example 1: Budget Traveler
**Input**: $1000 budget, 5 days, beach destination, solo traveler

**Routing Path**: 
1. Budget Analyzer → Economy tier
2. Destination Research → Southeast Asia focus (parallel)
3. Constraint Validator → Passes basic checks
4. Scenario Generator → 4 options created
5. Ranking → Top choice: Thailand beach destination
6. Output: Detailed 5-day itinerary

**Iterations**: 1 (no constraint relaxation needed)

### Example 2: Family Vacation
**Input**: $5000 budget, 7 days, kid-friendly, educational

**Routing Path**:
1. Budget Analyzer → Mid-range tier
2. Destination Research → Family-friendly locations (parallel)
3. Activity Curator → Kid-friendly activities emphasized
4. Scenario Generator → 3 options
5. Ranking → Top choice: Washington DC
6. Constraint Check → Fails (peak season accommodation over budget)
7. **Loop back** → Relax accommodation tier
8. Scenario Generator → 3 new options
9. Ranking → Final selection
10. Output: Adjusted itinerary within budget

**Iterations**: 2 (one constraint relaxation)

## 👤 Author

**Frank** - Solutions & Cloud Architect
- 12+ years IT experience
- Azure Certified: AZ-305, AZ-104, AI-102
- Specializing in multi-cloud architecture and AI-enhanced workflows

## 📄 License

This project is created as a portfolio demonstration piece.

## 🤝 Contributing

This is a portfolio project, but suggestions and feedback are welcome!

---

**Note**: This project demonstrates multi-agent system design patterns and Azure AI capabilities. For production use, additional considerations around security, compliance, cost optimization, and enterprise integration would be required.
