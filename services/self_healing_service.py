"""
ScrollChain Self-Healing Autonomic Network (Layer 41)
Implements self-diagnosis, auto-repair, and system monitoring
"""

import os
import json
import logging
import threading
import time
import uuid
import requests
from datetime import datetime

# Import services after initialization to avoid circular imports
# These will be imported in the init method

logger = logging.getLogger(__name__)

# Ensure directories exist
LOGS_DIR = os.path.join("logs")
SELF_HEAL_DIR = os.path.join("vaults", "self-heal")
os.makedirs(LOGS_DIR, exist_ok=True)
os.makedirs(SELF_HEAL_DIR, exist_ok=True)

# Log files
REPAIR_LOG = os.path.join(LOGS_DIR, "repair-events.json")
STATE_FILE = os.path.join(SELF_HEAL_DIR, "index.json")

class SelfHealingService:
    """Layer 41: Self-Healing Autonomic Network Service"""
    
    def __init__(self):
        # Initialize state
        self.monitoring_thread = None
        self.monitor_interval = 300  # 5 minutes
        self.running = False
        self.last_check = None
        self.perplexity_service = None
        
        # Initialize state file if it doesn't exist
        if not os.path.exists(STATE_FILE):
            initial_state = {
                "status": "initialized",
                "components": {
                    "api": {"status": "unknown", "last_check": None},
                    "database": {"status": "unknown", "last_check": None},
                    "agents": {"status": "unknown", "last_check": None},
                    "vaults": {"status": "unknown", "last_check": None}
                },
                "anomalies": [],
                "repairs": [],
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            }
            with open(STATE_FILE, 'w') as f:
                json.dump(initial_state, f, indent=2)
        
        # Initialize repair log if it doesn't exist
        if not os.path.exists(REPAIR_LOG):
            with open(REPAIR_LOG, 'w') as f:
                json.dump({"events": [], "created_at": datetime.utcnow().isoformat()}, f, indent=2)
    
    def start_monitoring(self):
        """Start the self-healing monitoring thread"""
        if self.running:
            return {"status": "already_running"}
        
        self.running = True
        self.monitoring_thread = threading.Thread(target=self._monitor_loop)
        self.monitoring_thread.daemon = True
        self.monitoring_thread.start()
        
        # Update state
        self._update_state({"status": "monitoring"})
        
        logger.info("Started self-healing monitoring")
        return {"status": "started", "timestamp": datetime.utcnow().isoformat()}
    
    def stop_monitoring(self):
        """Stop the self-healing monitoring thread"""
        if not self.running:
            return {"status": "not_running"}
        
        self.running = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=1.0)
        
        # Update state
        self._update_state({"status": "paused"})
        
        logger.info("Stopped self-healing monitoring")
        return {"status": "stopped", "timestamp": datetime.utcnow().isoformat()}
    
    def _monitor_loop(self):
        """Main monitoring loop that checks system health periodically"""
        # Lazy load perplexity service to avoid circular imports
        from services.perplexity_service import perplexity_service
        self.perplexity_service = perplexity_service
        
        while self.running:
            try:
                # Check system health
                anomalies = self._check_system_health()
                
                if anomalies:
                    logger.warning(f"Detected {len(anomalies)} anomalies: {anomalies}")
                    
                    # Get system state for analysis
                    system_state = self._get_system_state()
                    
                    # Generate healing actions for each anomaly
                    healing_actions = []
                    for anomaly in anomalies:
                        try:
                            # Use Perplexity API to generate healing actions
                            if self.perplexity_service:
                                healing_result = self.perplexity_service.generate_healing_action(
                                    system_state=system_state,
                                    error_details=anomaly
                                )
                                
                                if "error" not in healing_result:
                                    healing_actions.append(healing_result["action"])
                                else:
                                    logger.error(f"Error generating healing action: {healing_result['error']}")
                                    # Use a fallback action
                                    healing_actions.append({
                                        "type": "fallback",
                                        "target": anomaly.get("component", "system"),
                                        "details": "Restart affected component and check logs"
                                    })
                            else:
                                # Fallback without Perplexity
                                healing_actions.append({
                                    "type": "fallback",
                                    "target": anomaly.get("component", "system"),
                                    "details": "Restart affected component and check logs"
                                })
                        except Exception as e:
                            logger.exception(f"Error processing anomaly {anomaly}: {e}")
                    
                    # Apply healing actions
                    for action in healing_actions:
                        self._apply_healing_action(action)
                    
                    # Update log
                    self._update_log(anomalies, healing_actions)
                else:
                    logger.debug("System health check passed, no anomalies detected")
                
                # Update last check time
                self.last_check = datetime.utcnow().isoformat()
                self._update_state({
                    "last_check": self.last_check,
                    "status": "monitoring"
                })
                
            except Exception as e:
                logger.exception(f"Error in monitoring loop: {e}")
            
            # Sleep for the monitoring interval
            time.sleep(self.monitor_interval)
    
    def _check_system_health(self):
        """Check health of all system components"""
        anomalies = []
        
        # Check API endpoints
        api_anomalies = self._check_api_health()
        if api_anomalies:
            anomalies.extend(api_anomalies)
        
        # Check database connections
        db_anomalies = self._check_database_health()
        if db_anomalies:
            anomalies.extend(db_anomalies)
        
        # Check agent processes
        agent_anomalies = self._check_agent_health()
        if agent_anomalies:
            anomalies.extend(agent_anomalies)
        
        # Check vault storage
        vault_anomalies = self._check_vault_health()
        if vault_anomalies:
            anomalies.extend(vault_anomalies)
        
        return anomalies
    
    def _check_api_health(self):
        """Check health of API endpoints"""
        anomalies = []
        
        # List of API endpoints to check
        endpoints = [
            {"url": "http://localhost:5000/", "expected_status": 200},
            {"url": "http://localhost:5000/api/agents", "expected_status": 200},
            {"url": "http://localhost:5000/scrollmind", "expected_status": 200}
        ]
        
        for endpoint in endpoints:
            try:
                response = requests.get(endpoint["url"], timeout=5)
                if response.status_code != endpoint["expected_status"]:
                    anomalies.append({
                        "id": str(uuid.uuid4()),
                        "component": "api",
                        "type": "status_code",
                        "endpoint": endpoint["url"],
                        "expected": endpoint["expected_status"],
                        "actual": response.status_code,
                        "timestamp": datetime.utcnow().isoformat()
                    })
            except requests.exceptions.RequestException as e:
                anomalies.append({
                    "id": str(uuid.uuid4()),
                    "component": "api",
                    "type": "connection_error",
                    "endpoint": endpoint["url"],
                    "error": str(e),
                    "timestamp": datetime.utcnow().isoformat()
                })
        
        # Update component status
        component_status = "healthy" if not anomalies else "degraded"
        self._update_component_status("api", component_status)
        
        return anomalies
    
    def _check_database_health(self):
        """Check health of database connections"""
        anomalies = []
        
        try:
            # Import only when needed to avoid circular imports
            from app import db
            
            # Check connection by executing a simple query
            result = db.session.execute("SELECT 1").fetchall()
            if not result or result[0][0] != 1:
                anomalies.append({
                    "id": str(uuid.uuid4()),
                    "component": "database",
                    "type": "query_error",
                    "error": "Database query returned unexpected result",
                    "timestamp": datetime.utcnow().isoformat()
                })
        except Exception as e:
            anomalies.append({
                "id": str(uuid.uuid4()),
                "component": "database",
                "type": "connection_error",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
        
        # Update component status
        component_status = "healthy" if not anomalies else "degraded"
        self._update_component_status("database", component_status)
        
        return anomalies
    
    def _check_agent_health(self):
        """Check health of agent processes"""
        anomalies = []
        
        try:
            # Check if the state file exists
            if os.path.exists('data/state.json'):
                with open('data/state.json', 'r') as f:
                    state = json.load(f)
                
                # Check agent statuses
                for agent in state.get("agents", []):
                    if agent.get("status") == "error":
                        anomalies.append({
                            "id": str(uuid.uuid4()),
                            "component": "agents",
                            "type": "agent_error",
                            "agent": agent.get("name"),
                            "error": "Agent reported error status",
                            "timestamp": datetime.utcnow().isoformat()
                        })
        except Exception as e:
            anomalies.append({
                "id": str(uuid.uuid4()),
                "component": "agents",
                "type": "state_file_error",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
        
        # Update component status
        component_status = "healthy" if not anomalies else "degraded"
        self._update_component_status("agents", component_status)
        
        return anomalies
    
    def _check_vault_health(self):
        """Check health of vault storage"""
        anomalies = []
        
        # Check if vault directories exist and are accessible
        vault_dirs = [
            "vaults",
            "vaults/nft",
            "economy",
            "logs"
        ]
        
        for directory in vault_dirs:
            if not os.path.exists(directory) or not os.path.isdir(directory):
                anomalies.append({
                    "id": str(uuid.uuid4()),
                    "component": "vaults",
                    "type": "missing_directory",
                    "directory": directory,
                    "error": f"Directory {directory} does not exist or is not accessible",
                    "timestamp": datetime.utcnow().isoformat()
                })
        
        # Update component status
        component_status = "healthy" if not anomalies else "degraded"
        self._update_component_status("vaults", component_status)
        
        return anomalies
    
    def _get_system_state(self):
        """Get the current system state for analysis"""
        system_state = {
            "timestamp": datetime.utcnow().isoformat(),
            "components": {}
        }
        
        # Load the current state file
        try:
            with open(STATE_FILE, 'r') as f:
                state = json.load(f)
            system_state["components"] = state.get("components", {})
        except Exception as e:
            logger.error(f"Error loading state file: {e}")
        
        # Add additional system info if available
        try:
            if os.path.exists('data/state.json'):
                with open('data/state.json', 'r') as f:
                    app_state = json.load(f)
                system_state["app_state"] = app_state
        except Exception as e:
            logger.error(f"Error loading app state: {e}")
        
        return system_state
    
    def _apply_healing_action(self, action):
        """Apply a healing action to fix system issues"""
        logger.info(f"Applying healing action: {action['type']} on {action['target']}")
        
        action_id = str(uuid.uuid4())
        action_result = {
            "id": action_id,
            "type": action["type"],
            "target": action["target"],
            "timestamp": datetime.utcnow().isoformat(),
            "success": False,
            "details": action.get("details", "")
        }
        
        try:
            # Apply different healing strategies based on action type and target
            if action["target"] == "api":
                # For API issues, we might restart the web server
                # This is simulated for now
                action_result["success"] = True
                action_result["result"] = "API endpoint restart simulated"
                
            elif action["target"] == "database":
                # For database issues, we might try reconnecting
                from app import db
                db.session.close()
                db.session.ping()
                action_result["success"] = True
                action_result["result"] = "Database connection reset"
                
            elif action["target"] == "agents":
                # For agent issues, we might restart the agent processes
                import agent_runner
                agent_runner.stop_agents()
                agent_runner.start_agents()
                action_result["success"] = True
                action_result["result"] = "Agent processes restarted"
                
            elif action["target"] == "vaults":
                # For vault issues, we might recreate missing directories
                for directory in ["vaults", "vaults/nft", "economy", "logs"]:
                    os.makedirs(directory, exist_ok=True)
                action_result["success"] = True
                action_result["result"] = "Vault directories recreated"
                
            else:
                # Generic fallback
                action_result["success"] = True
                action_result["result"] = "Generic healing action applied"
            
            # Update the state with repair information
            state = self._load_state()
            if "repairs" not in state:
                state["repairs"] = []
            
            state["repairs"].append({
                "id": action_id,
                "type": action["type"],
                "target": action["target"],
                "timestamp": datetime.utcnow().isoformat(),
                "success": action_result["success"],
                "details": action_result.get("result", "")
            })
            
            self._save_state(state)
            
        except Exception as e:
            logger.exception(f"Error applying healing action: {e}")
            action_result["success"] = False
            action_result["error"] = str(e)
        
        return action_result
    
    def _update_log(self, anomalies, actions):
        """Update the self-healing log with new anomalies and actions"""
        log_data = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "anomalies": anomalies,
            "actions": actions,
            "successful": all(action.get("success", False) for action in actions) if actions else False
        }
        
        self._write_log(log_data)
    
    def _write_log(self, log_data):
        """Write data to the self-healing log file"""
        try:
            # Load existing log
            existing_log = {"events": []}
            if os.path.exists(REPAIR_LOG):
                with open(REPAIR_LOG, 'r') as f:
                    existing_log = json.load(f)
            
            # Add new log entry
            existing_log["events"].append(log_data)
            existing_log["updated_at"] = datetime.utcnow().isoformat()
            
            # Save updated log
            with open(REPAIR_LOG, 'w') as f:
                json.dump(existing_log, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error writing to repair log: {e}")
    
    def _update_state(self, updates):
        """Update the self-healing state file with new values"""
        try:
            state = self._load_state()
            
            # Apply updates
            for key, value in updates.items():
                state[key] = value
            
            state["updated_at"] = datetime.utcnow().isoformat()
            
            self._save_state(state)
            
        except Exception as e:
            logger.error(f"Error updating state: {e}")
    
    def _update_component_status(self, component, status):
        """Update the status of a specific component"""
        try:
            state = self._load_state()
            
            if "components" not in state:
                state["components"] = {}
            
            if component not in state["components"]:
                state["components"][component] = {}
            
            state["components"][component]["status"] = status
            state["components"][component]["last_check"] = datetime.utcnow().isoformat()
            
            self._save_state(state)
            
        except Exception as e:
            logger.error(f"Error updating component status: {e}")
    
    def _load_state(self):
        """Load the current state from the state file"""
        try:
            if os.path.exists(STATE_FILE):
                with open(STATE_FILE, 'r') as f:
                    return json.load(f)
            
            # Return default state if file doesn't exist
            return {
                "status": "initialized",
                "components": {},
                "anomalies": [],
                "repairs": [],
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error loading state: {e}")
            # Return minimal state on error
            return {"status": "error", "error": str(e)}
    
    def _save_state(self, state):
        """Save the current state to the state file"""
        try:
            with open(STATE_FILE, 'w') as f:
                json.dump(state, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving state: {e}")
    
    def get_status(self):
        """Get the current status of the self-healing system"""
        state = self._load_state()
        
        # Calculate overall system health
        component_statuses = [
            comp.get("status", "unknown") 
            for comp in state.get("components", {}).values()
        ]
        
        if all(status == "healthy" for status in component_statuses if status != "unknown"):
            overall_health = "healthy"
        elif any(status == "critical" for status in component_statuses):
            overall_health = "critical"
        elif any(status == "degraded" for status in component_statuses):
            overall_health = "degraded"
        else:
            overall_health = "unknown"
        
        # Count recent repairs
        recent_repairs = [
            repair for repair in state.get("repairs", [])
            if datetime.fromisoformat(repair.get("timestamp", datetime.utcnow().isoformat())) > 
               datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        ]
        
        return {
            "status": state.get("status", "unknown"),
            "health": overall_health,
            "components": state.get("components", {}),
            "last_check": state.get("last_check", None),
            "recent_repairs": len(recent_repairs),
            "monitoring_active": self.running
        }

# Create a singleton instance
self_healing_service = SelfHealingService()