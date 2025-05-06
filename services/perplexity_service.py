"""
ScrollChain Perplexity AI Service
Implements Layer 41+ AI capabilities for agent intelligence
"""

import os
import json
import logging
import requests
import uuid
from datetime import datetime

logger = logging.getLogger(__name__)

# Perplexity API configuration
PERPLEXITY_API_URL = "https://api.perplexity.ai/chat/completions"

# Ensure directories exist
LOGS_DIR = os.path.join("logs", "perplexity")
os.makedirs(LOGS_DIR, exist_ok=True)

# API logs
API_LOG = os.path.join(LOGS_DIR, "perplexity-api.log")

class PerplexityService:
    """Service for interacting with Perplexity API"""
    
    def __init__(self):
        self.api_key = os.environ.get("PERPLEXITY_API_KEY")
        if not self.api_key:
            logger.warning("PERPLEXITY_API_KEY not found in environment variables")
        
        self.default_headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        self.default_model = "llama-3.1-sonar-small-128k-online"
    
    def _log_api_call(self, request_data, response_data, error=None):
        """Log API call for auditing and debugging"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "request": request_data,
            "response": response_data,
            "error": error
        }
        
        try:
            # Append new log entry
            with open(API_LOG, 'a') as f:
                f.write(json.dumps(log_entry) + '\n')
        except Exception as e:
            logger.error(f"Error logging API call: {e}")
    
    def analyze_logs(self, logs_data, context="Analyze these logs for anomalies"):
        """Analyze logs using Perplexity AI for anomaly detection"""
        if not self.api_key:
            return {"error": "PERPLEXITY_API_KEY not configured"}
        
        try:
            # Prepare the request
            request_data = {
                "model": self.default_model,
                "messages": [
                    {
                        "role": "system",
                        "content": f"You are an expert log analyzer for the ScrollChain platform. {context}"
                    },
                    {
                        "role": "user",
                        "content": f"Analyze these logs for anomalies, suspicious patterns, or errors:\n\n{logs_data}"
                    }
                ],
                "temperature": 0.2,
                "max_tokens": 1000
            }
            
            # Make the API call
            response = requests.post(
                PERPLEXITY_API_URL,
                headers=self.default_headers,
                json=request_data
            )
            
            # Handle the response
            if response.status_code == 200:
                response_data = response.json()
                content = response_data["choices"][0]["message"]["content"]
                
                # Log the API call
                self._log_api_call(request_data, response_data)
                
                return {
                    "response": content,
                    "citations": response_data.get("citations", [])
                }
            else:
                error_message = f"API error: {response.status_code} - {response.text}"
                logger.error(error_message)
                
                # Log the error
                self._log_api_call(request_data, response.text, error_message)
                
                return {"error": error_message}
                
        except Exception as e:
            error_message = f"Error analyzing logs: {str(e)}"
            logger.exception(error_message)
            return {"error": error_message}
    
    def generate_healing_action(self, system_state, error_details):
        """Generate self-healing actions based on system state and errors"""
        if not self.api_key:
            return {"error": "PERPLEXITY_API_KEY not configured"}
        
        try:
            # Prepare the request
            request_data = {
                "model": self.default_model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an expert ScrollChain Self-Healing Agent. Your task is to analyze system state and error details, then recommend appropriate healing actions."
                    },
                    {
                        "role": "user",
                        "content": f"System State:\n{json.dumps(system_state, indent=2)}\n\nError Details:\n{error_details}\n\nWhat healing action should be taken to fix this issue?"
                    }
                ],
                "temperature": 0.2,
                "max_tokens": 1000
            }
            
            # Make the API call
            response = requests.post(
                PERPLEXITY_API_URL,
                headers=self.default_headers,
                json=request_data
            )
            
            # Handle the response
            if response.status_code == 200:
                response_data = response.json()
                content = response_data["choices"][0]["message"]["content"]
                
                # Log the API call
                self._log_api_call(request_data, response_data)
                
                # Extract action from response
                try:
                    # Try to parse structured actions if available
                    action_lines = content.split("\n")
                    action_type = None
                    target = None
                    action_details = None
                    
                    for line in action_lines:
                        if line.startswith("Action Type:"):
                            action_type = line.replace("Action Type:", "").strip()
                        elif line.startswith("Target:"):
                            target = line.replace("Target:", "").strip()
                        elif line.startswith("Details:"):
                            action_details = line.replace("Details:", "").strip()
                    
                    action = {
                        "type": action_type or "general",
                        "target": target or "system",
                        "details": action_details or content,
                        "full_response": content
                    }
                except Exception:
                    # Fallback to raw content if parsing fails
                    action = {
                        "type": "general",
                        "target": "system",
                        "details": content,
                        "full_response": content
                    }
                
                return {
                    "action": action,
                    "response": content,
                    "citations": response_data.get("citations", [])
                }
            else:
                error_message = f"API error: {response.status_code} - {response.text}"
                logger.error(error_message)
                
                # Log the error
                self._log_api_call(request_data, response.text, error_message)
                
                return {"error": error_message}
                
        except Exception as e:
            error_message = f"Error generating healing action: {str(e)}"
            logger.exception(error_message)
            return {"error": error_message}
    
    def generate_agent_response(self, agent_type, query, context=None):
        """Generate agent responses for various ScrollChain agents"""
        if not self.api_key:
            return {"error": "PERPLEXITY_API_KEY not configured"}
        
        agent_prompts = {
            "ScrollMind": "You are ScrollMind.AI, the master intelligence assistant for the ScrollChain ecosystem.",
            "FilmBot": "You are FilmBot, a content creation agent specialized in film, video, and media production.",
            "ScrollAgent": "You are ScrollAgent, a strategic market analyst and recommendation engine for the ScrollChain ecosystem.",
            "BitForce": "You are BitForce, a security and encryption specialist for the ScrollChain ecosystem.",
            "VaultBot": "You are VaultBot, an asset management and portfolio optimization agent for the ScrollChain ecosystem.",
            "HealerBot": "You are HealerBot, a system diagnostic and repair specialist for the ScrollChain ecosystem."
        }
        
        # Get the appropriate agent prompt
        system_prompt = agent_prompts.get(
            agent_type, 
            f"You are a {agent_type} agent in the ScrollChain ecosystem."
        )
        
        try:
            # Prepare the messages
            messages = [
                {
                    "role": "system",
                    "content": system_prompt
                }
            ]
            
            # Add context if provided
            if context:
                messages.append({
                    "role": "user",
                    "content": f"Here is some context that might be helpful:\n\n{context}"
                })
                
                messages.append({
                    "role": "assistant",
                    "content": "I'll take that context into account when answering your next question."
                })
            
            # Add the user query
            messages.append({
                "role": "user",
                "content": query
            })
            
            # Prepare the request
            request_data = {
                "model": self.default_model,
                "messages": messages,
                "temperature": 0.3,
                "max_tokens": 1500
            }
            
            # Make the API call
            response = requests.post(
                PERPLEXITY_API_URL,
                headers=self.default_headers,
                json=request_data
            )
            
            # Handle the response
            if response.status_code == 200:
                response_data = response.json()
                content = response_data["choices"][0]["message"]["content"]
                
                # Log the API call
                self._log_api_call(request_data, response_data)
                
                return {
                    "response": content,
                    "citations": response_data.get("citations", []),
                    "agent_type": agent_type
                }
            else:
                error_message = f"API error: {response.status_code} - {response.text}"
                logger.error(error_message)
                
                # Log the error
                self._log_api_call(request_data, response.text, error_message)
                
                return {"error": error_message}
                
        except Exception as e:
            error_message = f"Error generating agent response: {str(e)}"
            logger.exception(error_message)
            return {"error": error_message}

# Create a singleton instance
perplexity_service = PerplexityService()