"""
Base Agent Class

Provides common functionality for all agents in the system.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
import json
import logging

logger = logging.getLogger(__name__)


class AgentConfig(BaseModel):
    """Configuration for an agent"""
    agent_name: str
    model: str = "gpt-4"
    temperature: float = 0.7
    max_tokens: int = 2000
    timeout: int = 30
    retry_attempts: int = 3
    enable_caching: bool = True


class AgentInput(BaseModel):
    """Base input model for agents"""
    request_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    context: Dict[str, Any] = Field(default_factory=dict)


class AgentOutput(BaseModel):
    """Base output model for agents"""
    agent_name: str
    success: bool
    data: Dict[str, Any] = Field(default_factory=dict)
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    execution_time_ms: int
    tokens_used: int
    timestamp: datetime = Field(default_factory=datetime.now)


class AgentMetrics(BaseModel):
    """Metrics tracked for agent execution"""
    total_invocations: int = 0
    successful_invocations: int = 0
    failed_invocations: int = 0
    total_tokens_used: int = 0
    average_execution_time_ms: float = 0.0
    last_invocation: Optional[datetime] = None


class BaseAgent(ABC):
    """
    Base class for all agents in the system.
    
    Provides common functionality:
    - Configuration management
    - Error handling and retry logic
    - Metrics tracking
    - Logging
    - Token usage tracking
    """
    
    def __init__(self, config: AgentConfig):
        self.config = config
        self.metrics = AgentMetrics()
        self.logger = logging.getLogger(f"{__name__}.{config.agent_name}")
        
    @abstractmethod
    def get_system_prompt(self) -> str:
        """
        Return the system prompt for this agent.
        Must be implemented by subclasses.
        """
        pass
    
    @abstractmethod
    async def process(self, input_data: AgentInput) -> AgentOutput:
        """
        Main processing method for the agent.
        Must be implemented by subclasses.
        """
        pass
    
    async def execute(self, input_data: AgentInput) -> AgentOutput:
        """
        Execute the agent with error handling and metrics tracking.
        
        This is the main entry point that should be called by orchestrators.
        """
        start_time = datetime.now()
        self.metrics.total_invocations += 1
        self.metrics.last_invocation = start_time
        
        try:
            self.logger.info(
                f"Starting execution for request_id: {input_data.request_id}"
            )
            
            # Call the actual processing logic
            output = await self.process(input_data)
            
            # Update metrics on success
            self.metrics.successful_invocations += 1
            self.metrics.total_tokens_used += output.tokens_used
            
            execution_time = int((datetime.now() - start_time).total_seconds() * 1000)
            output.execution_time_ms = execution_time
            
            # Update average execution time
            total_time = (
                self.metrics.average_execution_time_ms * 
                (self.metrics.successful_invocations - 1) + 
                execution_time
            )
            self.metrics.average_execution_time_ms = (
                total_time / self.metrics.successful_invocations
            )
            
            self.logger.info(
                f"Completed successfully in {execution_time}ms, "
                f"tokens: {output.tokens_used}"
            )
            
            return output
            
        except Exception as e:
            self.metrics.failed_invocations += 1
            execution_time = int((datetime.now() - start_time).total_seconds() * 1000)
            
            self.logger.error(
                f"Failed after {execution_time}ms: {str(e)}",
                exc_info=True
            )
            
            # Return error output
            return AgentOutput(
                agent_name=self.config.agent_name,
                success=False,
                errors=[str(e)],
                execution_time_ms=execution_time,
                tokens_used=0
            )
    
    def _build_prompt(
        self, 
        system_prompt: str, 
        user_content: str,
        additional_context: Optional[str] = None
    ) -> List[Dict[str, str]]:
        """
        Build the messages array for the LLM.
        
        Args:
            system_prompt: The system prompt for the agent
            user_content: The main user input
            additional_context: Optional additional context to include
            
        Returns:
            List of message dicts ready for LLM API
        """
        messages = [
            {"role": "system", "content": system_prompt}
        ]
        
        if additional_context:
            messages.append({
                "role": "system",
                "content": f"ADDITIONAL CONTEXT:\n{additional_context}"
            })
        
        messages.append({
            "role": "user",
            "content": user_content
        })
        
        return messages
    
    def _extract_json_from_response(self, response_text: str) -> Dict[str, Any]:
        """
        Extract JSON from LLM response, handling markdown code blocks.
        
        Args:
            response_text: Raw response from LLM
            
        Returns:
            Parsed JSON dict
            
        Raises:
            ValueError: If JSON cannot be parsed
        """
        # Remove markdown code blocks if present
        if "```json" in response_text:
            start = response_text.find("```json") + 7
            end = response_text.find("```", start)
            response_text = response_text[start:end].strip()
        elif "```" in response_text:
            start = response_text.find("```") + 3
            end = response_text.find("```", start)
            response_text = response_text[start:end].strip()
        
        try:
            return json.loads(response_text)
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse JSON: {response_text}")
            raise ValueError(f"Invalid JSON response: {str(e)}")
    
    def get_metrics(self) -> AgentMetrics:
        """Return current metrics for this agent"""
        return self.metrics
    
    def reset_metrics(self):
        """Reset metrics (useful for testing)"""
        self.metrics = AgentMetrics()
    
    def _summarize_for_context(
        self, 
        data: Dict[str, Any], 
        max_tokens: int = 200
    ) -> str:
        """
        Create a concise summary of data for passing to next agent.
        
        This is critical for token efficiency - don't pass full results,
        only essential summaries.
        
        Args:
            data: Full data dict
            max_tokens: Target token count (approximate)
            
        Returns:
            Summarized string
        """
        # This is a simple implementation
        # In production, might use LLM to create summaries
        summary_dict = self._extract_essential_fields(data)
        return json.dumps(summary_dict, indent=2)
    
    def _extract_essential_fields(
        self, 
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Extract only essential fields from data.
        Override in subclasses for agent-specific logic.
        """
        # Default implementation - subclasses should override
        return data
    
    def validate_input(self, input_data: AgentInput) -> List[str]:
        """
        Validate input data.
        Override in subclasses for specific validation logic.
        
        Returns:
            List of validation errors (empty if valid)
        """
        errors = []
        
        if not input_data.request_id:
            errors.append("request_id is required")
        
        return errors
    
    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"name={self.config.agent_name}, "
            f"invocations={self.metrics.total_invocations}, "
            f"success_rate={self._calculate_success_rate():.2%})"
        )
    
    def _calculate_success_rate(self) -> float:
        """Calculate success rate for this agent"""
        if self.metrics.total_invocations == 0:
            return 0.0
        return (
            self.metrics.successful_invocations / 
            self.metrics.total_invocations
        )
