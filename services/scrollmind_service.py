"""
ScrollMind.AI Service - Master Intelligence Assistant (Layer 44+)
Integrates with Perplexity API for intelligent responses across verticals
"""

import os
import json
import logging
import uuid
from datetime import datetime
from services.perplexity_service import perplexity_service
from services.agent_personality_service import agent_personality_service
from services.self_healing_service import self_healing_service
from services.economic_grid_service import economic_grid_service
from services.temporal_dao_service import temporal_dao_service
from services.monetization_service import monetization_service

logger = logging.getLogger(__name__)

# Ensure directories exist
SCROLLMIND_DIR = "scrollmind"
LOGS_DIR = os.path.join("logs", "scrollmind")
MEMORY_DIR = os.path.join(SCROLLMIND_DIR, "memory")

os.makedirs(SCROLLMIND_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)
os.makedirs(MEMORY_DIR, exist_ok=True)

# Logs and session storage
SESSION_LOG = os.path.join(LOGS_DIR, "scrollmind.log")
MEMORY_FILE = os.path.join(MEMORY_DIR, "system_memory.json")

class ScrollMindService:
    """ScrollMind.AI Assistant Service"""
    
    def __init__(self):
        self.verticals = [
            "solar", "health", "finance", "realestate", 
            "construction", "content", "legal", "dao"
        ]
        self.command_types = [
            "query", "deploy", "analyze", "execute", 
            "mint", "simulate", "manage"
        ]
        self.sessions = {}
        self.system_memory = self._load_memory()
        
        # Vertical-specific system prompts
        self.vertical_prompts = {
            "solar": "You are ScrollMind.AI specialized in solar power, sustainability, and renewable energy solutions.",
            "health": "You are ScrollMind.AI specialized in health optimization, medical insights, and wellness strategies.",
            "finance": "You are ScrollMind.AI specialized in financial analysis, market predictions, and economic strategies.",
            "realestate": "You are ScrollMind.AI specialized in real estate markets, property analysis, and investment strategies.",
            "construction": "You are ScrollMind.AI specialized in construction projects, materials, and building technologies.",
            "content": "You are ScrollMind.AI specialized in content creation, distribution, and monetization strategies.",
            "legal": "You are ScrollMind.AI specialized in legal frameworks, contract analysis, and compliance strategies.",
            "dao": "You are ScrollMind.AI specialized in DAO governance, tokenomics, and decentralized organization."
        }
        
        # Default system prompt
        self.default_system_prompt = """You are ScrollMind.AI, the master intelligence assistant for the ScrollChain ecosystem.
You have access to the ScrollChain verticals, agents, vaults, and economic grid.
You can assist with queries, deploy solutions, analyze data, execute commands, mint assets, 
simulate scenarios, and manage the ScrollChain ecosystem."""
    
    def _load_memory(self):
        """Load system memory from file"""
        if os.path.exists(MEMORY_FILE):
            try:
                with open(MEMORY_FILE, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading system memory: {e}")
        
        # Initialize default memory structure
        memory = {
            "system": {
                "first_boot": datetime.utcnow().isoformat(),
                "conversations": 0,
                "commands_executed": 0,
                "favorite_verticals": {},
                "common_queries": {}
            },
            "verticals": {v: {"count": 0, "last_access": None} for v in self.verticals},
            "knowledge_base": {},
            "agent_interactions": {}
        }
        
        self._save_memory(memory)
        return memory
    
    def _save_memory(self, memory=None):
        """Save system memory to file"""
        if memory is None:
            memory = self.system_memory
        
        try:
            with open(MEMORY_FILE, 'w') as f:
                json.dump(memory, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving system memory: {e}")
    
    def _log_interaction(self, session_id, query, response, vertical=None, command_type=None):
        """Log an interaction to the session log"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "session_id": session_id,
            "vertical": vertical,
            "command_type": command_type,
            "query": query,
            "response_length": len(response) if isinstance(response, str) else 0
        }
        
        try:
            # Load existing log if it exists
            logs = []
            if os.path.exists(SESSION_LOG):
                with open(SESSION_LOG, 'r') as f:
                    logs = [line for line in f if line.strip()]
            
            # Append new log entry
            with open(SESSION_LOG, 'a') as f:
                f.write(json.dumps(log_entry) + '\n')
        except Exception as e:
            logger.error(f"Error logging interaction: {e}")
    
    def _update_memory_stats(self, vertical=None, query=None, command_type=None):
        """Update system memory statistics"""
        # Update general stats
        self.system_memory["system"]["conversations"] += 1
        
        # Update vertical stats if provided
        if vertical:
            if vertical in self.system_memory["verticals"]:
                self.system_memory["verticals"][vertical]["count"] += 1
                self.system_memory["verticals"][vertical]["last_access"] = datetime.utcnow().isoformat()
            
            # Update favorite verticals
            favorite_verticals = self.system_memory["system"]["favorite_verticals"]
            favorite_verticals[vertical] = favorite_verticals.get(vertical, 0) + 1
        
        # Update query stats if provided
        if query:
            # Simplify query for stats (first 5 words)
            simple_query = " ".join(query.split()[:5])
            common_queries = self.system_memory["system"]["common_queries"]
            common_queries[simple_query] = common_queries.get(simple_query, 0) + 1
        
        # Update command stats if provided
        if command_type:
            self.system_memory["system"]["commands_executed"] += 1
        
        # Save updates
        self._save_memory()
    
    def create_session(self, user_id=None, vertical=None):
        """Create a new session for a user"""
        session_id = str(uuid.uuid4())
        
        session = {
            "id": session_id,
            "user_id": user_id,
            "vertical": vertical,
            "created_at": datetime.utcnow().isoformat(),
            "last_interaction": datetime.utcnow().isoformat(),
            "conversation_history": [],
            "context": {
                "current_vertical": vertical,
                "last_command": None,
                "last_response": None
            }
        }
        
        self.sessions[session_id] = session
        logger.info(f"Created session {session_id} for user {user_id} in vertical {vertical}")
        
        return {
            "session_id": session_id,
            "created_at": session["created_at"],
            "vertical": vertical
        }
    
    def get_session(self, session_id):
        """Get a session by ID"""
        if session_id in self.sessions:
            return self.sessions[session_id]
        
        # Return a default session structure if not found
        return {
            "id": None,
            "user_id": None,
            "vertical": None,
            "created_at": datetime.utcnow().isoformat(),
            "last_interaction": datetime.utcnow().isoformat(),
            "conversation_history": [],
            "context": {
                "current_vertical": None,
                "last_command": None,
                "last_response": None
            }
        }
    
    def _detect_vertical(self, query):
        """Detect the vertical from a query"""
        query_lower = query.lower()
        
        # Simple keyword matching for vertical detection
        vertical_keywords = {
            "solar": ["solar", "panel", "renewable", "energy", "sustainability"],
            "health": ["health", "medical", "wellness", "fitness", "doctor", "patient"],
            "finance": ["finance", "market", "investment", "stock", "economy", "money"],
            "realestate": ["realestate", "property", "house", "building", "real estate", "housing"],
            "construction": ["construction", "build", "material", "contractor", "project"],
            "content": ["content", "media", "video", "article", "blog", "create"],
            "legal": ["legal", "law", "contract", "compliance", "regulation"],
            "dao": ["dao", "governance", "token", "vote", "proposal", "decentralized"]
        }
        
        # Check for vertical keywords
        for vertical, keywords in vertical_keywords.items():
            if any(keyword in query_lower for keyword in keywords):
                return vertical
        
        # Default to general if no specific vertical detected
        return None
    
    def _detect_command_type(self, query):
        """Detect the command type from a query"""
        query_lower = query.lower()
        
        # Command type detection keywords
        command_keywords = {
            "query": ["what", "how", "why", "when", "where", "who", "explain", "tell me", "show me"],
            "deploy": ["deploy", "launch", "start", "create", "setup", "initialize"],
            "analyze": ["analyze", "examine", "investigate", "research", "study"],
            "execute": ["execute", "run", "perform", "do", "complete", "process"],
            "mint": ["mint", "create nft", "tokenize", "generate token", "nft"],
            "simulate": ["simulate", "model", "predict", "forecast", "project"],
            "manage": ["manage", "update", "modify", "change", "configure", "set"]
        }
        
        # Check for command keywords
        for cmd_type, keywords in command_keywords.items():
            if any(keyword in query_lower for keyword in keywords):
                return cmd_type
        
        # Default to query if no specific command type detected
        return "query"
    
    def _build_system_prompt(self, vertical=None):
        """Build a system prompt based on the vertical"""
        if vertical and vertical in self.vertical_prompts:
            return self.vertical_prompts[vertical]
        return self.default_system_prompt
    
    def _get_context_data(self, vertical=None):
        """Get context data for a response based on vertical"""
        context = {}
        
        try:
            # Get system state
            if os.path.exists('data/state.json'):
                with open('data/state.json', 'r') as f:
                    state = json.load(f)
                context["system_state"] = state
            
            # Get agents info
            agents_result = agent_personality_service.list_agents()
            if "error" not in agents_result:
                context["agents"] = agents_result.get("agents", [])
            
            # Get self-healing status
            context["self_healing"] = self_healing_service.get_status()
            
            # Get vertical-specific context
            if vertical:
                # Get any vertical-specific data from vaults
                vertical_path = os.path.join("vaults", f"realm-{vertical}")
                if os.path.exists(vertical_path):
                    vertical_files = os.listdir(vertical_path)
                    context["vertical_files"] = vertical_files
                    
                    # Load some sample data if available
                    for file in vertical_files:
                        if file.endswith('.json'):
                            try:
                                with open(os.path.join(vertical_path, file), 'r') as f:
                                    data = json.load(f)
                                context[f"vertical_{file}"] = data
                                break  # Just load one file for context
                            except Exception:
                                pass
        except Exception as e:
            logger.error(f"Error getting context data: {e}")
        
        return context
    
    def handle_query(self, session_id, query):
        """Handle a query from a user session"""
        # Get or create session
        session = self.get_session(session_id)
        if not session:
            session_result = self.create_session()
            session_id = session_result["session_id"]
            session = self.get_session(session_id)
        
        # Update session last interaction time
        session["last_interaction"] = datetime.utcnow().isoformat()
        
        # Detect vertical and command type
        vertical = self._detect_vertical(query) or session["context"]["current_vertical"]
        command_type = self._detect_command_type(query)
        
        # Update session context
        session["context"]["current_vertical"] = vertical
        session["context"]["last_command"] = command_type
        
        # Get context data
        context_data = self._get_context_data(vertical)
        
        # Determine if this is a specialized command
        if command_type in ["deploy", "mint", "execute", "simulate"]:
            # Handle specialized commands
            response = self._handle_specialized_command(
                session_id=session_id,
                query=query,
                command_type=command_type,
                vertical=vertical,
                context_data=context_data
            )
        else:
            # Regular query - use Perplexity for response
            system_prompt = self._build_system_prompt(vertical)
            
            # Format context data as additional info
            context_str = ""
            if context_data:
                context_str = "Available system information:\n"
                for key, value in context_data.items():
                    if isinstance(value, dict) or isinstance(value, list):
                        context_str += f"{key}: {json.dumps(value, indent=2)[:200]}...\n"
                    else:
                        context_str += f"{key}: {value}\n"
            
            # Get response from Perplexity
            perplexity_result = perplexity_service.generate_agent_response(
                agent_type="ScrollMind",
                query=query,
                context=context_str
            )
            
            if "error" in perplexity_result:
                response = {
                    "text": f"I apologize, but I encountered an error processing your request: {perplexity_result['error']}",
                    "success": False,
                    "error": perplexity_result["error"]
                }
            else:
                response = {
                    "text": perplexity_result["response"],
                    "success": True,
                    "vertical": vertical,
                    "command_type": command_type
                }
        
        # Add interaction to conversation history
        session["conversation_history"].append({
            "timestamp": datetime.utcnow().isoformat(),
            "query": query,
            "response": response,
            "vertical": vertical,
            "command_type": command_type
        })
        
        # Update session context with last response
        session["context"]["last_response"] = response
        
        # Log interaction
        self._log_interaction(
            session_id=session_id,
            query=query,
            response=response.get("text", "") if isinstance(response, dict) else response,
            vertical=vertical,
            command_type=command_type
        )
        
        # Update memory statistics
        self._update_memory_stats(
            vertical=vertical,
            query=query,
            command_type=command_type
        )
        
        return response
    
    def _handle_specialized_command(self, session_id, query, command_type, vertical, context_data=None):
        """Handle specialized commands like deploy, mint, execute, simulate"""
        if command_type == "deploy":
            return self._handle_deploy_command(query, vertical)
        elif command_type == "mint":
            return self._handle_mint_command(query, vertical)
        elif command_type == "execute":
            return self._handle_execute_command(query, vertical)
        elif command_type == "simulate":
            return self._handle_simulate_command(query, vertical)
        else:
            return {
                "text": f"I'm not sure how to process this {command_type} command. Could you please rephrase it?",
                "success": False,
                "command_type": command_type
            }
    
    def _handle_deploy_command(self, query, vertical):
        """Handle a deploy command"""
        # Extract deployment details from the query
        query_lower = query.lower()
        
        deployment_name = None
        deployment_type = "standard"
        
        # Extract potential deployment name
        if "deploy" in query_lower:
            words = query_lower.split()
            deploy_index = words.index("deploy")
            if deploy_index < len(words) - 1:
                # Next word might be the deployment name
                deployment_name = words[deploy_index + 1]
                
                # Check if it has the word "app" or "service" afterward
                if deploy_index < len(words) - 2 and words[deploy_index + 2] in ["app", "service", "bot", "agent"]:
                    deployment_name += " " + words[deploy_index + 2]
        
        # If still no name, use vertical + generic name
        if not deployment_name or len(deployment_name) < 3:
            deployment_name = f"{vertical.capitalize()} Service"
        
        # For simulation only - in a real system we would actually deploy something
        response = {
            "text": f"I'm initiating the deployment of '{deployment_name}' as a {deployment_type} service in the {vertical} vertical. "
                   f"This deployment would typically connect to your ScrollChain ecosystem through the deployment mesh (Layer 31-40). "
                   f"The service would be registered in your vaults and monitored by the self-healing system (Layer 41).",
            "success": True,
            "command_type": "deploy",
            "deployment": {
                "name": deployment_name,
                "type": deployment_type,
                "vertical": vertical,
                "status": "simulated",
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        
        return response
    
    def _handle_mint_command(self, query, vertical):
        """Handle a mint command for NFTs or tokens"""
        # Extract minting details from the query
        query_lower = query.lower()
        
        asset_name = None
        asset_type = "nft"  # Default to NFT
        
        # Extract potential asset name
        if "mint" in query_lower:
            words = query_lower.split()
            mint_index = words.index("mint")
            if mint_index < len(words) - 1:
                # Next word might be the asset name
                next_words = words[mint_index+1:]
                # Look for a potential name - exclude common words
                exclude_words = ["a", "an", "the", "new", "token", "nft", "asset"]
                potential_name_parts = []
                
                for word in next_words:
                    if word not in exclude_words:
                        potential_name_parts.append(word)
                    if len(potential_name_parts) >= 2:  # Get at most 2 words for the name
                        break
                
                if potential_name_parts:
                    asset_name = " ".join(potential_name_parts).capitalize()
        
        # If still no name, use vertical + generic name
        if not asset_name:
            asset_name = f"{vertical.capitalize()} Asset"
        
        # Determine if this is a token or NFT
        if "token" in query_lower:
            asset_type = "token"
        
        # Create a simulated asset using the monetization service
        try:
            if asset_type == "nft":
                mint_result = monetization_service.create_nft_metadata(
                    name=asset_name,
                    asset_type=vertical,
                    description=f"A {vertical} NFT minted through ScrollMind.AI",
                    creator="ScrollMind.AI",
                    attributes={
                        "vertical": vertical,
                        "command": query,
                        "timestamp": datetime.utcnow().isoformat()
                    }
                )
                
                if "error" in mint_result:
                    return {
                        "text": f"I encountered an error while attempting to mint your NFT: {mint_result['error']}",
                        "success": False,
                        "command_type": "mint",
                        "error": mint_result["error"]
                    }
                
                return {
                    "text": f"I've minted '{asset_name}' as an NFT in the {vertical} vertical. "
                           f"This NFT includes ScrollChain's Monetization DNA (Layer 42) which enables "
                           f"revenue tracking, royalty distribution, and tokenized value. "
                           f"The NFT metadata is stored at {mint_result.get('metadata_path', 'marketplace directory')}.",
                    "success": True,
                    "command_type": "mint",
                    "asset": {
                        "id": mint_result.get("id"),
                        "name": asset_name,
                        "type": asset_type,
                        "vertical": vertical,
                        "status": "minted",
                        "metadata_path": mint_result.get("metadata_path")
                    }
                }
            else:
                # For tokens, we'll simulate the minting
                return {
                    "text": f"I've simulated minting '{asset_name}' as a token in the {vertical} vertical. "
                           f"In a full implementation, this token would be registered with "
                           f"ScrollChain's Economic Grid (Layer 43) for yield calculation and market simulation.",
                    "success": True,
                    "command_type": "mint",
                    "asset": {
                        "id": str(uuid.uuid4()),
                        "name": asset_name,
                        "type": asset_type,
                        "vertical": vertical,
                        "status": "simulated"
                    }
                }
                
        except Exception as e:
            logger.error(f"Error in mint command: {e}")
            return {
                "text": f"I encountered an error while attempting to mint your asset: {str(e)}",
                "success": False,
                "command_type": "mint",
                "error": str(e)
            }
    
    def _handle_execute_command(self, query, vertical):
        """Handle an execute command for agents or actions"""
        # Extract execution details from the query
        query_lower = query.lower()
        
        # Determine if this is an agent execution
        is_agent_execution = any(agent_name.lower() in query_lower for agent_name in 
                                ["filmbot", "scrollagent", "bitforce", "vaultbot", "healerbot"])
        
        if is_agent_execution:
            # Handle agent execution
            agent_name = None
            for name in ["filmbot", "scrollagent", "bitforce", "vaultbot", "healerbot"]:
                if name in query_lower:
                    agent_name = name.capitalize()
                    break
            
            if not agent_name:
                agent_name = "Agent"
            
            # Extract the task for the agent
            task = query_lower.split(agent_name.lower())[1] if agent_name.lower() in query_lower else query
            
            # Generate agent response using personality service
            try:
                agent_result = agent_personality_service.generate_response_with_personality(
                    agent_name=agent_name,
                    query=task
                )
                
                if "error" in agent_result:
                    return {
                        "text": f"I encountered an error while executing {agent_name}: {agent_result['error']}",
                        "success": False,
                        "command_type": "execute",
                        "error": agent_result["error"]
                    }
                
                return {
                    "text": f"**{agent_name} Response:**\n\n{agent_result.get('response', 'No response generated')}",
                    "success": True,
                    "command_type": "execute",
                    "agent": {
                        "name": agent_name,
                        "personality_applied": agent_result.get("personality_applied", False),
                        "traits_used": agent_result.get("traits_used", [])
                    }
                }
            except Exception as e:
                logger.error(f"Error in agent execution: {e}")
                return {
                    "text": f"I encountered an error while executing {agent_name}: {str(e)}",
                    "success": False,
                    "command_type": "execute",
                    "error": str(e)
                }
        else:
            # Generic command execution - simulate an action
            action = query.replace("execute", "").replace("run", "").replace("perform", "").strip()
            
            return {
                "text": f"I've simulated executing the command: '{action}' in the {vertical} vertical. "
                       f"This action would typically be processed by ScrollChain's command infrastructure "
                       f"and monitored by the Self-Healing Network (Layer 41).",
                "success": True,
                "command_type": "execute",
                "action": {
                    "description": action,
                    "vertical": vertical,
                    "status": "simulated",
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
    
    def _handle_simulate_command(self, query, vertical):
        """Handle a simulation command using the Temporal DAO Engine"""
        # Extract simulation details from the query
        query_lower = query.lower()
        
        # Determine simulation type
        simulation_type = None
        days = 30  # Default to 30 days
        token_type = vertical.capitalize() + "Token"  # Default token type
        prophecy_type = "technological_breakthrough"  # Default prophecy type
        
        if "token" in query_lower or "price" in query_lower:
            simulation_type = "token_growth"
            
        elif "yield" in query_lower or "returns" in query_lower:
            simulation_type = "yield_path"
            
        elif "prophecy" in query_lower or "scenario" in query_lower or "future" in query_lower:
            simulation_type = "prophecy"
            
            # Determine prophecy type
            if "crash" in query_lower or "downturn" in query_lower:
                prophecy_type = "market_crash"
            elif "breakthrough" in query_lower or "technology" in query_lower:
                prophecy_type = "technological_breakthrough"
            elif "regulation" in query_lower or "compliance" in query_lower:
                prophecy_type = "regulatory_change"
            elif "partnership" in query_lower or "announcement" in query_lower:
                prophecy_type = "partnership_announcement"
        
        # Extract days if mentioned
        for word in query_lower.split():
            if word.isdigit():
                days = int(word)
                if days > 365:
                    days = 365  # Cap at 1 year
                if days < 5:
                    days = 5  # Minimum of 5 days
        
        # Run the appropriate simulation
        try:
            if simulation_type == "token_growth":
                simulation_result = temporal_dao_service.simulate_token_growth(
                    token_type=token_type,
                    initial_supply=1000000,  # 1 million tokens
                    days=days,
                    market_scenario=None  # Let it choose randomly
                )
                
                if "error" in simulation_result:
                    return {
                        "text": f"I encountered an error while simulating token growth: {simulation_result['error']}",
                        "success": False,
                        "command_type": "simulate",
                        "error": simulation_result["error"]
                    }
                
                # Format the results
                price_change = simulation_result.get("price_change_percent", 0)
                price_direction = "increased" if price_change >= 0 else "decreased"
                
                return {
                    "text": f"I've simulated the growth of {token_type} over {days} days using ScrollChain's "
                           f"Temporal DAO Simulation Engine (Layer 45).\n\n"
                           f"In the {simulation_result.get('market_scenario', 'simulated')} scenario, "
                           f"the token price {price_direction} by {abs(price_change):.2f}%. "
                           f"Initial price: ${simulation_result.get('initial_price', 1.0):.2f}, "
                           f"Final price: ${simulation_result.get('final_price', 1.0):.2f}.\n\n"
                           f"This simulation helps forecast potential token economics for your {vertical} vertical.",
                    "success": True,
                    "command_type": "simulate",
                    "simulation": {
                        "id": simulation_result.get("id"),
                        "type": "token_growth",
                        "days": days,
                        "result": f"{abs(price_change):.2f}% {price_direction}",
                        "token_type": token_type
                    }
                }
                
            elif simulation_type == "yield_path":
                simulation_result = temporal_dao_service.simulate_yield_path(
                    initial_principal=10000,  # $10,000
                    days=days,
                    activity_type=vertical if vertical in ["staking", "liquidity_provision", "content_creation"] else None
                )
                
                if "error" in simulation_result:
                    return {
                        "text": f"I encountered an error while simulating yield path: {simulation_result['error']}",
                        "success": False,
                        "command_type": "simulate",
                        "error": simulation_result["error"]
                    }
                
                # Format the results
                total_yield = simulation_result.get("total_yield", 0)
                yield_percentage = simulation_result.get("yield_percentage", 0)
                
                return {
                    "text": f"I've simulated yield generation for a {simulation_result.get('activity_type', vertical)} "
                           f"investment over {days} days using ScrollChain's Temporal DAO Simulation Engine (Layer 45).\n\n"
                           f"Initial investment: ${simulation_result.get('initial_principal', 10000):.2f}\n"
                           f"Total yield earned: ${total_yield:.2f} ({yield_percentage:.2f}%)\n"
                           f"Final value: ${simulation_result.get('final_principal', 10000):.2f}\n\n"
                           f"This simulation helps forecast potential returns for your {vertical} vertical investments.",
                    "success": True,
                    "command_type": "simulate",
                    "simulation": {
                        "id": simulation_result.get("id"),
                        "type": "yield_path",
                        "days": days,
                        "result": f"${total_yield:.2f} ({yield_percentage:.2f}%)",
                        "activity_type": simulation_result.get('activity_type', vertical)
                    }
                }
                
            elif simulation_type == "prophecy":
                simulation_result = temporal_dao_service.simulate_prophecy_scenario(
                    prophecy_type=prophecy_type,
                    days=days
                )
                
                if "error" in simulation_result:
                    return {
                        "text": f"I encountered an error while simulating prophecy scenario: {simulation_result['error']}",
                        "success": False,
                        "command_type": "simulate",
                        "error": simulation_result["error"]
                    }
                
                # Format the results
                price_change = simulation_result.get("price_change_percent", 0)
                price_direction = "increased" if price_change >= 0 else "decreased"
                event_text = "occurred" if simulation_result.get("event_triggered", False) else "did not occur"
                
                return {
                    "text": f"I've simulated a '{prophecy_type}' scenario over {days} days using ScrollChain's "
                           f"Temporal DAO Simulation Engine (Layer 45).\n\n"
                           f"The prophesied event {event_text}"
                           f"{' on day ' + str(simulation_result.get('event_day', 0)) if simulation_result.get('event_triggered', False) else ''}. "
                           f"Overall, the token price {price_direction} by {abs(price_change):.2f}%.\n\n"
                           f"This prophecy simulation helps prepare for potential future events in your {vertical} vertical.",
                    "success": True,
                    "command_type": "simulate",
                    "simulation": {
                        "id": simulation_result.get("id"),
                        "type": "prophecy",
                        "prophecy_type": prophecy_type,
                        "days": days,
                        "result": f"{abs(price_change):.2f}% {price_direction}",
                        "event_triggered": simulation_result.get("event_triggered", False)
                    }
                }
            else:
                # Generic simulation response
                return {
                    "text": f"I've simulated the scenario for {days} days in the {vertical} vertical. "
                           f"This would typically use ScrollChain's Temporal DAO Simulation Engine (Layer 45) "
                           f"to provide detailed forecasts and scenario analysis.",
                    "success": True,
                    "command_type": "simulate",
                    "simulation": {
                        "type": "generic",
                        "days": days,
                        "vertical": vertical,
                        "status": "simulated"
                    }
                }
                
        except Exception as e:
            logger.error(f"Error in simulation command: {e}")
            return {
                "text": f"I encountered an error while simulating: {str(e)}",
                "success": False,
                "command_type": "simulate",
                "error": str(e)
            }
    
    def get_system_stats(self):
        """Get system statistics"""
        stats = {
            "conversations": self.system_memory["system"]["conversations"],
            "commands_executed": self.system_memory["system"]["commands_executed"],
            "verticals": self.system_memory["verticals"],
            "uptime": (datetime.utcnow() - datetime.fromisoformat(self.system_memory["system"]["first_boot"])).total_seconds() / 86400,  # days
            "active_sessions": len(self.sessions),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Get top verticals
        if self.system_memory["system"]["favorite_verticals"]:
            stats["top_verticals"] = sorted(
                self.system_memory["system"]["favorite_verticals"].items(),
                key=lambda x: x[1],
                reverse=True
            )[:3]
        
        # Get top queries
        if self.system_memory["system"]["common_queries"]:
            stats["top_queries"] = sorted(
                self.system_memory["system"]["common_queries"].items(),
                key=lambda x: x[1],
                reverse=True
            )[:5]
        
        return stats

# Create a singleton instance
scrollmind_service = ScrollMindService()