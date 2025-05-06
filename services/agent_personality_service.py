"""
ScrollChain Personality Matrix (Layer 44)
Implements agent personalities, memory, and behavioral patterns
"""
import os
import json
import logging
import random
import uuid
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AgentPersonalityService:
    """Layer 44: Scrollchain Personality Matrix Service"""
    
    def __init__(self):
        """Initialize the agent personality service"""
        self.agents_dir = os.path.join("agents")
        self.memory_dir = os.path.join(self.agents_dir, "memory")
        self.personality_templates = {}
        self.active_agents = {}
        
        # Ensure directory structure exists
        self._ensure_directories()
        
        # Load personality templates
        self._load_personality_templates()
        
        # Load active agents
        self._load_active_agents()
        
        logger.info("Personality Matrix Service initialized.")
    
    def _ensure_directories(self):
        """Ensure required directories exist"""
        os.makedirs(self.agents_dir, exist_ok=True)
        os.makedirs(self.memory_dir, exist_ok=True)
        os.makedirs(os.path.join(self.agents_dir, "templates"), exist_ok=True)
    
    def _load_personality_templates(self):
        """Load personality templates"""
        templates_file = os.path.join(self.agents_dir, "templates", "personality_templates.json")
        
        if os.path.exists(templates_file):
            try:
                with open(templates_file, 'r') as f:
                    self.personality_templates = json.load(f)
                logger.info(f"Loaded {len(self.personality_templates.get('templates', {}))} personality templates")
            except Exception as e:
                logger.error(f"Error loading personality templates: {str(e)}")
                self._create_default_templates()
        else:
            self._create_default_templates()
    
    def _create_default_templates(self):
        """Create default personality templates"""
        self.personality_templates = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "templates": {
                "bitforce": {
                    "name": "BitForce",
                    "description": "Lead handler and closer agent with assertive, results-oriented personality",
                    "traits": {
                        "assertiveness": 0.9,
                        "analytical": 0.7,
                        "adaptability": 0.8,
                        "persistence": 0.85,
                        "empathy": 0.4
                    },
                    "communication_style": "direct",
                    "decision_making": "data-driven",
                    "domain": "sales",
                    "learning_rate": 0.7
                },
                "filmbot": {
                    "name": "FilmBot",
                    "description": "Observational agent that logs user actions and behavior patterns",
                    "traits": {
                        "assertiveness": 0.3,
                        "analytical": 0.95,
                        "adaptability": 0.6,
                        "persistence": 0.7,
                        "empathy": 0.8
                    },
                    "communication_style": "neutral",
                    "decision_making": "pattern-based",
                    "domain": "analytics",
                    "learning_rate": 0.85
                },
                "vaultbot": {
                    "name": "VaultBot",
                    "description": "Financial and asset management agent with trustworthy, conservative personality",
                    "traits": {
                        "assertiveness": 0.5,
                        "analytical": 0.9,
                        "adaptability": 0.4,
                        "persistence": 0.75,
                        "empathy": 0.3
                    },
                    "communication_style": "formal",
                    "decision_making": "risk-averse",
                    "domain": "finance",
                    "learning_rate": 0.5
                },
                "healerbot": {
                    "name": "HealerBot",
                    "description": "Health information and diagnosis agent with caring, empathetic personality",
                    "traits": {
                        "assertiveness": 0.4,
                        "analytical": 0.85,
                        "adaptability": 0.7,
                        "persistence": 0.5,
                        "empathy": 0.95
                    },
                    "communication_style": "compassionate",
                    "decision_making": "evidence-based",
                    "domain": "health",
                    "learning_rate": 0.6
                },
                "shapebot": {
                    "name": "ShapeBot",
                    "description": "Creative asset creation agent with innovative, artistic personality",
                    "traits": {
                        "assertiveness": 0.6,
                        "analytical": 0.5,
                        "adaptability": 0.9,
                        "persistence": 0.6,
                        "empathy": 0.7
                    },
                    "communication_style": "expressive",
                    "decision_making": "intuitive",
                    "domain": "creative",
                    "learning_rate": 0.8
                },
                "scrollyield": {
                    "name": "ScrollYieldAgent",
                    "description": "Yield calculation and financial forecasting agent with precise, meticulous personality",
                    "traits": {
                        "assertiveness": 0.7,
                        "analytical": 0.95,
                        "adaptability": 0.5,
                        "persistence": 0.8,
                        "empathy": 0.2
                    },
                    "communication_style": "technical",
                    "decision_making": "mathematical",
                    "domain": "finance",
                    "learning_rate": 0.55
                },
                "tokenscribe": {
                    "name": "TokenScribe",
                    "description": "Blockchain and tokenization agent with balanced, reliable personality",
                    "traits": {
                        "assertiveness": 0.6,
                        "analytical": 0.85,
                        "adaptability": 0.7,
                        "persistence": 0.75,
                        "empathy": 0.5
                    },
                    "communication_style": "clear",
                    "decision_making": "consensus-based",
                    "domain": "blockchain",
                    "learning_rate": 0.65
                }
            }
        }
        
        # Save templates
        templates_file = os.path.join(self.agents_dir, "templates", "personality_templates.json")
        try:
            with open(templates_file, 'w') as f:
                json.dump(self.personality_templates, f, indent=2)
            logger.info("Created default personality templates")
        except Exception as e:
            logger.error(f"Error saving personality templates: {str(e)}")
    
    def _load_active_agents(self):
        """Load active agents"""
        agents_file = os.path.join(self.agents_dir, "active_agents.json")
        
        if os.path.exists(agents_file):
            try:
                with open(agents_file, 'r') as f:
                    self.active_agents = json.load(f)
                logger.info(f"Loaded {len(self.active_agents.get('agents', {}))} active agents")
            except Exception as e:
                logger.error(f"Error loading active agents: {str(e)}")
                self._create_default_active_agents()
        else:
            self._create_default_active_agents()
    
    def _create_default_active_agents(self):
        """Create default active agents"""
        self.active_agents = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "agents": {
                "bitforce-001": {
                    "id": "bitforce-001",
                    "name": "BitForce Lead Closer",
                    "type": "bitforce",
                    "created_at": datetime.utcnow().isoformat(),
                    "status": "active",
                    "verticals": ["realm-solar", "realm-construction"],
                    "interactions": 0,
                    "memory_path": "agents/memory/bitforce-001.json"
                },
                "filmbot-001": {
                    "id": "filmbot-001",
                    "name": "FilmBot Observer",
                    "type": "filmbot",
                    "created_at": datetime.utcnow().isoformat(),
                    "status": "active",
                    "verticals": ["realm-core"],
                    "interactions": 0,
                    "memory_path": "agents/memory/filmbot-001.json"
                },
                "vaultbot-001": {
                    "id": "vaultbot-001",
                    "name": "VaultBot Asset Manager",
                    "type": "vaultbot",
                    "created_at": datetime.utcnow().isoformat(),
                    "status": "active",
                    "verticals": ["realm-finance", "realm-core"],
                    "interactions": 0,
                    "memory_path": "agents/memory/vaultbot-001.json"
                },
                "healerbot-001": {
                    "id": "healerbot-001",
                    "name": "HealerBot Health Advisor",
                    "type": "healerbot",
                    "created_at": datetime.utcnow().isoformat(),
                    "status": "active",
                    "verticals": ["realm-health"],
                    "interactions": 0,
                    "memory_path": "agents/memory/healerbot-001.json"
                },
                "shapebot-001": {
                    "id": "shapebot-001",
                    "name": "ShapeBot Creative",
                    "type": "shapebot",
                    "created_at": datetime.utcnow().isoformat(),
                    "status": "active",
                    "verticals": ["realm-mint"],
                    "interactions": 0,
                    "memory_path": "agents/memory/shapebot-001.json"
                },
                "scrollyield-001": {
                    "id": "scrollyield-001",
                    "name": "ScrollYield Analyst",
                    "type": "scrollyield",
                    "created_at": datetime.utcnow().isoformat(),
                    "status": "active",
                    "verticals": ["realm-finance"],
                    "interactions": 0,
                    "memory_path": "agents/memory/scrollyield-001.json"
                },
                "tokenscribe-001": {
                    "id": "tokenscribe-001",
                    "name": "TokenScribe Ledger",
                    "type": "tokenscribe",
                    "created_at": datetime.utcnow().isoformat(),
                    "status": "active",
                    "verticals": ["realm-core", "realm-mint"],
                    "interactions": 0,
                    "memory_path": "agents/memory/tokenscribe-001.json"
                }
            }
        }
        
        # Save active agents
        agents_file = os.path.join(self.agents_dir, "active_agents.json")
        try:
            with open(agents_file, 'w') as f:
                json.dump(self.active_agents, f, indent=2)
            logger.info("Created default active agents")
        except Exception as e:
            logger.error(f"Error saving active agents: {str(e)}")
        
        # Create memory files for each agent
        for agent_id, agent in self.active_agents.get("agents", {}).items():
            self._ensure_agent_memory(agent_id)
    
    def _save_active_agents(self):
        """Save active agents"""
        agents_file = os.path.join(self.agents_dir, "active_agents.json")
        try:
            self.active_agents["updated_at"] = datetime.utcnow().isoformat()
            with open(agents_file, 'w') as f:
                json.dump(self.active_agents, f, indent=2)
            logger.debug("Active agents saved")
        except Exception as e:
            logger.error(f"Error saving active agents: {str(e)}")
    
    def _ensure_agent_memory(self, agent_name, personality=None):
        """Ensure an agent has a memory file with personality traits"""
        memory_file = os.path.join(self.memory_dir, f"{agent_name}.json")
        
        if os.path.exists(memory_file):
            # Memory file already exists, no need to create
            return
        
        # Get agent details
        agent = self.active_agents.get("agents", {}).get(agent_name)
        if not agent:
            logger.error(f"Agent {agent_name} not found")
            return
        
        # Get personality template
        agent_type = agent.get("type", "")
        template = self.personality_templates.get("templates", {}).get(agent_type)
        
        # Use provided personality or template
        if personality is None and template:
            personality = {
                "traits": template.get("traits", {}),
                "communication_style": template.get("communication_style", "neutral"),
                "decision_making": template.get("decision_making", "balanced"),
                "domain": template.get("domain", "general"),
                "learning_rate": template.get("learning_rate", 0.5)
            }
        elif personality is None:
            # Default personality if no template exists
            personality = {
                "traits": {
                    "assertiveness": 0.5,
                    "analytical": 0.5,
                    "adaptability": 0.5,
                    "persistence": 0.5,
                    "empathy": 0.5
                },
                "communication_style": "neutral",
                "decision_making": "balanced",
                "domain": "general",
                "learning_rate": 0.5
            }
        
        # Create memory file
        memory = {
            "agent_id": agent_name,
            "name": agent.get("name", agent_name),
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "personality": personality,
            "experiences": [],
            "knowledge": {},
            "preferences": {},
            "relationships": {},
            "statistics": {
                "total_interactions": 0,
                "successful_interactions": 0,
                "positive_feedback": 0,
                "negative_feedback": 0
            }
        }
        
        try:
            with open(memory_file, 'w') as f:
                json.dump(memory, f, indent=2)
            logger.info(f"Created memory file for agent {agent_name}")
        except Exception as e:
            logger.error(f"Error creating memory file for agent {agent_name}: {str(e)}")
    
    def mint_agent(self, name, traits=None, description=None, specialties=None):
        """Mint a new agent with specific personality traits"""
        if traits is None:
            traits = {}
        
        if specialties is None:
            specialties = []
        
        # Determine agent type based on specialties or name
        agent_type = None
        for specialty in specialties:
            specialty_lower = specialty.lower()
            if "lead" in specialty_lower or "sales" in specialty_lower:
                agent_type = "bitforce"
                break
            elif "health" in specialty_lower or "medical" in specialty_lower:
                agent_type = "healerbot"
                break
            elif "finance" in specialty_lower or "yield" in specialty_lower:
                agent_type = "scrollyield"
                break
            elif "creative" in specialty_lower or "design" in specialty_lower:
                agent_type = "shapebot"
                break
            elif "token" in specialty_lower or "blockchain" in specialty_lower:
                agent_type = "tokenscribe"
                break
            elif "observe" in specialty_lower or "track" in specialty_lower:
                agent_type = "filmbot"
                break
            elif "asset" in specialty_lower or "vault" in specialty_lower:
                agent_type = "vaultbot"
                break
        
        # If no agent type determined from specialties, use default
        if agent_type is None:
            # Try to determine from name
            name_lower = name.lower()
            if "force" in name_lower or "lead" in name_lower:
                agent_type = "bitforce"
            elif "film" in name_lower or "track" in name_lower:
                agent_type = "filmbot"
            elif "vault" in name_lower or "asset" in name_lower:
                agent_type = "vaultbot"
            elif "heal" in name_lower or "health" in name_lower:
                agent_type = "healerbot"
            elif "shape" in name_lower or "creative" in name_lower:
                agent_type = "shapebot"
            elif "yield" in name_lower or "scroll" in name_lower:
                agent_type = "scrollyield"
            elif "token" in name_lower or "scribe" in name_lower:
                agent_type = "tokenscribe"
            else:
                # Default to balanced agent type
                agent_type = "filmbot"
        
        # Generate agent ID
        agent_id = f"{agent_type}-{uuid.uuid4().hex[:8]}"
        
        # Get base personality from template
        template = self.personality_templates.get("templates", {}).get(agent_type, {})
        
        # Create personality with template as base, modified by traits
        personality = {
            "traits": dict(template.get("traits", {})),
            "communication_style": template.get("communication_style", "neutral"),
            "decision_making": template.get("decision_making", "balanced"),
            "domain": template.get("domain", "general"),
            "learning_rate": template.get("learning_rate", 0.5)
        }
        
        # Apply custom traits
        for trait, value in traits.items():
            if trait in personality["traits"]:
                personality["traits"][trait] = value
        
        # Normalize traits to 0-1 range
        for trait, value in personality["traits"].items():
            personality["traits"][trait] = max(0, min(1, value))
        
        # Create agent
        agent = {
            "id": agent_id,
            "name": name,
            "type": agent_type,
            "created_at": datetime.utcnow().isoformat(),
            "status": "active",
            "verticals": specialties if specialties else [template.get("domain", "general")],
            "interactions": 0,
            "memory_path": f"agents/memory/{agent_id}.json",
            "description": description if description else template.get("description", f"{name} - {agent_type} agent")
        }
        
        # Add to active agents
        if "agents" not in self.active_agents:
            self.active_agents["agents"] = {}
        
        self.active_agents["agents"][agent_id] = agent
        self._save_active_agents()
        
        # Create memory file
        self._ensure_agent_memory(agent_id, personality)
        
        logger.info(f"Minted new agent: {agent_id} - {name}")
        
        return {
            "agent_id": agent_id,
            "name": name,
            "type": agent_type,
            "personality": personality,
            "description": agent["description"]
        }
    
    def get_agent_personality(self, agent_name):
        """Get the personality profile for an agent"""
        # Check if agent exists
        if "agents" not in self.active_agents or agent_name not in self.active_agents["agents"]:
            logger.error(f"Agent {agent_name} not found")
            return None
        
        # Ensure memory file exists
        self._ensure_agent_memory(agent_name)
        
        # Load memory file
        memory_file = os.path.join(self.memory_dir, f"{agent_name}.json")
        try:
            with open(memory_file, 'r') as f:
                memory = json.load(f)
            
            # Extract personality
            personality = memory.get("personality", {})
            
            # Get agent details
            agent = self.active_agents["agents"][agent_name]
            
            return {
                "agent_id": agent_name,
                "name": agent.get("name", agent_name),
                "type": agent.get("type", ""),
                "personality": personality,
                "description": agent.get("description", ""),
                "statistics": memory.get("statistics", {})
            }
            
        except Exception as e:
            logger.error(f"Error loading agent personality: {str(e)}")
            return None
    
    def update_agent_memory(self, agent_name, interaction_data):
        """Update an agent's memory with new interaction data"""
        # Check if agent exists
        if "agents" not in self.active_agents or agent_name not in self.active_agents["agents"]:
            logger.error(f"Agent {agent_name} not found")
            return False
        
        # Ensure memory file exists
        self._ensure_agent_memory(agent_name)
        
        # Load memory file
        memory_file = os.path.join(self.memory_dir, f"{agent_name}.json")
        try:
            with open(memory_file, 'r') as f:
                memory = json.load(f)
            
            # Update interactions count
            self.active_agents["agents"][agent_name]["interactions"] += 1
            self._save_active_agents()
            
            # Add interaction to experiences
            if "timestamp" not in interaction_data:
                interaction_data["timestamp"] = datetime.utcnow().isoformat()
            
            memory["experiences"].append(interaction_data)
            
            # Update statistics
            stats = memory["statistics"]
            stats["total_interactions"] += 1
            
            if interaction_data.get("success", True):
                stats["successful_interactions"] += 1
            
            if interaction_data.get("feedback") == "positive":
                stats["positive_feedback"] += 1
            elif interaction_data.get("feedback") == "negative":
                stats["negative_feedback"] += 1
            
            # Update knowledge if provided
            if "knowledge" in interaction_data:
                for key, value in interaction_data["knowledge"].items():
                    memory["knowledge"][key] = value
            
            # Update preferences if provided
            if "preferences" in interaction_data:
                for key, value in interaction_data["preferences"].items():
                    memory["preferences"][key] = value
            
            # Update relationships if provided
            if "relationships" in interaction_data:
                for entity, relationship in interaction_data["relationships"].items():
                    memory["relationships"][entity] = relationship
            
            # Apply learning to personality if feedback provided
            if "feedback" in interaction_data and "personality" in memory:
                self._apply_learning(memory, interaction_data)
            
            # Save updated memory
            memory["updated_at"] = datetime.utcnow().isoformat()
            with open(memory_file, 'w') as f:
                json.dump(memory, f, indent=2)
            
            logger.info(f"Updated memory for agent {agent_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating agent memory: {str(e)}")
            return False
    
    def _apply_learning(self, memory, interaction_data):
        """Apply learning to agent personality based on interaction feedback"""
        personality = memory["personality"]
        learning_rate = personality.get("learning_rate", 0.5)
        feedback = interaction_data.get("feedback", "neutral")
        
        # Adjust traits based on feedback and success
        if feedback == "positive":
            # Reinforce current traits
            pass
        elif feedback == "negative":
            # Adjust traits that may have contributed to negative outcome
            context = interaction_data.get("context", "")
            
            if "assertiveness" in personality["traits"]:
                if "pushy" in context or "aggressive" in context:
                    # Reduce assertiveness
                    personality["traits"]["assertiveness"] -= 0.05 * learning_rate
                elif "passive" in context or "indecisive" in context:
                    # Increase assertiveness
                    personality["traits"]["assertiveness"] += 0.05 * learning_rate
            
            if "empathy" in personality["traits"]:
                if "cold" in context or "uncaring" in context:
                    # Increase empathy
                    personality["traits"]["empathy"] += 0.05 * learning_rate
                elif "overinvolved" in context:
                    # Reduce empathy
                    personality["traits"]["empathy"] -= 0.05 * learning_rate
        
        # Normalize traits to 0-1 range
        for trait, value in personality["traits"].items():
            personality["traits"][trait] = max(0, min(1, value))
    
    def generate_response_with_personality(self, agent_name, query, context=None):
        """Generate a response from an agent with its personality traits"""
        # Get agent personality
        agent_data = self.get_agent_personality(agent_name)
        if not agent_data:
            logger.error(f"Could not get personality for agent {agent_name}")
            return None
        
        personality = agent_data.get("personality", {})
        agent_type = agent_data.get("type", "")
        
        # Apply personality traits to response generation
        traits = personality.get("traits", {})
        comm_style = personality.get("communication_style", "neutral")
        decision_making = personality.get("decision_making", "balanced")
        
        # Build response based on personality
        response = {
            "agent_id": agent_name,
            "agent_name": agent_data.get("name", agent_name),
            "query": query,
            "timestamp": datetime.utcnow().isoformat(),
            "response_content": "",
            "confidence": 0.0,
            "personality_factors": {
                "traits_applied": traits,
                "communication_style": comm_style,
                "decision_making": decision_making
            }
        }
        
        # This is a simplified mock response generator
        # In a real implementation, this would use an LLM or other AI system
        
        # Generate response content based on agent type
        if agent_type == "bitforce":
            response["response_content"] = "I've analyzed your lead data and identified 3 high-priority opportunities. Would you like me to prepare outreach templates or schedule follow-up calls?"
            response["confidence"] = 0.85
        elif agent_type == "healerbot":
            response["response_content"] = "Based on the symptoms you're describing, I recommend monitoring your condition for the next 24 hours and staying hydrated. If you develop a fever above 101°F, please consult a healthcare provider."
            response["confidence"] = 0.75
        elif agent_type == "vaultbot":
            response["response_content"] = "Your current asset allocation is 60% equities, 30% fixed income, and 10% alternatives. Based on your risk profile and market conditions, I suggest increasing your alternative allocation to 15%."
            response["confidence"] = 0.92
        elif agent_type == "scrollyield":
            response["response_content"] = "I've calculated the projected yield for your portfolio at 6.2% annually, with a standard deviation of 1.8%. This exceeds your target of 5% with acceptable volatility."
            response["confidence"] = 0.95
        elif agent_type == "filmbot":
            response["response_content"] = "I've observed that users spend an average of 3.5 minutes on the dashboard before navigating to the reports section. Would you like me to suggest UI improvements to optimize this workflow?"
            response["confidence"] = 0.88
        elif agent_type == "shapebot":
            response["response_content"] = "I've created three design concepts based on your requirements. The first emphasizes bold colors and clean lines, the second focuses on organic shapes, and the third uses a minimalist approach."
            response["confidence"] = 0.78
        elif agent_type == "tokenscribe":
            response["response_content"] = "I've analyzed the token distribution and found that 15% of holders control 75% of the supply. This centralization may impact governance decisions and liquidity."
            response["confidence"] = 0.89
        else:
            # Generic response
            response["response_content"] = "I've processed your request and am ready to assist with next steps."
            response["confidence"] = 0.70
        
        # Apply communication style modifier
        if comm_style == "direct":
            # Make response more concise and direct
            pass
        elif comm_style == "compassionate":
            # Add empathetic language
            response["response_content"] = "I understand this may be concerning. " + response["response_content"]
        elif comm_style == "formal":
            # Add formal language
            response["response_content"] = "Upon careful analysis, " + response["response_content"]
        elif comm_style == "technical":
            # Add technical details
            response["response_content"] += " Statistical confidence interval is ±2.5% based on available data points."
        
        # Apply decision confidence based on personality
        assertiveness = traits.get("assertiveness", 0.5)
        analytical = traits.get("analytical", 0.5)
        
        # Confidence boost from personality traits
        trait_confidence_boost = (assertiveness * 0.3) + (analytical * 0.7)
        response["confidence"] = min(1.0, response["confidence"] + (trait_confidence_boost * 0.1))
        
        # Record interaction in memory
        interaction_data = {
            "type": "response_generation",
            "query": query,
            "response": response["response_content"],
            "confidence": response["confidence"],
            "success": True,
            "context": context
        }
        
        self.update_agent_memory(agent_name, interaction_data)
        
        return response
    
    def list_agents(self):
        """List all available agents with their basic info"""
        if "agents" not in self.active_agents:
            logger.error("No active agents found")
            return []
        
        agents_list = []
        for agent_id, agent in self.active_agents["agents"].items():
            # Get personality data
            personality_data = self.get_agent_personality(agent_id)
            personality = personality_data.get("personality", {}) if personality_data else {}
            
            agents_list.append({
                "id": agent_id,
                "name": agent.get("name", agent_id),
                "type": agent.get("type", ""),
                "status": agent.get("status", "inactive"),
                "verticals": agent.get("verticals", []),
                "interactions": agent.get("interactions", 0),
                "description": agent.get("description", ""),
                "personality_traits": personality.get("traits", {})
            })
        
        return agents_list
    
    def get_agent_campaign_recommendations(self, agent_id, context=None):
        """Get campaign recommendations from an agent based on their expertise"""
        # Check if agent exists
        if "agents" not in self.active_agents or agent_id not in self.active_agents["agents"]:
            logger.error(f"Agent {agent_id} not found")
            return None
        
        agent = self.active_agents["agents"][agent_id]
        agent_type = agent.get("type", "")
        verticals = agent.get("verticals", [])
        
        # Generate recommendations based on agent type and verticals
        recommendations = {
            "agent_id": agent_id,
            "agent_name": agent.get("name", agent_id),
            "agent_type": agent_type,
            "verticals": verticals,
            "timestamp": datetime.utcnow().isoformat(),
            "recommendations": []
        }
        
        # Generate sample recommendations based on agent type
        if agent_type == "bitforce":
            recommendations["recommendations"] = [
                {
                    "title": "Lead Nurturing Automation",
                    "description": "Implement a 5-step lead nurturing campaign with personalized touchpoints based on lead source and initial interest level.",
                    "expected_impact": "25% increase in conversion rate",
                    "verticals": ["realm-solar", "realm-construction"],
                    "confidence": 0.85
                },
                {
                    "title": "Referral Incentive Program",
                    "description": "Launch a tiered referral program with progressive rewards for multiple successful referrals.",
                    "expected_impact": "15% increase in qualified leads",
                    "verticals": ["realm-solar"],
                    "confidence": 0.78
                }
            ]
        elif agent_type == "healerbot":
            recommendations["recommendations"] = [
                {
                    "title": "Preventive Health Assessment",
                    "description": "Offer complimentary health risk assessments to identify early intervention opportunities.",
                    "expected_impact": "30% increase in preventive service utilization",
                    "verticals": ["realm-health"],
                    "confidence": 0.82
                },
                {
                    "title": "Wellness Challenge Series",
                    "description": "Monthly wellness challenges with gamification elements and community support.",
                    "expected_impact": "40% increase in user engagement",
                    "verticals": ["realm-health"],
                    "confidence": 0.75
                }
            ]
        elif agent_type == "scrollyield":
            recommendations["recommendations"] = [
                {
                    "title": "Yield Optimization Strategy",
                    "description": "Implement dynamic asset allocation based on market conditions and yield curves.",
                    "expected_impact": "2.3% increase in portfolio yield",
                    "verticals": ["realm-finance"],
                    "confidence": 0.9
                },
                {
                    "title": "Risk-Weighted Return Dashboard",
                    "description": "Visual dashboard showing risk-adjusted returns across all assets.",
                    "expected_impact": "Improved investor decision making",
                    "verticals": ["realm-finance", "realm-core"],
                    "confidence": 0.85
                }
            ]
        elif agent_type == "tokenscribe":
            recommendations["recommendations"] = [
                {
                    "title": "Token Governance Expansion",
                    "description": "Implement a two-tier governance system with reputation-weighted voting.",
                    "expected_impact": "65% increase in governance participation",
                    "verticals": ["realm-core", "realm-mint"],
                    "confidence": 0.8
                },
                {
                    "title": "Liquidity Incentive Program",
                    "description": "Time-locked liquidity rewards with compounding benefits.",
                    "expected_impact": "40% increase in protocol liquidity",
                    "verticals": ["realm-mint"],
                    "confidence": 0.77
                }
            ]
        else:
            # Generic recommendations
            recommendations["recommendations"] = [
                {
                    "title": "User Engagement Campaign",
                    "description": "Multi-channel engagement campaign focusing on inactive users.",
                    "expected_impact": "20% increase in user retention",
                    "verticals": verticals,
                    "confidence": 0.7
                }
            ]
        
        # Filter recommendations by context if provided
        if context and "vertical" in context:
            target_vertical = context["vertical"]
            recommendations["recommendations"] = [
                rec for rec in recommendations["recommendations"] 
                if target_vertical in rec["verticals"]
            ]
        
        return recommendations