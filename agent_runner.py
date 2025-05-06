import subprocess
import os
import json
import logging
import time
from datetime import datetime
from models import Agent, AgentLog
from app import db

logger = logging.getLogger(__name__)

# Dictionary to track running processes
running_processes = {}


def start_agents():
    """Start all agent processes"""
    logger.info("Starting agent processes")
    
    results = []
    
    # Update agents in database
    try:
        agents = Agent.query.all()
        for agent in agents:
            agent.status = "starting"
            agent.last_run = datetime.utcnow()
        db.session.commit()
        
        # Update state.json
        with open('data/state.json', 'r') as f:
            state = json.load(f)
        
        for agent_state in state.get('agents', []):
            agent_state['status'] = 'starting'
        
        with open('data/state.json', 'w') as f:
            json.dump(state, f, indent=2)
        
        # Simulate starting processes
        for agent in agents:
            logger.info(f"Starting agent: {agent.name}")
            
            # In a real environment, you might run actual processes or services
            # For this example, we'll simulate it with simple shell commands
            try:
                # This simulates a background process
                cmd = f"echo '[{agent.name}] Starting agent process' && sleep 2 && echo '[{agent.name}] Agent running'"
                process = subprocess.Popen(cmd, shell=True)
                running_processes[agent.id] = process
                
                # Update agent status
                agent.status = "active"
                results.append(f"Started agent: {agent.name}")
            except Exception as e:
                logger.error(f"Error starting agent {agent.name}: {e}")
                agent.status = "error"
                results.append(f"Error starting agent {agent.name}: {e}")
        
        db.session.commit()
        
        # Update state.json again
        with open('data/state.json', 'r') as f:
            state = json.load(f)
        
        for agent_state in state.get('agents', []):
            agent_state['status'] = 'active'
        
        state['status'] = 'Active'
        state['last_trigger'] = datetime.now().isoformat()
        
        with open('data/state.json', 'w') as f:
            json.dump(state, f, indent=2)
        
        return results
    
    except Exception as e:
        logger.error(f"Error in start_agents: {e}")
        return [f"Error: {e}"]


def stop_agents():
    """Stop all running agent processes"""
    logger.info("Stopping agent processes")
    
    results = []
    
    try:
        # Terminate any running processes
        for agent_id, process in list(running_processes.items()):
            if process:
                logger.info(f"Terminating process for agent ID: {agent_id}")
                process.terminate()
                results.append(f"Terminated process for agent ID: {agent_id}")
                running_processes.pop(agent_id, None)
        
        # Update agents in database
        agents = Agent.query.all()
        for agent in agents:
            agent.status = "inactive"
        db.session.commit()
        
        # Update state.json
        with open('data/state.json', 'r') as f:
            state = json.load(f)
        
        for agent_state in state.get('agents', []):
            agent_state['status'] = 'inactive'
        
        state['status'] = 'Idle'
        state['last_trigger'] = datetime.now().isoformat()
        
        with open('data/state.json', 'w') as f:
            json.dump(state, f, indent=2)
        
        return results
    
    except Exception as e:
        logger.error(f"Error in stop_agents: {e}")
        return [f"Error: {e}"]


def deploy_service(name, service_type):
    """Deploy a service or application"""
    logger.info(f"Deploying service: {name} of type: {service_type}")
    
    try:
        # Simulate deployment process
        logger.info(f"Starting deployment for {name}")
        time.sleep(2)  # Simulate deployment time
        
        results = [
            f"Initializing deployment: {name}",
            f"Setting up environment for {service_type}",
            f"Deploying services...",
            f"Configuration complete",
            f"Deployment successful: {name}"
        ]
        
        return results
    
    except Exception as e:
        logger.error(f"Error in deploy_service: {e}")
        return [f"Error: {e}"]


def get_agent_status(agent_id=None):
    """Get the status of a specific agent or all agents"""
    try:
        if agent_id:
            agent = Agent.query.get(agent_id)
            if agent:
                return {
                    "id": agent.id,
                    "name": agent.name,
                    "status": agent.status,
                    "last_run": agent.last_run.isoformat() if agent.last_run else None
                }
            return {"error": "Agent not found"}
        else:
            agents = Agent.query.all()
            return [{
                "id": agent.id,
                "name": agent.name,
                "status": agent.status,
                "last_run": agent.last_run.isoformat() if agent.last_run else None
            } for agent in agents]
    
    except Exception as e:
        logger.error(f"Error in get_agent_status: {e}")
        return {"error": str(e)}
