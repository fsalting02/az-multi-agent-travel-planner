# Quick Start Guide

## Project Setup

### Prerequisites
- Azure subscription with Azure OpenAI Service access
- Python 3.9 or higher
- Git
- Azure CLI (optional, for Azure deployments)

### Initial Setup

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd azure-multiagent-travel-planner
```

2. **Create Python virtual environment**
```bash
cd python-production
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure Azure credentials**
```bash
# Copy example config
cp config/deployment_config.yaml.example config/deployment_config.yaml

# Edit with your credentials
# Add your Azure OpenAI endpoint and key
nano config/deployment_config.yaml
```

### Configuration File Structure

Create `config/deployment_config.yaml`:

```yaml
azure_openai:
  endpoint: "https://your-resource.openai.azure.com/"
  api_key: "your-api-key-here"
  api_version: "2024-02-15-preview"
  deployment_name: "gpt-4"

azure_search:
  endpoint: "https://your-search-service.search.windows.net"
  api_key: "your-search-key-here"
  index_name: "travel-destinations"

agent_config:
  default_model: "gpt-4"
  default_temperature: 0.7
  default_max_tokens: 2000
  timeout_seconds: 30
  retry_attempts: 3

logging:
  level: "INFO"
  format: "json"
  output: "logs/application.log"
```

### Environment Variables (Alternative)

You can also use a `.env` file:

```bash
# Create .env file
cat > .env << EOF
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_API_VERSION=2024-02-15-preview
AZURE_OPENAI_DEPLOYMENT=gpt-4
EOF
```

### Running Examples

```bash
# Run budget traveler example
python examples/run_example.py --input examples/sample-inputs/budget-traveler.json

# Run family vacation example
python examples/run_example.py --input examples/sample-inputs/family-vacation.json
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=agents --cov=orchestration

# Run specific test
pytest tests/test_agents.py::test_budget_analyzer
```

### Development Workflow

1. **Run linting**
```bash
# Install dev dependencies
pip install black flake8 mypy

# Format code
black agents/ orchestration/

# Check types
mypy agents/ orchestration/
```

2. **Run in development mode**
```bash
# Enable debug logging
export LOG_LEVEL=DEBUG

# Run with auto-reload
uvicorn api:app --reload
```

## Azure AI Foundry Setup

### 1. Create Azure Resources

```bash
# Login to Azure
az login

# Create resource group
az group create --name rg-travel-planner --location eastus

# Create Azure OpenAI resource
az cognitiveservices account create \
  --name aoai-travel-planner \
  --resource-group rg-travel-planner \
  --kind OpenAI \
  --sku S0 \
  --location eastus

# Deploy GPT-4 model
az cognitiveservices account deployment create \
  --name aoai-travel-planner \
  --resource-group rg-travel-planner \
  --deployment-name gpt-4 \
  --model-name gpt-4 \
  --model-version "0613" \
  --model-format OpenAI \
  --sku-capacity 10 \
  --sku-name "Standard"
```

### 2. Create Azure AI Search (for RAG)

```bash
# Create search service
az search service create \
  --name search-travel-planner \
  --resource-group rg-travel-planner \
  --sku Standard \
  --location eastus

# Get admin key
az search admin-key show \
  --service-name search-travel-planner \
  --resource-group rg-travel-planner
```

### 3. Access Azure AI Foundry

1. Navigate to https://ai.azure.com
2. Select your subscription and resource group
3. Create a new project: "Travel Planner Prototype"
4. Link your Azure OpenAI resource
5. Link your Azure AI Search resource

### 4. Import Agent Configurations

```bash
# The agent configurations are in:
# azure-ai-foundry/agent-configs/

# Import them through the Azure AI Foundry UI or CLI
```

## Project Structure Overview

```
azure-multiagent-travel-planner/
├── docs/                          # Documentation
│   ├── architecture.md            # System architecture
│   ├── agent-topology.md          # Agent routing logic
│   ├── prompt-engineering.md      # Prompt library
│   └── optimization-decisions.md  # Design decisions
├── azure-ai-foundry/              # Azure AI Foundry configs
│   ├── agent-configs/             # Agent definitions
│   └── workflow-definitions/      # Workflow configs
├── python-production/             # Production Python code
│   ├── agents/                    # Agent implementations
│   ├── orchestration/             # Workflow engine
│   ├── utils/                     # Shared utilities
│   ├── tests/                     # Test suite
│   └── config/                    # Configuration
└── examples/                      # Sample inputs/outputs
```

## Next Steps

1. **Read the Documentation**
   - Start with `docs/architecture.md` for system overview
   - Review `docs/prompt-engineering.md` for prompt design
   - Check `docs/optimization-decisions.md` for design rationale

2. **Explore Examples**
   - Review sample inputs in `examples/sample-inputs/`
   - See expected outputs in `examples/sample-outputs/`
   - Examine workflow traces in `examples/workflow-traces/`

3. **Run the System**
   - Start with simple examples
   - Monitor token usage and performance
   - Experiment with different inputs

4. **Customize and Extend**
   - Add new agents for specific domains
   - Adjust routing logic for your needs
   - Optimize prompts based on results

## Troubleshooting

### Common Issues

**Issue**: `ModuleNotFoundError: No module named 'azure'`
**Solution**: Ensure virtual environment is activated and dependencies are installed
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

**Issue**: `Authentication failed` when calling Azure OpenAI
**Solution**: Check your API key and endpoint in config file
```bash
# Verify credentials
az cognitiveservices account keys list --name aoai-travel-planner --resource-group rg-travel-planner
```

**Issue**: High token usage
**Solution**: 
- Review context being passed between agents
- Enable prompt caching in config
- Adjust max_tokens for each agent

**Issue**: Slow performance
**Solution**:
- Ensure parallel execution is enabled
- Check network latency to Azure
- Consider using Azure Functions for scale

## Additional Resources

- [Azure OpenAI Documentation](https://learn.microsoft.com/azure/ai-services/openai/)
- [Azure AI Foundry Documentation](https://learn.microsoft.com/azure/ai-studio/)
- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)

## Support

For issues and questions:
1. Check the documentation in `/docs`
2. Review example code in `/examples`
3. Check logs in `/logs` directory
4. Open an issue on GitHub (if applicable)

---

**Ready to build?** Start with the examples and explore the system!
