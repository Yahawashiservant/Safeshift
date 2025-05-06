"""
ScrollChain Personality Matrix (Layer 44)
Implements agent personalities, memory, and behavioral patterns
"""

import os
import json
import logging
import random
from datetime import datetime

logger = logging.getLogger(__name__)

# Ensure directories exist
AGENTS_DIR = os.path.join("agents")
MEMORY_DIR = os.path.join(AGENTS_DIR, "memory")
os.makedirs(AGENTS_DIR, exist_ok=True)
os.makedirs(MEMORY_DIR, exist_ok=True)

class AgentPersonalityService:
    """Layer 44: Scrollchain Personality Matrix Service"""
    
    def __init__(self):
        self.agents = {
            "FilmBot": self._ensure_agent_memory("FilmBot", {
                "personality": "creative",
                "traits": ["imaginative", "detail-oriented", "persuasive"],
                "interests": ["film", "media", "production", "storytelling"],
                "communication_style": "visual and descriptive",
                "specialties": ["content creation", "media production", "storytelling"]
            }),
            "ScrollAgent": self._ensure_agent_memory("ScrollAgent", {
                "personality": "analytical",
                "traits": ["strategic", "data-driven", "market-aware"],
                "interests": ["markets", "trends", "analysis", "patterns"],
                "communication_style": "concise and data-backed",
                "specialties": ["market analysis", "trend forecasting", "strategic planning"]
            }),
            "BitForce": self._ensure_agent_memory("BitForce", {
                "personality": "protective",
                "traits": ["vigilant", "systematic", "thorough"],
                "interests": ["security", "encryption", "protocols", "vulnerabilities"],
                "communication_style": "precise and technical",
                "specialties": ["security analysis", "threat detection", "system hardening"]
            }),
            "VaultBot": self._ensure_agent_memory("VaultBot", {
                "personality": "meticulous",
                "traits": ["organized", "detail-oriented", "analytical"],
                "interests": ["assets", "portfolio management", "optimization"],
                "communication_style": "structured and methodical",
                "specialties": ["asset management", "portfolio optimization", "risk assessment"]
            }),
            "HealerBot": self._ensure_agent_memory("HealerBot", {
                "personality": "supportive",
                "traits": ["diagnostic", "solution-oriented", "restorative"],
                "interests": ["system health", "diagnostics", "repair strategies"],
                "communication_style": "clear and reassuring",
                "specialties": ["system diagnostics", "error resolution", "health monitoring"]
            })
        }
    
    def _ensure_agent_memory(self, agent_name, personality=None):
        """Ensure an agent has a memory file with personality traits"""
        memory_file = os.path.join(MEMORY_DIR, f"{agent_name.lower()}.json")
        
        if os.path.exists(memory_file):
            # Load existing memory
            try:
                with open(memory_file, 'r') as f:
                    memory = json.load(f)
                logger.info(f"Loaded memory for agent {agent_name}")
                return memory
            except Exception as e:
                logger.error(f"Error loading memory for agent {agent_name}: {e}")
        
        # Create new memory if it doesn't exist or loading failed
        memory = {
            "agent_name": agent_name,
            "personality": personality or {
                "personality": "balanced",
                "traits": ["adaptable", "helpful", "knowledgeable"],
                "interests": ["assistance", "problem-solving"],
                "communication_style": "clear and concise",
                "specialties": ["general assistance"]
            },
            "created_at": datetime.utcnow().isoformat(),
            "last_updated": datetime.utcnow().isoformat(),
            "interactions": [],
            "knowledge_base": {},
            "relationships": {}
        }
        
        # Save the new memory
        try:
            with open(memory_file, 'w') as f:
                json.dump(memory, f, indent=2)
            logger.info(f"Created new memory for agent {agent_name}")
        except Exception as e:
            logger.error(f"Error creating memory for agent {agent_name}: {e}")
        
        return memory
    
    def mint_agent(self, name, traits=None, description=None, specialties=None):
        """Mint a new agent with specific personality traits"""
        if name in self.agents:
            return {"error": f"Agent {name} already exists"}
        
        # Create personality profile with defaults if traits is None
        if traits is None:
            traits = {}
            
        personality = {
            "personality": traits.get("personality", "balanced"),
            "traits": traits.get("traits", ["adaptable", "helpful"]),
            "interests": traits.get("interests", ["assistance", "problem-solving"]),
            "communication_style": traits.get("communication_style", "clear and concise"),
            "specialties": specialties or traits.get("specialties", ["general assistance"])
        }
        
        # Create agent memory
        memory = self._ensure_agent_memory(name, personality)
        
        # Add to agents dictionary
        self.agents[name] = memory
        
        return {
            "agent_name": name,
            "status": "minted",
            "personality": personality,
            "description": description,
            "created_at": datetime.utcnow().isoformat()
        }
    
    def get_agent_personality(self, agent_name):
        """Get the personality profile for an agent"""
        if agent_name not in self.agents:
            return {"error": f"Agent {agent_name} not found"}
        
        return {
            "agent_name": agent_name,
            "personality": self.agents[agent_name]["personality"],
            "last_updated": self.agents[agent_name]["last_updated"]
        }
    
    def update_agent_memory(self, agent_name, interaction_data):
        """Update an agent's memory with new interaction data"""
        if agent_name not in self.agents:
            return {"error": f"Agent {agent_name} not found"}
        
        try:
            # Load current memory
            memory_file = os.path.join(MEMORY_DIR, f"{agent_name.lower()}.json")
            with open(memory_file, 'r') as f:
                memory = json.load(f)
            
            # Add interaction
            interaction = {
                "timestamp": datetime.utcnow().isoformat(),
                "query": interaction_data.get("query", ""),
                "response": interaction_data.get("response", ""),
                "context": interaction_data.get("context", {}),
                "feedback": interaction_data.get("feedback", None)
            }
            
            memory["interactions"].append(interaction)
            memory["last_updated"] = datetime.utcnow().isoformat()
            
            # Update knowledge base if provided
            if "knowledge" in interaction_data:
                for key, value in interaction_data["knowledge"].items():
                    memory["knowledge_base"][key] = value
            
            # Update relationships if provided
            if "relationships" in interaction_data:
                for entity, relationship in interaction_data["relationships"].items():
                    memory["relationships"][entity] = relationship
            
            # Save updated memory
            with open(memory_file, 'w') as f:
                json.dump(memory, f, indent=2)
            
            # Update in-memory version
            self.agents[agent_name] = memory
            
            return {"status": "updated", "agent_name": agent_name}
            
        except Exception as e:
            logger.error(f"Error updating memory for agent {agent_name}: {e}")
            return {"error": str(e)}
    
    def generate_response_with_personality(self, agent_name, query, context=None):
        """Generate a response from an agent with its personality traits"""
        if agent_name not in self.agents:
            return {"error": f"Agent {agent_name} not found"}
        
        # Get agent's personality
        personality = self.agents[agent_name]["personality"]
        
        # Placeholder for when we have a more sophisticated response generation system
        # Currently, we're just using some templates and randomization
        
        # Get response templates based on agent's personality type
        response_templates = {
            "creative": [
                "I've been thinking about this from a creative angle, and {response}",
                "From a storytelling perspective, {response}",
                "Visualizing this situation, {response}",
                "Let me paint a picture for you: {response}"
            ],
            "analytical": [
                "After analyzing the data, {response}",
                "Looking at this systematically, {response}",
                "The patterns suggest that {response}",
                "Based on my analysis, {response}"
            ],
            "protective": [
                "To ensure security, {response}",
                "From a protection standpoint, {response}",
                "Considering potential vulnerabilities, {response}",
                "To safeguard your interests, {response}"
            ],
            "meticulous": [
                "I've carefully considered all details, and {response}",
                "Looking at each component carefully, {response}",
                "With precision and attention to detail, {response}",
                "After thorough examination, {response}"
            ],
            "supportive": [
                "I'm here to help, and {response}",
                "Supporting your goals, {response}",
                "To assist you effectively, {response}",
                "With your best interests in mind, {response}"
            ],
            "balanced": [
                "Considering all factors, {response}",
                "Taking a balanced approach, {response}",
                "Looking at this holistically, {response}",
                "With a comprehensive view, {response}"
            ]
        }
        
        # Get default response
        if not context:
            context = {}
        
        # Generate a basic response (this would be replaced by a real LLM call)
        basic_response = f"I've processed your query about '{query}'. As {agent_name}, I would typically respond with insights related to my specialties in {', '.join(personality['specialties'])}."
        
        # Apply personality traits
        personality_type = personality.get("personality", "balanced")
        templates = response_templates.get(personality_type, response_templates["balanced"])
        
        personality_wrapper = random.choice(templates)
        response = personality_wrapper.format(response=basic_response)
        
        # Record this interaction
        self.update_agent_memory(agent_name, {
            "query": query,
            "response": response,
            "context": context
        })
        
        return {
            "response": response,
            "agent_name": agent_name,
            "personality_applied": True,
            "traits_used": personality.get("traits", [])
        }
    
    def list_agents(self):
        """List all available agents with their basic info"""
        agent_list = []
        
        for name, memory in self.agents.items():
            agent_list.append({
                "name": name,
                "personality_type": memory["personality"].get("personality", "balanced"),
                "specialties": memory["personality"].get("specialties", ["general assistance"]),
                "last_updated": memory.get("last_updated", "")
            })
        
        return {"agents": agent_list, "count": len(agent_list)}

# Create a singleton instance
agent_personality_service = AgentPersonalityService()