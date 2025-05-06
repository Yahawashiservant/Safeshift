"""
ScrollMind Service
This service provides the intelligence for ScrollMind.AI, 
integrating with Perplexity and managing sessions.
"""
import os
import json
import logging
import uuid
from datetime import datetime

# Import the PerplexityService class, not an instance
from services.perplexity_service import PerplexityService

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ScrollMindService:
    """Service for ScrollMind.AI intelligence"""
    
    def __init__(self):
        """Initialize the ScrollMind service"""
        self.data_dir = os.path.join("data", "scrollmind")
        self.sessions_dir = os.path.join(self.data_dir, "sessions")
        self.sessions = {}
        self.perplexity_service = PerplexityService()
        
        # Ensure directory structure exists
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.sessions_dir, exist_ok=True)
        
        logger.info("ScrollMind Service initialized.")
    
    def create_session(self):
        """Create a new session"""
        session_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()
        
        session = {
            "id": session_id,
            "created_at": timestamp,
            "updated_at": timestamp,
            "interactions": [],
            "context": {},
            "settings": {
                "model": "llama-3.1-sonar-small-128k-online",
                "temperature": 0.2,
                "search_recency": "month"
            }
        }
        
        # Save session to file
        session_file = os.path.join(self.sessions_dir, f"{session_id}.json")
        with open(session_file, 'w') as f:
            json.dump(session, f, indent=2)
        
        # Store in memory
        self.sessions[session_id] = session
        
        return {
            "session_id": session_id,
            "created_at": timestamp
        }
    
    def get_session(self, session_id):
        """Get session details"""
        # Check if session is in memory
        if session_id in self.sessions:
            return self.sessions[session_id]
        
        # Try to load from file
        session_file = os.path.join(self.sessions_dir, f"{session_id}.json")
        if os.path.exists(session_file):
            try:
                with open(session_file, 'r') as f:
                    session = json.load(f)
                
                # Store in memory
                self.sessions[session_id] = session
                
                return session
            except Exception as e:
                logger.error(f"Error loading session {session_id}: {str(e)}")
                return None
        
        return None
    
    def process_query(self, query, session_id=None, system_message=None):
        """Process a query through the AI"""
        # If no session ID provided, create a new session
        if not session_id:
            session_info = self.create_session()
            session_id = session_info["session_id"]
        
        # Get or create session
        session = self.get_session(session_id)
        if not session:
            session_info = self.create_session()
            session_id = session_info["session_id"]
            session = self.get_session(session_id)
        
        timestamp = datetime.utcnow().isoformat()
        
        # Use session settings for model parameters
        settings = session.get("settings", {})
        model = settings.get("model", "llama-3.1-sonar-small-128k-online")
        temperature = settings.get("temperature", 0.2)
        search_recency = settings.get("search_recency", "month")
        
        # Process query with Perplexity
        try:
            response = self.perplexity_service.ask(
                query=query,
                system_message=system_message,
                model=model,
                temperature=temperature,
                search_recency_filter=search_recency
            )
            
            # Extract content and citations
            content = ""
            citations = []
            
            if "choices" in response and len(response["choices"]) > 0:
                content = response["choices"][0]["message"]["content"]
            
            if "citations" in response:
                citations = response["citations"]
            
            # Create interaction record
            interaction = {
                "id": str(uuid.uuid4()),
                "timestamp": timestamp,
                "query": query,
                "response": content,
                "citations": citations,
                "model": model,
                "temperature": temperature
            }
            
            # Update session
            session["interactions"].append(interaction)
            session["updated_at"] = timestamp
            
            # Save session
            session_file = os.path.join(self.sessions_dir, f"{session_id}.json")
            with open(session_file, 'w') as f:
                json.dump(session, f, indent=2)
            
            return {
                "session_id": session_id,
                "timestamp": timestamp,
                "query": query,
                "response": content,
                "citations": citations
            }
            
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            return {
                "session_id": session_id,
                "timestamp": timestamp,
                "query": query,
                "error": str(e),
                "response": "I'm sorry, I encountered an error while processing your request."
            }
    
    def get_stats(self):
        """Get system statistics"""
        stats = {
            "timestamp": datetime.utcnow().isoformat(),
            "active_sessions": len(self.sessions),
            "total_sessions": 0,
            "total_queries": 0,
            "model_usage": {}
        }
        
        # Count session files
        session_files = [f for f in os.listdir(self.sessions_dir) if f.endswith('.json')]
        stats["total_sessions"] = len(session_files)
        
        # Analyze recent sessions
        model_usage = {}
        total_queries = 0
        
        for session_id, session in self.sessions.items():
            interactions = session.get("interactions", [])
            total_queries += len(interactions)
            
            for interaction in interactions:
                model = interaction.get("model", "unknown")
                if model in model_usage:
                    model_usage[model] += 1
                else:
                    model_usage[model] = 1
        
        stats["total_queries"] = total_queries
        stats["model_usage"] = model_usage
        
        return stats

# Create a singleton instance
scrollmind_service = ScrollMindService()