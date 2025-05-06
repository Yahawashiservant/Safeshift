"""
ScrollChain Perplexity AI Service
Implements Layer 41+ AI capabilities for agent intelligence
"""

import os
import json
import logging
import requests
from datetime import datetime

logger = logging.getLogger(__name__)

# Perplexity API Configuration
PERPLEXITY_API_KEY = os.environ.get("PERPLEXITY_API_KEY")
PERPLEXITY_API_URL = "https://api.perplexity.ai/chat/completions"

class PerplexityService:
    """Service for interacting with Perplexity API"""
    
    def __init__(self):
        self.api_key = PERPLEXITY_API_KEY
        self.model = "llama-3.1-sonar-small-128k-online"  # Default model
        
    def analyze_logs(self, logs_data, context="Analyze these logs for anomalies"):
        """Analyze logs using Perplexity AI for anomaly detection"""
        if not self.api_key:
            logger.error("Missing Perplexity API key")
            return {"error": "Missing API key"}
            
        try:
            logs_text = json.dumps(logs_data, indent=2)
            
            # Prepare the messages for context
            messages = [
                {
                    "role": "system",
                    "content": "You are an expert ScrollChain log analyzer. Identify patterns, anomalies, and suggest fixes."
                },
                {
                    "role": "user",
                    "content": f"{context}:\n\n{logs_text}"
                }
            ]
            
            # Call the Perplexity API
            response = requests.post(
                PERPLEXITY_API_URL,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": 0.2,  # Lower for more deterministic responses
                    "max_tokens": 500,
                    "top_p": 0.9,
                    "frequency_penalty": 1
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "analysis": result["choices"][0]["message"]["content"],
                    "timestamp": datetime.utcnow().isoformat(),
                    "citations": result.get("citations", [])
                }
            else:
                logger.error(f"Perplexity API error: {response.text}")
                return {"error": f"API error: {response.status_code}", "details": response.text}
                
        except Exception as e:
            logger.exception(f"Error in analyze_logs: {e}")
            return {"error": str(e)}
    
    def generate_healing_action(self, system_state, error_details):
        """Generate self-healing actions based on system state and errors"""
        if not self.api_key:
            logger.error("Missing Perplexity API key")
            return {"error": "Missing API key"}
            
        try:
            # Prepare the context with system state and errors
            state_text = json.dumps(system_state, indent=2)
            error_text = json.dumps(error_details, indent=2)
            
            messages = [
                {
                    "role": "system",
                    "content": "You are the ScrollChain self-healing system. Generate precise actions to fix system issues."
                },
                {
                    "role": "user",
                    "content": f"Generate healing actions for the following system state and errors:\n\nSystem State:\n{state_text}\n\nErrors:\n{error_text}"
                }
            ]
            
            # Call the Perplexity API
            response = requests.post(
                PERPLEXITY_API_URL,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": 0.2,
                    "max_tokens": 500,
                    "top_p": 0.9,
                    "frequency_penalty": 1
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                healing_text = result["choices"][0]["message"]["content"]
                
                # Parse the healing actions
                actions = []
                for line in healing_text.split("\n"):
                    if line.strip().startswith("-") or line.strip().startswith("*"):
                        actions.append(line.strip().lstrip("-*").strip())
                
                return {
                    "healing_text": healing_text,
                    "actions": actions,
                    "timestamp": datetime.utcnow().isoformat()
                }
            else:
                logger.error(f"Perplexity API error: {response.text}")
                return {"error": f"API error: {response.status_code}", "details": response.text}
                
        except Exception as e:
            logger.exception(f"Error in generate_healing_action: {e}")
            return {"error": str(e)}

    def generate_agent_response(self, agent_type, query, context=None):
        """Generate agent responses for various ScrollChain agents"""
        if not self.api_key:
            logger.error("Missing Perplexity API key")
            return {"error": "Missing API key"}
            
        try:
            # Create agent-specific system prompts
            agent_prompts = {
                "ScrollAgent": "You are ScrollAgent, an expert in blockchain and cryptocurrency markets.",
                "FilmBot": "You are FilmBot, a specialist in content creation and digital media management.",
                "BitForce": "You are BitForce, a security and blockchain integrity verification specialist.",
                "VaultBot": "You are VaultBot, a digital asset management specialist for cryptovaults."
            }
            
            system_prompt = agent_prompts.get(agent_type, 
                            f"You are {agent_type}, a specialized agent in the ScrollChain ecosystem.")
            
            messages = [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": query
                }
            ]
            
            # Add context if provided
            if context:
                messages[1]["content"] = f"{query}\n\nContext: {context}"
            
            # Call the Perplexity API
            response = requests.post(
                PERPLEXITY_API_URL,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": 0.7,  # Higher for more creative responses
                    "max_tokens": 500,
                    "top_p": 0.9,
                    "frequency_penalty": 0
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "response": result["choices"][0]["message"]["content"],
                    "agent": agent_type,
                    "timestamp": datetime.utcnow().isoformat(),
                    "citations": result.get("citations", [])
                }
            else:
                logger.error(f"Perplexity API error: {response.text}")
                return {"error": f"API error: {response.status_code}", "details": response.text}
                
        except Exception as e:
            logger.exception(f"Error in generate_agent_response: {e}")
            return {"error": str(e)}

# Create a singleton instance
perplexity_service = PerplexityService()