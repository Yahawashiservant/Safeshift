import json
import os
import subprocess
import logging
from datetime import datetime
from flask import render_template, jsonify, request, redirect, url_for, flash, session
import agent_runner
from app import app, db
from models import Agent, AgentLog, Deployment, VaultAsset
from scrollmind.index import scrollmind_bp

logger = logging.getLogger(__name__)

# Ensure data directory exists
os.makedirs('data', exist_ok=True)

# Initialize state.json if it doesn't exist
if not os.path.exists('data/state.json'):
    initial_state = {
        "status": "Idle",
        "agents": [
            {"name": "FilmBot", "status": "inactive"},
            {"name": "ScrollAgent", "status": "inactive"},
            {"name": "BitForce", "status": "inactive"},
            {"name": "VaultBot", "status": "inactive"},
            {"name": "HealerBot", "status": "inactive"}
        ],
        "last_trigger": None,
        "vault_assets": []
    }
    with open('data/state.json', 'w') as f:
        json.dump(initial_state, f, indent=2)

# Register the scrollmind blueprint
app.register_blueprint(scrollmind_bp)


@app.route('/')
def index():
    # Read current state
    try:
        with open('data/state.json', 'r') as f:
            state = json.load(f)
    except Exception as e:
        logger.error(f"Error loading state file: {e}")
        state = {"status": "Error", "agents": [], "last_trigger": None}
    
    # Get agents from database
    agents = Agent.query.all()
    
    # Get vault assets
    vault_assets = VaultAsset.query.all()
    
    return render_template('index.html', 
                          state=state, 
                          agents=agents,
                          vault_assets=vault_assets,
                          title="ScrollChain Command Center")


@app.route('/agents')
def view_agents():
    agents = Agent.query.all()
    return render_template('agents.html', agents=agents, title="Agent Management")


@app.route('/logs')
def view_logs():
    logs = AgentLog.query.order_by(AgentLog.created_at.desc()).limit(100).all()
    return render_template('logs.html', logs=logs, title="Agent Logs")


@app.route('/deployment')
def view_deployment():
    deployments = Deployment.query.all()
    return render_template('deployment.html', deployments=deployments, title="Deployment Hub")


@app.route('/api/command', methods=['POST'])
def command():
    data = request.json
    action = data.get('action')
    agent_id = data.get('agent_id')
    
    if not action:
        return jsonify({"error": "No action specified"}), 400
    
    logger.debug(f"Received command: {action} for agent: {agent_id}")
    
    response = {"status": "error", "message": "Unknown action"}
    
    try:
        # Load current state
        with open('data/state.json', 'r') as f:
            state = json.load(f)
        
        if action == "start_agents":
            # Update state
            state["status"] = "Active"
            state["last_trigger"] = datetime.now().isoformat()
            
            # Run the agent runner
            result = agent_runner.start_agents()
            
            # Create log entry
            log = AgentLog(
                agent_id=agent_id if agent_id else None,
                action="start_agents",
                status="success",
                message="Started agent processes"
            )
            db.session.add(log)
            db.session.commit()
            
            response = {"status": "success", "message": "Agents started", "details": result}
        
        elif action == "stop_agents":
            # Update state
            state["status"] = "Idle"
            state["last_trigger"] = datetime.now().isoformat()
            
            # Stop the agents
            result = agent_runner.stop_agents()
            
            # Create log entry
            log = AgentLog(
                agent_id=agent_id if agent_id else None,
                action="stop_agents",
                status="success",
                message="Stopped agent processes"
            )
            db.session.add(log)
            db.session.commit()
            
            response = {"status": "success", "message": "Agents stopped", "details": result}
        
        elif action == "log_state":
            log = AgentLog(
                agent_id=agent_id if agent_id else None,
                action="log_state",
                status="success",
                message="Retrieved agent state"
            )
            db.session.add(log)
            db.session.commit()
            
            response = {"status": "success", "state": state}
        
        elif action == "deploy":
            deployment_name = data.get('name', 'Default Deployment')
            deployment_type = data.get('type', 'standard')
            
            # Create deployment record
            deployment = Deployment(
                name=deployment_name,
                deployment_type=deployment_type,
                status="in_progress",
                config=data
            )
            db.session.add(deployment)
            db.session.commit()
            
            # Simulate deployment process
            result = agent_runner.deploy_service(deployment_name, deployment_type)
            
            # Update deployment status
            deployment.status = "deployed"
            deployment.deployed_at = datetime.utcnow()
            db.session.commit()
            
            response = {"status": "success", "message": f"Deployed {deployment_name}", "details": result}
        
        else:
            response = {"status": "error", "message": f"Unknown action: {action}"}
        
        # Save updated state
        with open('data/state.json', 'w') as f:
            json.dump(state, f, indent=2)
        
    except Exception as e:
        logger.error(f"Error processing command: {e}")
        response = {"status": "error", "message": str(e)}
    
    return jsonify(response)


@app.route('/api/agents', methods=['GET', 'POST'])
def api_agents():
    if request.method == 'GET':
        agents = Agent.query.all()
        return jsonify([{
            'id': agent.id,
            'name': agent.name,
            'type': agent.agent_type,
            'status': agent.status,
            'description': agent.description,
            'last_run': agent.last_run.isoformat() if agent.last_run else None
        } for agent in agents])
    
    if request.method == 'POST':
        data = request.json
        agent = Agent(
            name=data.get('name'),
            agent_type=data.get('type'),
            status='inactive',
            description=data.get('description', '')
        )
        db.session.add(agent)
        db.session.commit()
        
        return jsonify({
            'id': agent.id,
            'name': agent.name,
            'status': agent.status,
            'message': 'Agent created successfully'
        })


@app.route('/api/vault/assets', methods=['GET', 'POST'])
def api_vault_assets():
    if request.method == 'GET':
        assets = VaultAsset.query.all()
        return jsonify([{
            'id': asset.id,
            'name': asset.name,
            'type': asset.asset_type,
            'value': asset.value,
            'stake': asset.stake,
            'yield_rate': asset.yield_rate
        } for asset in assets])
    
    if request.method == 'POST':
        data = request.json
        asset = VaultAsset(
            name=data.get('name'),
            asset_type=data.get('type'),
            value=data.get('value', 0),
            stake=data.get('stake', 0),
            yield_rate=data.get('yield_rate', 0)
        )
        db.session.add(asset)
        db.session.commit()
        
        return jsonify({
            'id': asset.id,
            'name': asset.name,
            'message': 'Asset created successfully'
        })


@app.errorhandler(404)
def page_not_found(e):
    return render_template('base.html', title='404 - Page Not Found', error_message='The requested page was not found.'), 404


@app.errorhandler(500)
def internal_server_error(e):
    return render_template('base.html', title='500 - Server Error', error_message='An internal server error occurred.'), 500
