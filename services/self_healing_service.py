"""
ScrollChain Self-Healing Autonomic Network (Layer 41)
Implements self-diagnosis, auto-repair, and system monitoring
"""

import os
import json
import logging
import time
import threading
from datetime import datetime
from services.perplexity_service import perplexity_service

logger = logging.getLogger(__name__)

# Ensure logs directory exists
LOGS_DIR = "logs"
os.makedirs(LOGS_DIR, exist_ok=True)

# Self-healing log file
SELF_HEAL_LOG = os.path.join(LOGS_DIR, "self-heal-report.json")

class SelfHealingService:
    """Layer 41: Self-Healing Autonomic Network Service"""
    
    def __init__(self):
        self.running = False
        self.monitor_thread = None
        self.anomalies = []
        self.heal_actions = []
        self.last_check = None
        
        # Initialize log file if it doesn't exist
        if not os.path.exists(SELF_HEAL_LOG):
            self._write_log({
                "anomalies": [],
                "healing_actions": [],
                "system_status": "initialized",
                "created_at": datetime.utcnow().isoformat()
            })
    
    def start_monitoring(self):
        """Start the self-healing monitoring thread"""
        if self.running:
            logger.info("Self-healing system already running")
            return False
            
        self.running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        
        logger.info("Started self-healing monitoring system")
        return True
    
    def stop_monitoring(self):
        """Stop the self-healing monitoring thread"""
        if not self.running:
            logger.info("Self-healing system not running")
            return False
            
        self.running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5.0)
        
        logger.info("Stopped self-healing monitoring system")
        return True
    
    def _monitor_loop(self):
        """Main monitoring loop that checks system health periodically"""
        while self.running:
            try:
                # Check system components
                anomalies = self._check_system_health()
                
                # If anomalies found, attempt healing
                if anomalies:
                    for anomaly in anomalies:
                        logger.warning(f"Detected anomaly: {anomaly['type']} - {anomaly['description']}")
                        
                    # Get the current system state
                    system_state = self._get_system_state()
                    
                    # Generate healing actions via Perplexity
                    healing_result = perplexity_service.generate_healing_action(
                        system_state, {"anomalies": anomalies}
                    )
                    
                    if "actions" in healing_result and healing_result["actions"]:
                        # Apply healing actions
                        for action in healing_result["actions"]:
                            heal_result = self._apply_healing_action(action)
                            self.heal_actions.append({
                                "action": action,
                                "result": heal_result,
                                "timestamp": datetime.utcnow().isoformat()
                            })
                            
                        # Update the self-healing log
                        self._update_log(anomalies, healing_result["actions"])
                        
                # Update last check time
                self.last_check = datetime.utcnow().isoformat()
                
                # Sleep before next check (60 seconds)
                time.sleep(60)
                
            except Exception as e:
                logger.exception(f"Error in self-healing monitor: {e}")
                time.sleep(30)  # Shorter interval on error
    
    def _check_system_health(self):
        """Check health of all system components"""
        anomalies = []
        
        # 1. Check API endpoints
        api_health = self._check_api_health()
        if api_health["status"] != "healthy":
            anomalies.append({
                "type": "api_error",
                "component": "api",
                "description": f"API health check failed: {api_health['message']}",
                "timestamp": datetime.utcnow().isoformat()
            })
        
        # 2. Check database connectivity
        db_health = self._check_database_health()
        if db_health["status"] != "healthy":
            anomalies.append({
                "type": "database_error",
                "component": "database",
                "description": f"Database health check failed: {db_health['message']}",
                "timestamp": datetime.utcnow().isoformat()
            })
        
        # 3. Check agent processes
        agent_health = self._check_agent_health()
        if agent_health["status"] != "healthy":
            anomalies.append({
                "type": "agent_error",
                "component": "agents",
                "description": f"Agent health check failed: {agent_health['message']}",
                "agents": agent_health.get("failed_agents", []),
                "timestamp": datetime.utcnow().isoformat()
            })
        
        # 4. Check vault storage
        vault_health = self._check_vault_health()
        if vault_health["status"] != "healthy":
            anomalies.append({
                "type": "vault_error",
                "component": "vault",
                "description": f"Vault health check failed: {vault_health['message']}",
                "timestamp": datetime.utcnow().isoformat()
            })
            
        return anomalies
    
    def _check_api_health(self):
        """Check health of API endpoints"""
        try:
            # TODO: Implement actual API health check
            # For now, we'll simulate a health check
            return {"status": "healthy", "message": "All API endpoints operational"}
        except Exception as e:
            logger.error(f"API health check error: {e}")
            return {"status": "error", "message": str(e)}
    
    def _check_database_health(self):
        """Check health of database connections"""
        try:
            # TODO: Implement actual database health check
            # For now, we'll simulate a health check
            return {"status": "healthy", "message": "Database connection successful"}
        except Exception as e:
            logger.error(f"Database health check error: {e}")
            return {"status": "error", "message": str(e)}
    
    def _check_agent_health(self):
        """Check health of agent processes"""
        try:
            # TODO: Implement actual agent health check
            # For now, we'll simulate a health check
            return {"status": "healthy", "message": "All agents operational"}
        except Exception as e:
            logger.error(f"Agent health check error: {e}")
            return {"status": "error", "message": str(e), "failed_agents": []}
    
    def _check_vault_health(self):
        """Check health of vault storage"""
        try:
            # TODO: Implement actual vault health check
            # For now, we'll simulate a health check
            return {"status": "healthy", "message": "Vault storage operational"}
        except Exception as e:
            logger.error(f"Vault health check error: {e}")
            return {"status": "error", "message": str(e)}
    
    def _get_system_state(self):
        """Get the current system state for analysis"""
        try:
            # Read the state.json file
            if os.path.exists('data/state.json'):
                with open('data/state.json', 'r') as f:
                    state = json.load(f)
            else:
                state = {"status": "unknown", "agents": [], "last_trigger": None}
            
            # Add additional system information
            system_state = {
                "state": state,
                "timestamp": datetime.utcnow().isoformat(),
                "services": {
                    "api": self._check_api_health(),
                    "database": self._check_database_health(),
                    "agents": self._check_agent_health(),
                    "vault": self._check_vault_health()
                }
            }
            
            return system_state
            
        except Exception as e:
            logger.exception(f"Error getting system state: {e}")
            return {"error": str(e)}
    
    def _apply_healing_action(self, action):
        """Apply a healing action to fix system issues"""
        logger.info(f"Applying healing action: {action}")
        
        # TODO: Implement actual healing actions
        # For now, we'll simulate healing actions
        
        # Parse action text to determine action type
        action = action.lower()
        
        if "restart" in action and "agent" in action:
            return {"status": "success", "message": "Agent restarted successfully"}
        elif "rebuild" in action and "index" in action:
            return {"status": "success", "message": "Vault index rebuilt successfully"}
        elif "reconnect" in action and "database" in action:
            return {"status": "success", "message": "Database connection reestablished"}
        elif "flush" in action and "cache" in action:
            return {"status": "success", "message": "Cache flushed successfully"}
        else:
            logger.warning(f"Unknown healing action: {action}")
            return {"status": "skipped", "message": "Unknown action type"}
    
    def _update_log(self, anomalies, actions):
        """Update the self-healing log with new anomalies and actions"""
        try:
            # Read existing log
            if os.path.exists(SELF_HEAL_LOG):
                with open(SELF_HEAL_LOG, 'r') as f:
                    log_data = json.load(f)
            else:
                log_data = {
                    "anomalies": [],
                    "healing_actions": [],
                    "system_status": "unknown",
                    "created_at": datetime.utcnow().isoformat()
                }
            
            # Add new anomalies and actions
            log_data["anomalies"].extend(anomalies)
            
            for action in actions:
                log_data["healing_actions"].append({
                    "action": action,
                    "timestamp": datetime.utcnow().isoformat()
                })
            
            # Update system status
            log_data["system_status"] = "healing" if anomalies else "healthy"
            log_data["updated_at"] = datetime.utcnow().isoformat()
            
            # Write updated log
            self._write_log(log_data)
            
            # Keep track of anomalies internally
            self.anomalies.extend(anomalies)
            
        except Exception as e:
            logger.exception(f"Error updating self-healing log: {e}")
    
    def _write_log(self, log_data):
        """Write data to the self-healing log file"""
        try:
            with open(SELF_HEAL_LOG, 'w') as f:
                json.dump(log_data, f, indent=2)
        except Exception as e:
            logger.exception(f"Error writing to self-healing log: {e}")
    
    def get_status(self):
        """Get the current status of the self-healing system"""
        return {
            "running": self.running,
            "anomalies_detected": len(self.anomalies),
            "healing_actions_applied": len(self.heal_actions),
            "last_check": self.last_check,
            "system_health": "healthy" if not self.anomalies else "issues_detected"
        }

# Create a singleton instance
self_healing_service = SelfHealingService()