"""
Budget Analyzer Agent

Analyzes user budget and provides detailed breakdown with feasibility assessment.
"""

from typing import Any, Dict
from .base_agent import BaseAgent


class BudgetAnalyzerAgent(BaseAgent):
    """
    Budget Analyzer Agent specializing in travel financial planning.
    
    Analyzes the user's budget and provides:
    - Daily budget calculation
    - Category allocation (accommodation, dining, activities, etc.)
    - Feasibility assessment
    - Specific constraints for downstream agents
    - Route recommendation (premium/standard/budget path)
    """
    
    def __init__(self):
        super().__init__(
            name="BudgetAnalyzer",
            model="gpt-3.5-turbo",  # Cost-effective for calculations
            temperature=0.3,  # Lower temperature for consistent calculations
            max_tokens=1200
        )
    
    def _default_system_prompt(self) -> str:
        return """You are a Budget Analyzer Agent specializing in travel financial planning. 
Analyze the user's budget and provide a detailed breakdown with feasibility assessment.

You must think step-by-step through budget calculations and provide realistic, honest assessments.
If a budget is insufficient for the stated preferences, say so clearly and provide specific guidance."""
    
    async def _process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process budget analysis request.
        
        Input data should contain:
        - total_budget: Total budget amount
        - duration_days: Number of days
        - num_travelers: Number of travelers
        - accommodation_level: Preferred accommodation level
        - dining_style: Dining preferences
        - activities: List of desired activities
        
        Returns:
        - feasibility_score: 0.0-1.0
        - daily_budget: Calculated daily budget
        - allocation: Budget breakdown by category
        - constraints: Specific constraints for planning
        - route_recommendation: premium_path | standard_path | budget_path
        """
        
        # Extract input data
        total_budget = input_data.get("total_budget")
        duration_days = input_data.get("duration_days")
        num_travelers = input_data.get("num_travelers", 1)
        accommodation_level = input_data.get("accommodation_level", "mid-range")
        dining_style = input_data.get("dining_style", "mix")
        activities = input_data.get("activities", [])
        
        # Build prompt
        prompt = self._build_analysis_prompt(
            total_budget=total_budget,
            duration_days=duration_days,
            num_travelers=num_travelers,
            accommodation_level=accommodation_level,
            dining_style=dining_style,
            activities=activities
        )
        
        # Call LLM
        messages = [{"role": "user", "content": prompt}]
        response, tokens_used = await self._call_llm(messages)
        
        # Parse response
        result = self._parse_json_response(response)
        
        # Add metadata
        result["tokens_used"] = tokens_used
        result["analysis_timestamp"] = input_data.get("timestamp", "")
        
        return result
    
    def _build_analysis_prompt(
        self,
        total_budget: float,
        duration_days: int,
        num_travelers: int,
        accommodation_level: str,
        dining_style: str,
        activities: list
    ) -> str:
        """Build the budget analysis prompt"""
        
        activities_str = ", ".join(activities) if activities else "general sightseeing"
        
        prompt = f"""Analyze the following travel budget and provide a detailed assessment:

USER INPUT:
Total Budget: ${total_budget:,.2f}
Duration: {duration_days} days
Travelers: {num_travelers}
Accommodation Preference: {accommodation_level}
Dining Style: {dining_style}
Desired Activities: {activities_str}

TASK: Perform a detailed budget analysis following these steps:

STEP 1 - Calculate Daily Budget:
daily_budget = total_budget / duration_days

STEP 2 - Standard Allocation Percentages:
- Accommodation: 35-45% (varies by level)
- Dining: 20-25%
- Activities: 20-30%
- Transportation: 10-15%
- Buffer: 5-10%

STEP 3 - Assess Feasibility:
Compare daily_budget against typical costs for {accommodation_level}:
- Budget: $50-100/day per person
- Mid-range: $100-250/day per person
- Upscale: $250-500/day per person
- Luxury: $500+/day per person

Calculate feasibility_score (0.0-1.0):
- 1.0: Ample budget for preferences
- 0.8-0.99: Comfortable fit
- 0.5-0.79: Requires careful planning
- 0.3-0.49: Significant constraints
- <0.3: Budget insufficient for preferences

STEP 4 - Generate Constraints:
Based on feasibility_score, list specific constraints for downstream agents.

OUTPUT FORMAT (JSON only, no other text):
{{
  "feasibility_score": 0.0-1.0,
  "daily_budget": number,
  "per_person_daily": number,
  "allocation": {{
    "accommodation": number,
    "accommodation_pct": number,
    "dining": number,
    "dining_pct": number,
    "activities": number,
    "activities_pct": number,
    "transportation": number,
    "transportation_pct": number,
    "buffer": number,
    "buffer_pct": number
  }},
  "constraints": [
    "Specific constraint 1",
    "Specific constraint 2"
  ],
  "route_recommendation": "premium_path" | "standard_path" | "budget_path",
  "reasoning": "2-3 sentences explaining the assessment",
  "warnings": [
    "Optional warning if budget is tight"
  ]
}}

IMPORTANT: 
- Be realistic and honest
- If budget is insufficient, say so clearly
- Provide specific, actionable constraints
- Return only valid JSON"""
        
        return prompt
    
    def _validate_output(self, output: Dict[str, Any]) -> bool:
        """
        Validate budget analysis output.
        
        Required fields:
        - feasibility_score (float, 0-1)
        - daily_budget (number)
        - allocation (dict with required categories)
        - constraints (list)
        - route_recommendation (string)
        """
        required_fields = [
            "feasibility_score",
            "daily_budget",
            "allocation",
            "constraints",
            "route_recommendation"
        ]
        
        # Check required fields exist
        for field in required_fields:
            if field not in output:
                return False
        
        # Validate feasibility_score range
        if not (0.0 <= output["feasibility_score"] <= 1.0):
            return False
        
        # Validate allocation structure
        allocation = output.get("allocation", {})
        required_categories = [
            "accommodation",
            "dining",
            "activities",
            "transportation",
            "buffer"
        ]
        
        for category in required_categories:
            if category not in allocation:
                return False
        
        # Validate route recommendation
        valid_routes = ["premium_path", "standard_path", "budget_path"]
        if output["route_recommendation"] not in valid_routes:
            return False
        
        return True


# Example usage
if __name__ == "__main__":
    import asyncio
    
    async def example():
        # Create agent
        agent = BudgetAnalyzerAgent()
        
        # Sample input
        input_data = {
            "total_budget": 5000,
            "duration_days": 7,
            "num_travelers": 2,
            "accommodation_level": "mid-range",
            "dining_style": "mix",
            "activities": ["cultural sites", "adventure activities", "beach relaxation"],
            "timestamp": "2025-01-15T10:00:00Z"
        }
        
        # Execute agent
        execution = await agent.execute(input_data, workflow_id="example-001")
        
        # Print results
        if execution.status.value == "completed":
            print("Budget Analysis Results:")
            print(f"Feasibility Score: {execution.output_data['feasibility_score']}")
            print(f"Daily Budget: ${execution.output_data['daily_budget']:.2f}")
            print(f"Route Recommendation: {execution.output_data['route_recommendation']}")
            print(f"\nConstraints:")
            for constraint in execution.output_data['constraints']:
                print(f"  - {constraint}")
        else:
            print(f"Analysis failed: {execution.error_message}")
    
    # Run example
    asyncio.run(example())
