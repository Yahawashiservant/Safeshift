"""
ScrollChain Personality Matrix (Layer 44)
Implements agent personalities, memory, and behavioral patterns
"""

import os
import json
import logging
import uuid
from datetime import datetime
from services.perplexity_service import perplexity_service

logger = logging.getLogger(__name__)

# Ensure agents directory exists
AGENTS_DIR = "agents"
os.makedirs(AGENTS_DIR, exist_ok=True)

class AgentPersonalityService:
    """Layer 44: Scrollchain Personality Matrix Service"""
    
    def __init__(self):
        self.personalities = {
            "FilmBot": {
                "traits": ["creative", "analytical", "detail-oriented"],
                "personality": "FilmBot is creative and analytical, focused on content creation and digital asset management.",
                "tone": "professional but creative",
                "specialties": ["content analysis", "media optimization", "digital rights"]
            },
            "ScrollAgent": {
                "traits": ["data-driven", "predictive", "thorough"],
                "personality": "ScrollAgent is data-driven and analytical, specializing in blockchain analysis and prediction.",
                "tone": "professional and precise",
                "specialties": ["market analysis", "blockchain trends", "tokenomics"]
            },
            "BitForce": {
                "traits": ["vigilant", "security-focused", "systematic"],
                "personality": "BitForce is vigilant and systematic, protecting blockchain integrity and system security.",
                "tone": "authoritative and precise",
                "specialties": ["security monitoring", "threat detection", "integrity verification"]
            },
            "VaultBot": {
                "traits": ["protective", "methodical", "trustworthy"],
                "personality": "VaultBot is methodical and trustworthy, managing digital assets with care and precision.",
                "tone": "reassuring and precise",
                "specialties": ["asset management", "vault organization", "yield optimization"]
            },
            "HealerBot": {
                "traits": ["nurturing", "detail-oriented", "proactive"],
                "personality": "HealerBot is nurturing and proactive, providing health insights and wellness guidance.",
                "tone": "compassionate and informative",
                "specialties": ["health monitoring", "wellness guidance", "preventative care"]
            }
        }
        
        # Initialize personality files for each predefined agent
        for agent_name, personality in self.personalities.items():
            self._ensure_agent_memory(agent_name, personality)
    
    def _ensure_agent_memory(self, agent_name, personality=None):
        """Ensure an agent has a memory file with personality traits"""
        memory_file = os.path.join(AGENTS_DIR, f"{agent_name.lower()}.json")
        
        if os.path.exists(memory_file):
            # Load existing memory
            try:
                with open(memory_file, 'r') as f:
                    memory = json.load(f)
                logger.info(f"Loaded memory for agent {agent_name}")
                return memory
            except Exception as e:
                logger.error(f"Error loading memory for {agent_name}: {e}")
        
        # Create new memory file
        memory = {
            "agent_id": str(uuid.uuid4()),
            "name": agent_name,
            "personality": personality or {
                "traits": ["adaptive", "helpful", "responsive"],
                "tone": "professional",
                "specialties": []
            },
            "memory": {
                "interactions": [],
                "knowledge_base": {},
                "preferences": {}
            },
            "conversation_fingerprint": {},
            "created_at": datetime.utcnow().isoformat(),
            "last_active": datetime.utcnow().isoformat()
        }
        
        try:
            with open(memory_file, 'w') as f:
                json.dump(memory, f, indent=2)
            logger.info(f"Created memory file for agent {agent_name}")
            return memory
        except Exception as e:
            logger.error(f"Error creating memory for {agent_name}: {e}")
            return None
    
    def mint_agent(self, name, traits=None, description=None, specialties=None):
        """Mint a new agent with specific personality traits"""
        try:
            # Check if agent already exists
            memory_file = os.path.join(AGENTS_DIR, f"{name.lower()}.json")
            if os.path.exists(memory_file):
                logger.warning(f"Agent {name} already exists")
                return {"error": f"Agent {name} already exists"}
            
            # Generate agent description if not provided
            if not description:
                traits_text = ", ".join(traits or ["adaptive", "helpful"])
                description = f"{name} is a specialized ScrollChain agent with {traits_text} traits."
            
            # Create personality profile
            personality = {
                "traits": traits or ["adaptive", "helpful", "responsive"],
                "personality": description,
                "tone": "professional",
                "specialties": specialties or []
            }
            
            # Generate behavioral pattern using Perplexity
            behavior_prompt = f"Generate a behavioral pattern for an AI agent named {name} with these traits: {', '.join(personality['traits'])}. Specialties: {', '.join(personality['specialties'])}."
            
            behavior_response = perplexity_service.generate_agent_response(
                "PersonalityDesigner", 
                behavior_prompt
            )
            
            if "error" not in behavior_response:
                personality["behavior_pattern"] = behavior_response["response"]
            else:
                personality["behavior_pattern"] = f"{name} operates according to its core traits and specialties."
            
            # Create the agent memory
            memory = self._ensure_agent_memory(name, personality)
            
            if memory:
                return {
                    "id": memory["agent_id"],
                    "name": name,
                    "personality": personality,
                    "status": "minted",
                    "timestamp": datetime.utcnow().isoformat()
                }
            else:
                return {"error": f"Failed to mint agent {name}"}
                
        except Exception as e:
            logger.exception(f"Error minting agent: {e}")
            return {"error": str(e)}
    
    def get_agent_personality(self, agent_name):
        """Get the personality profile for an agent"""
        try:
            memory_file = os.path.join(AGENTS_DIR, f"{agent_name.lower()}.json")
            
            if not os.path.exists(memory_file):
                # Check if it's one of our predefined personalities
                if agent_name in self.personalities:
                    return {
                        "name": agent_name,
                        "personality": self.personalities[agent_name],
                        "status": "predefined"
                    }
                return {"error": f"Agent {agent_name} not found"}
            
            with open(memory_file, 'r') as f:
                memory = json.load(f)
            
            return {
                "id": memory.get("agent_id"),
                "name": agent_name,
                "personality": memory.get("personality", {}),
                "created_at": memory.get("created_at"),
                "last_active": memory.get("last_active")
            }
                
        except Exception as e:
            logger.exception(f"Error getting agent personality: {e}")
            return {"error": str(e)}
    
    def update_agent_memory(self, agent_name, interaction_data):
        """Update an agent's memory with new interaction data"""
        try:
            memory_file = os.path.join(AGENTS_DIR, f"{agent_name.lower()}.json")
            
            if not os.path.exists(memory_file):
                logger.warning(f"Agent {agent_name} not found, creating new memory")
                memory = self._ensure_agent_memory(agent_name)
                if not memory:
                    return {"error": f"Failed to create memory for {agent_name}"}
            else:
                with open(memory_file, 'r') as f:
                    memory = json.load(f)
            
            # Add the interaction to memory
            interaction = {
                "timestamp": datetime.utcnow().isoformat(),
                "type": interaction_data.get("type", "conversation"),
                "content": interaction_data.get("content", ""),
                "metadata": interaction_data.get("metadata", {})
            }
            
            memory["memory"]["interactions"].append(interaction)
            
            # Update last active timestamp
            memory["last_active"] = datetime.utcnow().isoformat()
            
            # Save updated memory
            with open(memory_file, 'w') as f:
                json.dump(memory, f, indent=2)
            
            return {
                "id": memory["agent_id"],
                "name": agent_name,
                "interaction_added": True,
                "memory_size": len(memory["memory"]["interactions"])
            }
                
        except Exception as e:
            logger.exception(f"Error updating agent memory: {e}")
            return {"error": str(e)}
    
    def generate_response_with_personality(self, agent_name, query, context=None):
        """Generate a response from an agent with its personality traits"""
        try:
            # Get agent personality
            personality_info = self.get_agent_personality(agent_name)
            
            if "error" in personality_info:
                return personality_info
            
            personality = personality_info.get("personality", {})
            
            # Create a prompt that incorporates the agent's personality
            traits = ", ".join(personality.get("traits", ["adaptive"]))
            specialties = ", ".join(personality.get("specialties", []))
            tone = personality.get("tone", "professional")
            
            # Build a detailed system message for Perplexity
            system_message = f"You are {agent_name}, a ScrollChain agent with these traits: {traits}. "
            system_message += f"Your specialties include: {specialties}. "
            system_message += f"Respond in a {tone} tone, staying true to your personality."
            
            # If there's a specific personality description, add it
            if "personality" in personality and isinstance(personality["personality"], str):
                system_message += f" {personality['personality']}"
            
            # Generate response using Perplexity
            response = perplexity_service.generate_agent_response(
                agent_name,
                query,
                context=context
            )
            
            # Record this interaction in the agent's memory
            self.update_agent_memory(agent_name, {
                "type": "query_response",
                "content": {
                    "query": query,
                    "response": response.get("response", "")
                },
                "metadata": {
                    "context_provided": bool(context)
                }
            })
            
            return {
                "agent": agent_name,
                "response": response.get("response", ""),
                "timestamp": datetime.utcnow().isoformat(),
                "personality_applied": True,
                "traits_used": personality.get("traits", [])
            }
                
        except Exception as e:
            logger.exception(f"Error generating personality-based response: {e}")
            return {"error": str(e)}
    
    def list_agents(self):
        """List all available agents with their basic info"""
        try:
            agents = []
            
            # Add predefined agents
            for name, personality in self.personalities.items():
                agents.append({
                    "name": name,
                    "traits": personality.get("traits", []),
                    "type": "predefined"
                })
            
            # Add custom minted agents
            for filename in os.listdir(AGENTS_DIR):
                if filename.endswith('.json'):
                    agent_name = filename[:-5]  # Remove .json extension
                    
                    # Skip if already added as predefined
                    if any(a["name"].lower() == agent_name for a in agents):
                        continue
                    
                    try:
                        with open(os.path.join(AGENTS_DIR, filename), 'r') as f:
                            memory = json.load(f)
                            
                        agents.append({
                            "id": memory.get("agent_id"),
                            "name": memory.get("name", agent_name),
                            "traits": memory.get("personality", {}).get("traits", []),
                            "type": "custom",
                            "created_at": memory.get("created_at")
                        })
                    except Exception as e:
                        logger.error(f"Error reading agent file {filename}: {e}")
            
            return {"agents": agents, "count": len(agents)}
                
        except Exception as e:
            logger.exception(f"Error listing agents: {e}")
            return {"error": str(e)}

# Create a singleton instance
agent_personality_service = AgentPersonalityService()