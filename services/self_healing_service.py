"""
ScrollChain Self-Healing Autonomic Network (Layer 41)
Implements autonomous monitoring, diagnosis, and repair of system components
"""
import os
import json
import time
import logging
import requests
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SelfHealingService:
    """Layer 41: Self-Healing Autonomic Network Service"""
    
    def __init__(self):
        """Initialize the self-healing service"""
        self.logs_dir = os.path.join("logs")
        self.pulse_watchers = {}
        self.active_healers = {}
        self.health_status = {}
        self.healing_history = []
        
        # Ensure directory structure exists
        self._ensure_directories()
        
        # Load or initialize state
        self._init_healerbot_state()
        
        logger.info("Self-Healing Autonomic Network initialized.")
    
    def _ensure_directories(self):
        """Ensure required directories exist"""
        os.makedirs(self.logs_dir, exist_ok=True)
        os.makedirs(os.path.join(self.logs_dir, "alerts"), exist_ok=True)
        os.makedirs(os.path.join("vaults"), exist_ok=True)
        
    def _init_healerbot_state(self):
        """Initialize or load HealerBot state"""
        state_file = os.path.join(self.logs_dir, "healerbot-state.json")
        
        if os.path.exists(state_file):
            try:
                with open(state_file, 'r') as f:
                    self.healerbot_state = json.load(f)
                logger.info("Loaded existing HealerBot state.")
            except Exception as e:
                logger.error(f"Error loading HealerBot state: {str(e)}")
                self._create_default_state()
        else:
            self._create_default_state()
    
    def _create_default_state(self):
        """Create default HealerBot state"""
        self.healerbot_state = {
            "version": "1.0",
            "last_updated": datetime.utcnow().isoformat(),
            "total_repairs": 0,
            "active_watchers": {
                "api_watcher": True,
                "route_watcher": True,
                "ui_watcher": True,
                "data_watcher": True
            },
            "repair_success_rate": 100.0,
            "realms_monitored": [
                "realm-solar", 
                "realm-construction",
                "realm-finance",
                "realm-health",
                "realm-mint",
                "realm-core"
            ],
            "critical_components": [
                "database_connection",
                "authentication_service",
                "marketplace_listings",
                "nft_registry",
                "dao_proposals"
            ],
            "last_diagnostics": {}
        }
        
        # Save initial state
        self._save_healerbot_state()
        logger.info("Created default HealerBot state.")
    
    def _save_healerbot_state(self):
        """Save current HealerBot state to file"""
        state_file = os.path.join(self.logs_dir, "healerbot-state.json")
        
        try:
            with open(state_file, 'w') as f:
                json.dump(self.healerbot_state, f, indent=2)
            logger.debug("HealerBot state saved.")
        except Exception as e:
            logger.error(f"Error saving HealerBot state: {str(e)}")
    
    def register_pulse_watcher(self, name, component_path, check_interval=60, repair_function=None):
        """Register a new pulse watcher to monitor a component"""
        if name in self.pulse_watchers:
            logger.warning(f"Pulse watcher '{name}' already exists. Updating configuration.")
        
        watcher = {
            "component_path": component_path,
            "check_interval": check_interval,
            "last_check": None,
            "status": "initializing",
            "failures": 0,
            "repair_function": repair_function,
            "created_at": datetime.utcnow().isoformat()
        }
        
        self.pulse_watchers[name] = watcher
        logger.info(f"Registered pulse watcher '{name}' for {component_path}")
        
        # Update healerbot state
        if "pulse_watchers" not in self.healerbot_state:
            self.healerbot_state["pulse_watchers"] = {}
        
        self.healerbot_state["pulse_watchers"][name] = {
            "component_path": component_path,
            "status": "initializing",
            "created_at": watcher["created_at"]
        }
        
        self._save_healerbot_state()
        return name
    
    def check_component_health(self, component_path, expected_status=None):
        """Check the health of a component and return its status"""
        # This is a simplified implementation
        # In a real system, this would check actual component health
        
        try:
            if component_path.startswith("api/"):
                # Check API endpoint
                return self._check_api_health(component_path)
            elif component_path.startswith("routes/"):
                # Check route
                return self._check_route_health(component_path)
            elif component_path.startswith("ui/"):
                # Check UI component
                return self._check_ui_health(component_path)
            elif component_path.startswith("data/"):
                # Check data integrity
                return self._check_data_health(component_path)
            else:
                # Generic check
                return {"status": "unknown", "message": "Unknown component type"}
        except Exception as e:
            logger.error(f"Error checking component health {component_path}: {str(e)}")
            return {"status": "error", "message": str(e)}
    
    def _check_api_health(self, api_path):
        """Check health of an API endpoint"""
        # Simplified implementation
        return {"status": "healthy", "response_time": 120, "message": "API responding normally"}
    
    def _check_route_health(self, route_path):
        """Check health of a route"""
        # Simplified implementation
        return {"status": "healthy", "message": "Route accessible"}
    
    def _check_ui_health(self, ui_path):
        """Check health of a UI component"""
        # Simplified implementation
        return {"status": "healthy", "message": "UI rendering properly"}
    
    def _check_data_health(self, data_path):
        """Check health of data integrity"""
        # Simplified implementation
        return {"status": "healthy", "message": "Data integrity verified"}
    
    def run_diagnostics(self, realm=None):
        """Run diagnostics on the specified realm or all realms"""
        logger.info(f"Running diagnostics on {'all realms' if realm is None else realm}")
        
        diagnostics = {
            "timestamp": datetime.utcnow().isoformat(),
            "realm": realm if realm else "all",
            "checks": {},
            "summary": {
                "healthy": 0,
                "warning": 0,
                "critical": 0,
                "unknown": 0
            }
        }
        
        components_to_check = []
        
        # Determine which components to check
        if realm is None:
            # Check all critical components
            components_to_check = [
                f"api/{comp}" for comp in ["users", "agents", "vaults", "nfts", "dao"]
            ] + [
                f"routes/{route}" for route in ["index", "agent", "vault", "nft", "dao"]
            ] + [
                f"ui/{ui}" for ui in ["dashboard", "agentlist", "vaultview", "nftgallery"]
            ] + [
                f"data/{data}" for data in ["users", "agents", "vaults", "nfts", "proposals"]
            ]
        else:
            # Check realm-specific components
            components_to_check = [
                f"api/{realm}/info",
                f"api/{realm}/assets",
                f"routes/{realm}",
                f"ui/{realm}/dashboard",
                f"data/{realm}/assets"
            ]
        
        # Run checks
        for component in components_to_check:
            result = self.check_component_health(component)
            diagnostics["checks"][component] = result
            
            if result["status"] == "healthy":
                diagnostics["summary"]["healthy"] += 1
            elif result["status"] == "warning":
                diagnostics["summary"]["warning"] += 1
            elif result["status"] == "critical":
                diagnostics["summary"]["critical"] += 1
            else:
                diagnostics["summary"]["unknown"] += 1
        
        # Update state
        self.healerbot_state["last_diagnostics"] = {
            "timestamp": diagnostics["timestamp"],
            "realm": diagnostics["realm"],
            "summary": diagnostics["summary"]
        }
        
        self._save_healerbot_state()
        
        # Log results
        logger.info(f"Diagnostics complete: {diagnostics['summary']}")
        
        # Save detailed diagnostics to log file
        diag_file = os.path.join(self.logs_dir, f"diagnostics-{int(time.time())}.json")
        try:
            with open(diag_file, 'w') as f:
                json.dump(diagnostics, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving diagnostics: {str(e)}")
        
        return diagnostics
    
    def heal_component(self, component_path, issue_details=None):
        """Attempt to heal a component with issues"""
        logger.info(f"Attempting to heal component: {component_path}")
        
        healing_log = {
            "timestamp": datetime.utcnow().isoformat(),
            "component": component_path,
            "issue": issue_details if issue_details else "Unknown issue",
            "actions": [],
            "result": "pending"
        }
        
        try:
            if component_path.startswith("api/"):
                result = self._heal_api(component_path, issue_details)
            elif component_path.startswith("routes/"):
                result = self._heal_route(component_path, issue_details)
            elif component_path.startswith("ui/"):
                result = self._heal_ui(component_path, issue_details)
            elif component_path.startswith("data/"):
                result = self._heal_data(component_path, issue_details)
            else:
                result = {"success": False, "message": "Unknown component type"}
            
            healing_log["actions"] = result.get("actions", [])
            healing_log["result"] = "success" if result.get("success", False) else "failed"
            healing_log["message"] = result.get("message", "")
            
            # Update stats
            self.healerbot_state["total_repairs"] += 1
            
            # Calculate success rate
            success_count = sum(1 for h in self.healing_history if h["result"] == "success")
            total_count = len(self.healing_history) + 1  # Add current repair
            self.healerbot_state["repair_success_rate"] = (success_count / total_count) * 100
            
            self._save_healerbot_state()
            
        except Exception as e:
            logger.error(f"Error healing component {component_path}: {str(e)}")
            healing_log["result"] = "error"
            healing_log["message"] = str(e)
        
        # Add to history
        self.healing_history.append(healing_log)
        if len(self.healing_history) > 100:
            self.healing_history = self.healing_history[-100:]  # Keep only the last 100
        
        # Save healing log
        heal_log_file = os.path.join(self.logs_dir, "alerts", "heal.json")
        try:
            existing_logs = []
            if os.path.exists(heal_log_file):
                with open(heal_log_file, 'r') as f:
                    existing_logs = json.load(f)
            
            existing_logs.append(healing_log)
            
            # Keep only the last 100 logs
            if len(existing_logs) > 100:
                existing_logs = existing_logs[-100:]
            
            with open(heal_log_file, 'w') as f:
                json.dump(existing_logs, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving healing log: {str(e)}")
        
        return healing_log
    
    def _heal_api(self, api_path, issue_details):
        """Heal an API component"""
        # Simplified implementation
        actions = ["Checked API configuration", "Restarted API endpoint", "Verified response"]
        return {"success": True, "message": "API endpoint restored", "actions": actions}
    
    def _heal_route(self, route_path, issue_details):
        """Heal a route component"""
        # Simplified implementation
        actions = ["Validated route configuration", "Cleared route cache", "Tested accessibility"]
        return {"success": True, "message": "Route restored", "actions": actions}
    
    def _heal_ui(self, ui_path, issue_details):
        """Heal a UI component"""
        # Simplified implementation
        actions = ["Checked component markup", "Validated props", "Applied fallback styling"]
        return {"success": True, "message": "UI rendering restored", "actions": actions}
    
    def _heal_data(self, data_path, issue_details):
        """Heal a data component"""
        # Simplified implementation
        actions = ["Validated data schema", "Restored from backup", "Verified integrity"]
        return {"success": True, "message": "Data integrity restored", "actions": actions}
    
    def get_health_status(self, realm=None):
        """Get the current health status of the system or a specific realm"""
        if realm and realm in self.health_status:
            return self.health_status[realm]
        
        # Run quick diagnostics to get current status
        diagnostics = self.run_diagnostics(realm)
        
        status = {
            "timestamp": datetime.utcnow().isoformat(),
            "overall_status": "healthy",
            "checks": diagnostics["summary"],
            "details": {}
        }
        
        # Determine overall status based on check results
        if diagnostics["summary"]["critical"] > 0:
            status["overall_status"] = "critical"
        elif diagnostics["summary"]["warning"] > 0:
            status["overall_status"] = "warning"
        
        # Add details from the most critical components
        for comp, result in diagnostics["checks"].items():
            if result["status"] in ["critical", "warning"]:
                status["details"][comp] = result
        
        # Update health status cache
        if realm:
            self.health_status[realm] = status
        else:
            self.health_status["overall"] = status
        
        return status
    
    def get_healing_history(self, limit=10):
        """Get the healing action history"""
        return self.healing_history[-limit:] if self.healing_history else []
    
    def update_pulse_watchers_status(self):
        """Update the status of all pulse watchers"""
        now = datetime.utcnow()
        
        for name, watcher in self.pulse_watchers.items():
            # Check if it's time to check this watcher
            if (watcher["last_check"] is None or 
                (now - datetime.fromisoformat(watcher["last_check"])).total_seconds() >= watcher["check_interval"]):
                
                # Check component health
                health = self.check_component_health(watcher["component_path"])
                
                # Update watcher status
                watcher["last_check"] = now.isoformat()
                watcher["previous_status"] = watcher["status"]
                watcher["status"] = health["status"]
                
                # Update failure count
                if health["status"] in ["warning", "critical", "error"]:
                    watcher["failures"] += 1
                    
                    # Attempt auto-healing if a repair function is available
                    if watcher["repair_function"] and callable(watcher["repair_function"]):
                        try:
                            repair_result = watcher["repair_function"](watcher["component_path"], health)
                            watcher["last_repair"] = {
                                "timestamp": now.isoformat(),
                                "result": repair_result
                            }
                        except Exception as e:
                            logger.error(f"Error in repair function for {name}: {str(e)}")
                    else:
                        # Use the general healing function
                        healing_log = self.heal_component(watcher["component_path"], health)
                        watcher["last_repair"] = {
                            "timestamp": now.isoformat(),
                            "result": healing_log
                        }
                else:
                    # Reset failures if healthy
                    watcher["failures"] = 0
                
                # Update in healerbot state
                self.healerbot_state["pulse_watchers"][name]["status"] = watcher["status"]
                self.healerbot_state["pulse_watchers"][name]["last_check"] = watcher["last_check"]
                if "last_repair" in watcher:
                    self.healerbot_state["pulse_watchers"][name]["last_repair"] = watcher["last_repair"]["timestamp"]
                
                # Log significant status changes
                if watcher.get("previous_status") != watcher["status"]:
                    if watcher["status"] in ["warning", "critical", "error"]:
                        logger.warning(f"Pulse watcher '{name}' status changed to {watcher['status']}")
                    elif watcher["status"] == "healthy" and watcher.get("previous_status") in ["warning", "critical", "error"]:
                        logger.info(f"Pulse watcher '{name}' recovered to healthy status")
        
        # Save updated state
        self.healerbot_state["last_updated"] = now.isoformat()
        self._save_healerbot_state()
        
        return self.pulse_watchers
    
    def get_system_report(self):
        """Generate a comprehensive system health report"""
        now = datetime.utcnow()
        
        report = {
            "timestamp": now.isoformat(),
            "system_version": "1.0",
            "uptime": "N/A",  # Would be calculated from actual system startup time
            "overall_health": self.get_health_status(),
            "pulse_watchers": {
                "total": len(self.pulse_watchers),
                "healthy": sum(1 for w in self.pulse_watchers.values() if w["status"] == "healthy"),
                "warning": sum(1 for w in self.pulse_watchers.values() if w["status"] == "warning"),
                "critical": sum(1 for w in self.pulse_watchers.values() if w["status"] == "critical"),
                "unknown": sum(1 for w in self.pulse_watchers.values() if w["status"] not in ["healthy", "warning", "critical"])
            },
            "healing_stats": {
                "total_repairs": self.healerbot_state["total_repairs"],
                "success_rate": self.healerbot_state["repair_success_rate"],
                "recent_actions": self.get_healing_history(5)
            },
            "realms": {}
        }
        
        # Add realm-specific health info
        for realm in self.healerbot_state["realms_monitored"]:
            report["realms"][realm] = self.get_health_status(realm)
        
        # Generate recommendations
        report["recommendations"] = []
        
        # Look for critical components that need attention
        critical_components = []
        for name, watcher in self.pulse_watchers.items():
            if watcher["status"] in ["critical", "error"] and watcher["failures"] > 2:
                critical_components.append({
                    "name": name,
                    "component": watcher["component_path"],
                    "failures": watcher["failures"]
                })
        
        if critical_components:
            report["recommendations"].append({
                "priority": "high",
                "type": "component_repair",
                "message": f"Critical components require attention: {', '.join([c['name'] for c in critical_components])}",
                "components": critical_components
            })
        
        # Check for recurring issues
        recurring_issues = []
        components_with_recurring_issues = set()
        
        for log in self.healing_history:
            if log["result"] != "success":
                components_with_recurring_issues.add(log["component"])
        
        if components_with_recurring_issues:
            report["recommendations"].append({
                "priority": "medium",
                "type": "recurring_issues",
                "message": f"Components with recurring issues: {', '.join(components_with_recurring_issues)}",
                "components": list(components_with_recurring_issues)
            })
        
        # Save report
        report_file = os.path.join(self.logs_dir, "system-report.json")
        try:
            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving system report: {str(e)}")
        
        return report