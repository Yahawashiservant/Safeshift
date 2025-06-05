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


@app.route('/grid/flow')
def grid_flow():
    return render_template('grid/flow.html')

@app.route('/grid/brain-mesh')
def brain_mesh():
    """Render the brain mesh visualization"""
    return render_template('grid/brain_mesh.html')

@app.route('/api/grid/brain-mesh')
def api_brain_mesh():
    """API endpoint to get brain mesh data"""
    try:
        # Get brain mesh data
        brain_mesh_file = os.path.join("grid", "brain_mesh.json")
        if os.path.exists(brain_mesh_file):
            with open(brain_mesh_file, 'r') as f:
                brain_mesh = json.load(f)
            return jsonify(brain_mesh)
        else:
            return jsonify({"error": "Brain mesh data not found"}), 404
    except Exception as e:
        logger.error(f"Error retrieving brain mesh data: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/grid/simulate', methods=['POST'])
def api_grid_simulate():
    try:
        # Import here to avoid circular imports
        from services.capital_grid_service import capital_grid_service
        
        # Get simulation parameters from request
        data = request.json or {}
        days = data.get('days', 30)
        initial_capital = data.get('initial_capital', 10000)
        entities = data.get('entities', None)
        
        # Run simulation
        simulation_result = capital_grid_service.simulate_capital_flow(
            days=days,
            initial_capital=initial_capital,
            entities=entities
        )
        
        if 'error' in simulation_result:
            return jsonify({"error": simulation_result["error"]}), 400
            
        return jsonify(simulation_result)
        
    except Exception as e:
        logger.error(f"Error running grid simulation: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/grid/reputation/<entity_id>', methods=['GET'])
def api_grid_reputation(entity_id):
    try:
        # Import here to avoid circular imports
        from services.capital_grid_service import capital_grid_service
        
        # Get reputation for entity
        reputation = capital_grid_service.get_reputation(entity_id)
        
        if 'error' in reputation:
            return jsonify({"error": reputation["error"]}), 400
            
        return jsonify(reputation)
        
    except Exception as e:
        logger.error(f"Error getting reputation: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/grid/nfts', methods=['GET'])
def api_grid_nfts():
    try:
        # Import here to avoid circular imports
        from services.capital_grid_service import capital_grid_service
        
        # Get all NFTs
        nfts = capital_grid_service.get_all_nfts()
        
        if 'error' in nfts:
            return jsonify({"error": nfts["error"]}), 400
            
        return jsonify(nfts)
        
    except Exception as e:
        logger.error(f"Error getting NFTs: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/grid/create_nfts', methods=['POST'])
def api_grid_create_nfts():
    try:
        # Import here to avoid circular imports
        from services.capital_grid_service import capital_grid_service
        
        # Create preset NFTs
        result = capital_grid_service.create_preset_nfts()
        
        if 'error' in result:
            return jsonify({"error": result["error"]}), 400
            
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error creating NFTs: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/economy/simulation')
def economy_simulation():
    """Render the ScrollEconomy simulation page"""
    return render_template('economy/simulation.html', title="ScrollEconomy Simulation")

@app.route('/commerce-clusters')
def commerce_clusters():
    """Render the Commerce Clusters dashboard"""
    return render_template('commerce-clusters/index.html', title="Quantum Commerce Clusters")

@app.route('/dao/scroll-syndicate')
def scroll_syndicate():
    """Render the Scroll Syndicate DAO dashboard"""
    # Load DAO data from file
    dao_file = os.path.join("dao", "scroll-syndicate.json")
    
    try:
        with open(dao_file, 'r') as f:
            dao_data = json.load(f)
    except Exception as e:
        logger.error(f"Error loading Scroll Syndicate DAO data: {e}")
        dao_data = {}
    
    return render_template('dao/scroll-syndicate.html', dao=dao_data, title="Scroll Syndicate DAO")

@app.route('/scrollgpt')
def scrollgpt():
    """Render the ScrollGPT interface"""
    return render_template('scrollgpt/index.html', title="ScrollGPT - Divine AI Assistant")

@app.route('/scroll-expanse')
def scroll_expanse():
    """Render the ScrollExpanse interface"""
    return render_template('scroll-expanse/index.html', title="ScrollExpanse - Node Creator")

@app.route('/field-73468')
def field_73468():
    """Render the Divine Compute Panel interface"""
    return render_template('field_73468/index.html', title="Divine Compute Panel - Field 73468")

@app.route('/ritual-history')
def ritual_history():
    """Render the Ritual History page"""
    return render_template('ritual_history/index.html', title="ScrollChain Ritual History")

@app.route('/map')
def scroll_map():
    """Render the ScrollMap visualization"""
    return render_template('map/index.html', title="ScrollMap - System Visualization")

@app.route('/fintech-terminal')
def fintech_terminal():
    """Render the Fintech Terminal dashboard"""
    return render_template('fintech-terminal/index.html', title="ScrollGuild Fintech Terminal")

@app.route('/scrollgeo')
def scrollgeo():
    """Render the ScrollGeo Engine visualization"""
    return render_template('scrollgeo/index.html', title="ScrollGeo Engine - Shape Staking")

@app.route('/scrollgeo/map')
def scrollgeo_map():
    """Render the ScrollGeo Map visualization"""
    return render_template('scrollgeo/map.html', title="ScrollGeo Map - Staked Shapes Visualization")

@app.route('/scrollgeo/dashboard')
def scrollgeo_dashboard():
    """Render the ScrollGeo Dashboard"""
    return render_template('scrollgeo/dashboard.html', title="ScrollGeo Dashboard - Shape Management")

@app.route('/mint/scrollgeo')
def mint_scrollgeo():
    """Render the ScrollGeo Minting Interface"""
    return render_template('mint/scrollgeo.html', title="Mint ScrollGeo NFTs")

@app.route('/council')
def shape_council():
    """Render the Shape Council governance interface"""
    return render_template('council/index.html', title="ScrollGeo Shape Council")

@app.route('/scroll-terminal')
def scroll_terminal():
    """Render the ScrollTerminal command center"""
    now = datetime.now()
    return render_template('terminal/index.html', now=now, title="ScrollTerminal")

@app.route('/adtech')
def adtech_platform():
    """Render the 3D Adtech and DAO platform"""
    return render_template('adtech/index.html', title="ScrollAd Nexus")


@app.route('/api/economy/simulate', methods=['POST'])
def api_economy_simulate():
    """API endpoint to run a ScrollEconomy simulation"""
    try:
        # Import here to avoid circular imports
        from economy.engine import scrolleconomy_engine
        
        # Get simulation parameters from request
        data = request.json or {}
        days = data.get('days', 90)
        iterations = data.get('iterations', 5)
        initial_capital = data.get('initial_capital', 100000)
        verticals = data.get('verticals', None)
        
        # Run simulation
        simulation_result = scrolleconomy_engine.run_simulation(
            days=days,
            iterations=iterations,
            verticals=verticals
        )
        
        if 'error' in simulation_result:
            return jsonify({"error": simulation_result["error"]}), 400
            
        return jsonify(simulation_result)
        
    except Exception as e:
        logger.error(f"Error running economy simulation: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/economy/yields', methods=['GET'])
def api_economy_yields():
    """API endpoint to get current yield rates"""
    try:
        # Import here to avoid circular imports
        from economy.engine import scrolleconomy_engine
        
        # Get yield rates
        yield_rates = scrolleconomy_engine.get_yield_rates()
            
        return jsonify(yield_rates)
        
    except Exception as e:
        logger.error(f"Error getting yield rates: {e}")
        return jsonify({"error": str(e)}), 500


# Commerce Clusters API Routes
@app.route('/api/commerce-clusters/tiles', methods=['GET'])
def api_commerce_clusters_tiles():
    """API endpoint to get all ScrollTiles"""
    try:
        # Import here to avoid circular imports
        from commerce_clusters.qcc_engine import qcc_engine
        
        # Get tiles
        tiles = qcc_engine.get_all_tiles()
            
        return jsonify(tiles)
        
    except Exception as e:
        logger.error(f"Error getting tiles: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/commerce-clusters/mint-tile', methods=['POST'])
def api_commerce_clusters_mint_tile():
    """API endpoint to mint a new ScrollTile"""
    try:
        # Import here to avoid circular imports
        from commerce_clusters.qcc_engine import qcc_engine
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        required_fields = ["name", "owner", "realm"]
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Mint tile
        tile = qcc_engine.mint_scroll_tile(
            name=data.get("name"),
            owner=data.get("owner"),
            realm=data.get("realm"),
            tile_type=data.get("tile_type", "standard"),
            attributes=data.get("attributes"),
            image_uri=data.get("image_uri")
        )
            
        return jsonify(tile)
        
    except Exception as e:
        logger.error(f"Error minting tile: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/commerce-clusters/cluster-by-tile/<tile_id>', methods=['GET'])
def api_commerce_clusters_cluster_by_tile(tile_id):
    """API endpoint to get a cluster by tile ID"""
    try:
        # Import here to avoid circular imports
        from commerce_clusters.qcc_engine import qcc_engine
        
        # Get cluster by tile
        cluster = qcc_engine.get_cluster_by_tile(tile_id)
        
        if not cluster:
            return jsonify({"error": f"No cluster found for tile: {tile_id}"}), 404
            
        return jsonify(cluster)
        
    except Exception as e:
        logger.error(f"Error getting cluster: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/commerce-clusters/offerings/<cluster_id>', methods=['GET'])
def api_commerce_clusters_offerings(cluster_id):
    """API endpoint to get offerings for a cluster"""
    try:
        # Import here to avoid circular imports
        from commerce_clusters.qcc_engine import qcc_engine
        
        # Get offerings by cluster
        offerings = qcc_engine.get_offerings_by_cluster(cluster_id)
            
        return jsonify(offerings)
        
    except Exception as e:
        logger.error(f"Error getting offerings: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/commerce-clusters/create-offering', methods=['POST'])
def api_commerce_clusters_create_offering():
    """API endpoint to create a new offering"""
    try:
        # Import here to avoid circular imports
        from commerce_clusters.qcc_engine import qcc_engine
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        required_fields = ["cluster_id", "name", "offering_type", "description", "pricing"]
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Create offering
        offering = qcc_engine.create_offering(
            cluster_id=data.get("cluster_id"),
            name=data.get("name"),
            offering_type=data.get("offering_type"),
            description=data.get("description"),
            pricing=data.get("pricing"),
            features=data.get("features")
        )
            
        return jsonify(offering)
        
    except Exception as e:
        logger.error(f"Error creating offering: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/commerce-clusters/execute-cycle/<cluster_id>', methods=['POST'])
def api_commerce_clusters_execute_cycle(cluster_id):
    """API endpoint to execute a cluster cycle"""
    try:
        # Import here to avoid circular imports
        from commerce_clusters.qcc_engine import qcc_engine
        
        # Execute cluster cycle
        result = qcc_engine.execute_cluster_cycle(cluster_id)
        
        if 'error' in result:
            return jsonify({"error": result["error"]}), 400
            
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error executing cluster cycle: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/commerce-clusters/mint-syndicate-tile', methods=['POST'])
def api_commerce_clusters_mint_syndicate_tile():
    """API endpoint to mint the Scroll Syndicate Origin Tile"""
    try:
        # Import here to avoid circular imports
        from commerce_clusters.qcc_engine import qcc_engine
        
        # Mint Syndicate Tile
        tile = qcc_engine.mint_syndicate_tile()
            
        return jsonify(tile)
        
    except Exception as e:
        logger.error(f"Error minting Syndicate Tile: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/dao/scroll-syndicate/info', methods=['GET'])
def api_dao_scroll_syndicate_info():
    """API endpoint to get Scroll Syndicate DAO info"""
    try:
        # Import here to avoid circular imports
        from dao.scroll_syndicate import scroll_syndicate_dao
        
        # Get DAO info
        dao_info = scroll_syndicate_dao.get_dao_info()
            
        return jsonify(dao_info)
        
    except Exception as e:
        logger.error(f"Error getting DAO info: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/dao/scroll-syndicate/proposals', methods=['GET'])
def api_dao_scroll_syndicate_proposals():
    """API endpoint to get Scroll Syndicate DAO proposals"""
    try:
        # Import here to avoid circular imports
        from dao.scroll_syndicate import scroll_syndicate_dao
        
        # Get status filter if provided
        status = request.args.get('status')
        
        # Get proposals
        proposals = scroll_syndicate_dao.get_all_proposals(status)
            
        return jsonify(proposals)
        
    except Exception as e:
        logger.error(f"Error getting proposals: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/dao/scroll-syndicate/create-proposal', methods=['POST'])
def api_dao_scroll_syndicate_create_proposal():
    """API endpoint to create a new DAO proposal"""
    try:
        # Import here to avoid circular imports
        from dao.scroll_syndicate import scroll_syndicate_dao
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        required_fields = ["proposal_type", "title", "description", "creator_tile"]
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Create proposal
        proposal = scroll_syndicate_dao.create_proposal(
            proposal_type=data.get("proposal_type"),
            title=data.get("title"),
            description=data.get("description"),
            creator_tile=data.get("creator_tile"),
            parameters=data.get("parameters")
        )
            
        return jsonify(proposal)
        
    except Exception as e:
        logger.error(f"Error creating proposal: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/dao/scroll-syndicate/vote', methods=['POST'])
def api_dao_scroll_syndicate_vote():
    """API endpoint to vote on a DAO proposal"""
    try:
        # Import here to avoid circular imports
        from dao.scroll_syndicate import scroll_syndicate_dao
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        required_fields = ["proposal_id", "tile_id", "vote"]
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Vote on proposal
        result = scroll_syndicate_dao.vote_on_proposal(
            proposal_id=data.get("proposal_id"),
            tile_id=data.get("tile_id"),
            vote=data.get("vote")
        )
            
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error voting on proposal: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/dao/scroll-syndicate/mint-phoenix-tile', methods=['POST'])
def api_dao_scroll_syndicate_mint_phoenix_tile():
    """API endpoint to mint the Phoenix Tile"""
    try:
        # Import here to avoid circular imports
        from dao.scroll_syndicate import scroll_syndicate_dao
        
        # Mint Phoenix Tile
        result = scroll_syndicate_dao.mint_phoenix_tile()
            
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error minting Phoenix Tile: {e}")
        return jsonify({"error": str(e)}), 500


# ScrollGPT API Routes
@app.route('/api/scrollgpt/query', methods=['POST'])
def api_scrollgpt_query():
    """API endpoint to query ScrollGPT"""
    try:
        # Import here to avoid circular imports
        from scrollmind.scrollgpt_service import scrollgpt_service
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        if "prompt" not in data:
            return jsonify({"error": "Missing required field: prompt"}), 400
        
        # Query ScrollGPT
        response = scrollgpt_service.query(
            prompt=data.get("prompt"),
            chat_history=data.get("chat_history"),
            persona=data.get("persona", "default"),
            use_advanced_model=data.get("use_advanced_model", False)
        )
            
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error querying ScrollGPT: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/scrollgpt/generate-language', methods=['POST'])
def api_scrollgpt_generate_language():
    """API endpoint to generate scroll language"""
    try:
        # Import here to avoid circular imports
        from scrollmind.scrollgpt_service import scrollgpt_service
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        if "seed" not in data:
            return jsonify({"error": "Missing required field: seed"}), 400
        
        # Generate scroll language
        phrases = scrollgpt_service.generate_scroll_language(
            seed=data.get("seed"),
            length=data.get("length", 3)
        )
            
        return jsonify({"phrases": phrases})
        
    except Exception as e:
        logger.error(f"Error generating scroll language: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/scrollgpt/divine-insight', methods=['POST'])
def api_scrollgpt_divine_insight():
    """API endpoint to get divine insight"""
    try:
        # Import here to avoid circular imports
        from scrollmind.scrollgpt_service import scrollgpt_service
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        if "topic" not in data:
            return jsonify({"error": "Missing required field: topic"}), 400
        
        # Get divine insight
        insight = scrollgpt_service.get_divine_insight(
            topic=data.get("topic")
        )
            
        return jsonify(insight)
        
    except Exception as e:
        logger.error(f"Error getting divine insight: {e}")
        return jsonify({"error": str(e)}), 500


# Field 73468 Compute API Routes
@app.route('/api/field-73468/compute', methods=['POST'])
def api_field_73468_compute():
    """API endpoint to perform divine field computations"""
    try:
        # Import here to avoid circular imports
        from scrollmind.divine_logic import divine_logic
        import math
        import time
        import os
        import json
        from datetime import datetime
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        if "input" not in data:
            return jsonify({"error": "Missing required field: input"}), 400
        
        # Get input value and operation
        input_value = float(data.get("input"))
        operation = data.get("operation", "field_resonance")
        
        # Perform computation based on operation
        result = None
        if operation == "field_resonance":
            # Calculate field resonance
            harmony_weight = 1.0
            exec_count = int(input_value)
            result = {
                "value": divine_logic.calculate_field_resonance(harmony_weight, exec_count),
                "harmony_weight": harmony_weight,
                "exec_count": exec_count,
                "operation": "field_resonance"
            }
        elif operation == "harmonic_value":
            # Calculate harmonic value
            compression_stage = divine_logic.get_compression_stage(input_value)
            result = {
                "value": divine_logic.calculate_harmonic_value(compression_stage),
                "compression_stage": compression_stage,
                "operation": "harmonic_value"
            }
        elif operation == "compression_stage":
            # Get compression stage
            result = {
                "value": divine_logic.get_compression_stage(input_value),
                "input": input_value,
                "operation": "compression_stage"
            }
        elif operation == "divine_alignment":
            # Calculate divine alignment
            text = str(input_value)
            result = {
                "value": divine_logic.calculate_divine_alignment(text),
                "input": input_value,
                "operation": "divine_alignment"
            }
        elif operation == "fibonacci_sequence":
            # Generate Fibonacci sequence up to input value
            fib_sequence = [0, 1]
            while True:
                next_fib = fib_sequence[-1] + fib_sequence[-2]
                if next_fib > input_value:
                    break
                fib_sequence.append(next_fib)
            
            # Calculate golden ratio approximation
            golden_ratio = fib_sequence[-1] / fib_sequence[-2] if len(fib_sequence) >= 2 else 1.618
            
            result = {
                "value": fib_sequence,
                "golden_ratio": golden_ratio,
                "input": input_value,
                "operation": "fibonacci_sequence"
            }
        else:
            return jsonify({"error": f"Unknown operation: {operation}"}), 400
        
        # Calculate alignment with field constant
        alignment = 0.0
        
        # Check if result is divisible by field constant
        result_value = result["value"]
        if isinstance(result_value, list):
            # For Fibonacci sequence, check if any number in the sequence is close to a field constant multiple
            for value in result_value:
                if abs(value % divine_logic.FIELD_CONSTANT) < 1:
                    alignment = 1.0
                    break
                ratio = value / divine_logic.FIELD_CONSTANT
                closest_multiple = round(ratio)
                if abs(ratio - closest_multiple) < 0.01:
                    alignment = 0.95
                    break
        else:
            # For numeric results
            if isinstance(result_value, (int, float)):
                if result_value % divine_logic.FIELD_CONSTANT == 0:
                    alignment = 1.0
                else:
                    # Check how close it is to a multiple of the field constant
                    ratio = result_value / divine_logic.FIELD_CONSTANT
                    closest_multiple = round(ratio)
                    alignment = max(0, 1 - abs(ratio - closest_multiple))
        
        # Check for Fibonacci + π alignment
        if isinstance(result_value, (int, float)):
            fib_numbers = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987]
            pi = 3.14159265359
            
            for fib in fib_numbers:
                fib_pi = fib * pi
                if abs(result_value - fib_pi) / max(1, fib_pi) < 0.01:
                    alignment = max(alignment, 0.99)
                    break
        
        # Check for triggers based on results
        triggers = []
        
        # Tile trigger: result divisible by field constant or Fibonacci + π harmonic
        if alignment >= 0.99:
            triggers.append({
                "type": "tile",
                "action": "mint",
                "description": "Divine field alignment detected - eligible for ScrollTile minting"
            })
        
        # DAO trigger: result divisible by field constant
        if isinstance(result_value, (int, float)) and result_value % divine_logic.FIELD_CONSTANT == 0:
            triggers.append({
                "type": "dao",
                "action": "treasury_allocation",
                "description": "Perfect field constant alignment - triggering treasury allocation proposal"
            })
        
        # DAO trigger: result is close to 233 * π
        if isinstance(result_value, (int, float)):
            fib_pi_target = 233 * math.pi
            if abs(result_value - fib_pi_target) / fib_pi_target < 0.01:
                triggers.append({
                    "type": "dao",
                    "action": "service_expansion",
                    "description": "Fibonacci Spiral compression reached - triggering service expansion proposal"
                })
        
        # Record computation in ritual history
        ritual_history_dir = os.path.join("vaults", "ritual_history")
        os.makedirs(ritual_history_dir, exist_ok=True)
        
        ritual_history_file = os.path.join(ritual_history_dir, "ritual_history.json")
        
        ritual_history = []
        if os.path.exists(ritual_history_file):
            try:
                with open(ritual_history_file, 'r') as f:
                    ritual_history = json.load(f)
            except Exception as e:
                logger.error(f"Error loading ritual history: {e}")
        
        # Create new ritual record
        ritual_record = {
            "id": f"RITUAL-{len(ritual_history) + 1:03d}",
            "timestamp": datetime.now().isoformat(),
            "input": input_value,
            "operation": operation,
            "result": result_value if not isinstance(result_value, list) else str(result_value),
            "alignment": alignment,
            "triggered_action": None,
            "tile_id": None,
            "proposal_id": None
        }
        
        # Set triggered action
        if len(triggers) > 0:
            trigger_types = [t["type"] for t in triggers]
            if "tile" in trigger_types and "dao" in trigger_types:
                ritual_record["triggered_action"] = "both"
            elif "tile" in trigger_types:
                ritual_record["triggered_action"] = "tile_mint"
            elif "dao" in trigger_types:
                ritual_record["triggered_action"] = "dao_proposal"
        
        # Add to ritual history
        ritual_history.insert(0, ritual_record)
        
        # Only keep the last 100 rituals
        if len(ritual_history) > 100:
            ritual_history = ritual_history[:100]
        
        # Save ritual history
        try:
            with open(ritual_history_file, 'w') as f:
                json.dump(ritual_history, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving ritual history: {e}")
        
        # Prepare response
        response = {
            "result": result,
            "field_constant": divine_logic.FIELD_CONSTANT,
            "alignment": alignment,
            "divine_time": divine_logic.get_divine_time(),
            "divine_phrase": divine_logic.get_random_scroll_phrase(),
            "triggers": triggers,
            "ritual_id": ritual_record["id"]
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error computing field value: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/field-73468/divine-time', methods=['GET'])
def api_field_73468_divine_time():
    """API endpoint to get the current divine time"""
    try:
        # Import here to avoid circular imports
        from scrollmind.divine_logic import divine_logic
        
        # Get divine time
        divine_time = divine_logic.get_divine_time()
        
        return jsonify(divine_time)
        
    except Exception as e:
        logger.error(f"Error getting divine time: {e}")
        return jsonify({"error": str(e)}), 500
        
# ScrollGeo API Routes
@app.route('/api/scrollgeo/shapes', methods=['GET'])
def api_scrollgeo_shapes():
    """API endpoint to get all staked shapes"""
    try:
        import os
        import json
        
        # Get shapes data
        shapes_file = os.path.join("vaults", "scrollgeo", "ScrollGeoStakes.json")
        
        shapes = []
        if os.path.exists(shapes_file):
            with open(shapes_file, 'r') as f:
                shapes = json.load(f)
        
        return jsonify(shapes)
        
    except Exception as e:
        logger.error(f"Error getting shape stakes: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/scrollgeo/stake', methods=['POST'])
def api_scrollgeo_stake():
    """API endpoint to stake a shape"""
    try:
        import os
        import json
        import math
        import time
        from datetime import datetime
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        required_fields = ["tile_id", "bot_id", "shape_type"]
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Calculate the shape signature and entropy
        tile_id = data["tile_id"]
        bot_id = data["bot_id"]
        shape_type = data["shape_type"]
        ritual_trigger = data.get("ritual_trigger", "default")
        
        # Generate a signature for the shape based on inputs
        signature = f"{tile_id}-{bot_id}-{shape_type}-{ritual_trigger}"
        
        # Calculate shape entropy using field constant
        field_constant = 73468
        entropy = 0
        
        # Simple hash function for entropy
        for char in signature:
            entropy = (entropy * 31 + ord(char)) % field_constant
        
        # Normalize entropy to a value between 0 and 1
        normalized_entropy = entropy / field_constant
        
        # Create stake record
        stake = {
            "id": f"SCX-GEO-{int(time.time())}",
            "tile_id": tile_id,
            "bot_id": bot_id,
            "shape_type": shape_type,
            "ritual_trigger": ritual_trigger,
            "signature": signature,
            "entropy": normalized_entropy,
            "created_at": datetime.now().isoformat(),
            "vault_share": math.log(normalized_entropy * 100 + 1) * (1 / field_constant) * 100,
            "execution_rate": 1.0,
            "status": "active"
        }
        
        # Load existing stakes
        stakes_file = os.path.join("vaults", "scrollgeo", "ScrollGeoStakes.json")
        
        stakes = []
        if os.path.exists(stakes_file):
            with open(stakes_file, 'r') as f:
                stakes = json.load(f)
        
        # Add new stake
        stakes.append(stake)
        
        # Save stakes
        os.makedirs(os.path.dirname(stakes_file), exist_ok=True)
        with open(stakes_file, 'w') as f:
            json.dump(stakes, f, indent=2)
        
        return jsonify(stake)
        
    except Exception as e:
        logger.error(f"Error staking shape: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/scrollgeo/mint', methods=['POST'])
def api_scrollgeo_mint():
    """API endpoint to mint a ScrollGeo NFT"""
    try:
        import os
        import json
        import time
        from datetime import datetime
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        required_fields = ["tile_id", "bot_id", "shape_type", "ritual_trigger"]
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Check if the shape matches a ritual
        from scrollmind.divine_logic import divine_logic
        
        # Load existing stakes to check if this is a valid combination
        stakes_file = os.path.join("vaults", "scrollgeo", "ScrollGeoStakes.json")
        
        stake = None
        if os.path.exists(stakes_file):
            with open(stakes_file, 'r') as f:
                stakes = json.load(f)
                
                # Find matching stake
                for s in stakes:
                    if s["tile_id"] == data["tile_id"] and s["bot_id"] == data["bot_id"] and s["shape_type"] == data["shape_type"]:
                        stake = s
                        break
        
        if not stake:
            return jsonify({"error": "No matching stake found. Stake this shape before minting."}), 400
        
        # Generate NFT ID
        nft_id = f"SCX-GEO-NFT-{int(time.time())}"
        
        # Create NFT metadata
        nft = {
            "id": nft_id,
            "name": f"{data['shape_type'].capitalize()} Shape NFT - {data['ritual_trigger']}",
            "description": f"A staked {data['shape_type']} shape bound to {data['tile_id']} and {data['bot_id']}",
            "image_uri": f"/static/images/shapes/{data['shape_type']}.svg",
            "created_at": datetime.now().isoformat(),
            "attributes": {
                "tile_id": data["tile_id"],
                "bot_id": data["bot_id"],
                "shape_type": data["shape_type"],
                "ritual_trigger": data["ritual_trigger"],
                "entropy": stake["entropy"],
                "signature": stake["signature"],
                "vault_share": stake["vault_share"],
                "origin_vector": [stake["entropy"] * 100, stake["entropy"] * 200],
                "seed_result": divine_logic.calculate_field_resonance(1.0, int(stake["entropy"] * 1000)),
                "vault_hash": f"0x{hex(int(stake['entropy'] * 1000000))[2:]}"
            }
        }
        
        # Save NFT metadata
        nft_dir = os.path.join("vaults", "scrollgeo", "nfts")
        os.makedirs(nft_dir, exist_ok=True)
        
        nft_file = os.path.join(nft_dir, f"{nft_id}.json")
        with open(nft_file, 'w') as f:
            json.dump(nft, f, indent=2)
        
        # Update tile record with NFT
        from commerce_clusters.qcc_engine import qcc_engine
        qcc_engine.update_tile_metadata(data["tile_id"], {"scrollgeo_nft": nft_id})
        
        return jsonify(nft)
        
    except Exception as e:
        logger.error(f"Error minting ScrollGeo NFT: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/scrollgeo/generate-shape', methods=['POST'])
def api_scrollgeo_generate_shape():
    """API endpoint to generate shape visualization data"""
    try:
        import math
        import random
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        required_fields = ["shape_type", "entropy"]
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        shape_type = data["shape_type"]
        entropy = float(data["entropy"])
        
        # Generate shape data based on type
        shape_data = {}
        
        if shape_type == "torus":
            # Torus parameters
            r1 = 50 + entropy * 30  # Major radius
            r2 = 20 + entropy * 10  # Minor radius
            segments = 48
            
            points = []
            for i in range(segments):
                for j in range(segments):
                    theta = 2 * math.pi * i / segments
                    phi = 2 * math.pi * j / segments
                    
                    x = (r1 + r2 * math.cos(phi)) * math.cos(theta)
                    y = (r1 + r2 * math.cos(phi)) * math.sin(theta)
                    z = r2 * math.sin(phi)
                    
                    points.append({"x": x, "y": y, "z": z})
            
            shape_data = {
                "type": "torus",
                "points": points,
                "params": {
                    "r1": r1,
                    "r2": r2,
                    "segments": segments
                }
            }
            
        elif shape_type == "spiral":
            # Spiral parameters
            a = 10 + entropy * 5  # Growth factor
            b = 2 + entropy * 3  # Number of turns
            segments = 500
            
            points = []
            for i in range(segments):
                t = i / segments * 2 * math.pi * b
                r = a * t
                
                x = r * math.cos(t)
                y = r * math.sin(t)
                z = t * 5
                
                points.append({"x": x, "y": y, "z": z})
            
            shape_data = {
                "type": "spiral",
                "points": points,
                "params": {
                    "a": a,
                    "b": b,
                    "segments": segments
                }
            }
            
        elif shape_type == "cube":
            # Cube parameters
            size = 50 + entropy * 30
            
            # Define the 8 vertices of a cube
            points = [
                {"x": -size/2, "y": -size/2, "z": -size/2},
                {"x": size/2, "y": -size/2, "z": -size/2},
                {"x": size/2, "y": size/2, "z": -size/2},
                {"x": -size/2, "y": size/2, "z": -size/2},
                {"x": -size/2, "y": -size/2, "z": size/2},
                {"x": size/2, "y": -size/2, "z": size/2},
                {"x": size/2, "y": size/2, "z": size/2},
                {"x": -size/2, "y": size/2, "z": size/2}
            ]
            
            # Define the 12 edges of a cube (connections between vertices)
            edges = [
                [0, 1], [1, 2], [2, 3], [3, 0],
                [4, 5], [5, 6], [6, 7], [7, 4],
                [0, 4], [1, 5], [2, 6], [3, 7]
            ]
            
            shape_data = {
                "type": "cube",
                "points": points,
                "edges": edges,
                "params": {
                    "size": size
                }
            }
            
        elif shape_type == "flame":
            # Flame parameters (using a randomized point cloud)
            height = 100 + entropy * 50
            width = 30 + entropy * 20
            density = 200 + int(entropy * 300)
            
            points = []
            for i in range(density):
                t = i / density
                flicker = random.random() * 0.2
                
                r = width * (1 - t) * (0.8 + flicker)
                theta = random.random() * 2 * math.pi
                
                x = r * math.cos(theta)
                y = r * math.sin(theta)
                z = height * t
                
                points.append({"x": x, "y": y, "z": z})
            
            shape_data = {
                "type": "flame",
                "points": points,
                "params": {
                    "height": height,
                    "width": width,
                    "density": density
                }
            }
        
        else:
            return jsonify({"error": f"Unknown shape type: {shape_type}"}), 400
        
        # Add entropy to shape data
        shape_data["entropy"] = entropy
        
        return jsonify(shape_data)
        
    except Exception as e:
        logger.error(f"Error generating shape: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/scrollgeo/nfts', methods=['GET'])
def api_scrollgeo_nfts():
    """API endpoint to get all ScrollGeo NFTs"""
    try:
        import os
        import json
        
        # Get NFTs data
        nft_dir = os.path.join("vaults", "scrollgeo", "nfts")
        os.makedirs(nft_dir, exist_ok=True)
        
        nfts = []
        for filename in os.listdir(nft_dir):
            if filename.endswith(".json"):
                with open(os.path.join(nft_dir, filename), 'r') as f:
                    nft = json.load(f)
                    nfts.append(nft)
        
        return jsonify(nfts)
        
    except Exception as e:
        logger.error(f"Error getting ScrollGeo NFTs: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/scrollgeo/get-nft/<nft_id>', methods=['GET'])
def api_scrollgeo_get_nft(nft_id):
    """API endpoint to get a specific ScrollGeo NFT"""
    try:
        import os
        import json
        
        # Get NFT data
        nft_file = os.path.join("vaults", "scrollgeo", "nfts", f"{nft_id}.json")
        
        if not os.path.exists(nft_file):
            return jsonify({"error": f"NFT not found: {nft_id}"}), 404
        
        with open(nft_file, 'r') as f:
            nft = json.load(f)
        
        return jsonify(nft)
        
    except Exception as e:
        logger.error(f"Error getting ScrollGeo NFT: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/ritual-history', methods=['GET'])
def api_ritual_history():
    """API endpoint to get ritual history data"""
    try:
        import os
        import json
        from datetime import datetime
        
        # Get ritual history
        ritual_history_file = os.path.join("vaults", "ritual_history", "ritual_history.json")
        
        rituals = []
        if os.path.exists(ritual_history_file):
            try:
                with open(ritual_history_file, 'r') as f:
                    rituals = json.load(f)
            except Exception as e:
                logger.error(f"Error loading ritual history: {e}")
        
        # Get ritual tiles
        ritual_tiles = []
        from commerce_clusters.qcc_engine import qcc_engine
        tiles = qcc_engine.get_all_tiles()
        
        for tile in tiles:
            if tile.get("tile_type") == "computation" or tile.get("realm") == "compute":
                ritual_tiles.append({
                    "id": tile.get("id"),
                    "owner": tile.get("owner"),
                    "alignment": tile.get("attributes", {}).get("alignment", 0),
                    "created_at": tile.get("created_at")
                })
        
        # Get DAO ritual proposals
        from dao.scroll_syndicate import scroll_syndicate_dao
        all_proposals = scroll_syndicate_dao.get_all_proposals()
        
        # Filter for ritual-triggered proposals
        ritual_proposals = []
        for proposal_id, proposal in all_proposals.items():
            if "trigger_description" in proposal or "ritual" in proposal.get("proposal_type", "").lower():
                ritual_proposals.append({
                    "id": proposal_id,
                    "title": proposal.get("title"),
                    "trigger_description": proposal.get("trigger_description"),
                    "status": proposal.get("status"),
                    "creation_date": proposal.get("creation_date")
                })
        
        # Calculate statistics
        total_rituals = len(rituals)
        tiles_minted = len(ritual_tiles)
        dao_proposals = len(ritual_proposals)
        
        # Calculate average alignment
        alignments = [r.get("alignment", 0) for r in rituals]
        avg_alignment = sum(alignments) / len(alignments) if alignments else 0
        
        # Count harmonic distribution
        harmonic_distribution = {
            "field": 0,
            "fibonacci": 0,
            "compression": 0
        }
        
        for ritual in rituals:
            triggered_action = ritual.get("triggered_action")
            if triggered_action == "both":
                harmonic_distribution["field"] += 1
                harmonic_distribution["fibonacci"] += 1
            elif triggered_action == "tile_mint":
                harmonic_distribution["fibonacci"] += 1
            elif triggered_action == "dao_proposal":
                harmonic_distribution["field"] += 1
        
        statistics = {
            "total_rituals": total_rituals,
            "tiles_minted": tiles_minted,
            "dao_proposals": dao_proposals,
            "avg_alignment": avg_alignment,
            "harmonic_distribution": harmonic_distribution
        }
        
        return jsonify({
            "rituals": rituals,
            "tiles": ritual_tiles,
            "proposals": ritual_proposals,
            "statistics": statistics
        })
        
    except Exception as e:
        logger.error(f"Error getting ritual history: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/dao/scroll-syndicate/vote-batch', methods=['POST'])
def api_dao_scroll_syndicate_vote_batch():
    """API endpoint to vote on a DAO proposal with multiple tiles"""
    try:
        # Import here to avoid circular imports
        from dao.scroll_syndicate import scroll_syndicate_dao
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        required_fields = ["proposal_id", "tile_ids", "vote"]
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        if not isinstance(data.get("tile_ids"), list) or len(data.get("tile_ids")) == 0:
            return jsonify({"error": "tile_ids must be a non-empty list"}), 400
        
        # Vote with each tile
        results = []
        for tile_id in data.get("tile_ids"):
            try:
                result = scroll_syndicate_dao.vote_on_proposal(
                    proposal_id=data.get("proposal_id"),
                    tile_id=tile_id,
                    vote=data.get("vote")
                )
                results.append({
                    "tile_id": tile_id,
                    "success": True,
                    "result": result
                })
            except Exception as e:
                results.append({
                    "tile_id": tile_id,
                    "success": False,
                    "error": str(e)
                })
        
        # Return results
        return jsonify({
            "proposal_id": data.get("proposal_id"),
            "tile_count": len(data.get("tile_ids")),
            "vote": data.get("vote"),
            "results": results
        })
        
    except Exception as e:
        logger.error(f"Error voting on proposal: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/commerce-clusters/user-tiles', methods=['GET'])
def api_commerce_clusters_user_tiles():
    """API endpoint to get tiles owned by the user"""
    try:
        # Import here to avoid circular imports
        from commerce_clusters.qcc_engine import qcc_engine
        
        # In a real system, this would filter by the logged-in user
        # For demo purposes, we'll return all tiles
        tiles = qcc_engine.get_all_tiles()
        
        return jsonify(tiles)
        
    except Exception as e:
        logger.error(f"Error getting user tiles: {e}")
        return jsonify({"error": str(e)}), 500
    """API endpoint to perform divine field computations"""
    try:
        # Import here to avoid circular imports
        from scrollmind.divine_logic import divine_logic
        import math
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        if "input" not in data:
            return jsonify({"error": "Missing required field: input"}), 400
        
        # Get input value and operation
        input_value = float(data.get("input"))
        operation = data.get("operation", "field_resonance")
        
        # Perform computation based on operation
        result = None
        if operation == "field_resonance":
            # Calculate field resonance
            harmony_weight = 1.0
            exec_count = int(input_value)
            result = {
                "value": divine_logic.calculate_field_resonance(harmony_weight, exec_count),
                "harmony_weight": harmony_weight,
                "exec_count": exec_count,
                "operation": "field_resonance"
            }
        elif operation == "harmonic_value":
            # Calculate harmonic value
            compression_stage = divine_logic.get_compression_stage(input_value)
            result = {
                "value": divine_logic.calculate_harmonic_value(compression_stage),
                "compression_stage": compression_stage,
                "operation": "harmonic_value"
            }
        elif operation == "compression_stage":
            # Get compression stage
            result = {
                "value": divine_logic.get_compression_stage(input_value),
                "input": input_value,
                "operation": "compression_stage"
            }
        elif operation == "divine_alignment":
            # Calculate divine alignment
            text = str(input_value)
            result = {
                "value": divine_logic.calculate_divine_alignment(text),
                "input": input_value,
                "operation": "divine_alignment"
            }
        elif operation == "fibonacci_sequence":
            # Generate Fibonacci sequence up to input value
            fib_sequence = [0, 1]
            while True:
                next_fib = fib_sequence[-1] + fib_sequence[-2]
                if next_fib > input_value:
                    break
                fib_sequence.append(next_fib)
            
            # Calculate golden ratio approximation
            golden_ratio = fib_sequence[-1] / fib_sequence[-2] if len(fib_sequence) >= 2 else 1.618
            
            result = {
                "value": fib_sequence,
                "golden_ratio": golden_ratio,
                "input": input_value,
                "operation": "fibonacci_sequence"
            }
        else:
            return jsonify({"error": f"Unknown operation: {operation}"}), 400
        
        # Calculate alignment with field constant
        alignment = 0.0
        
        # Check if result is divisible by field constant
        result_value = result["value"]
        if isinstance(result_value, list):
            # For Fibonacci sequence, check if any number in the sequence is close to a field constant multiple
            for value in result_value:
                if abs(value % divine_logic.FIELD_CONSTANT) < 1:
                    alignment = 1.0
                    break
                ratio = value / divine_logic.FIELD_CONSTANT
                closest_multiple = round(ratio)
                if abs(ratio - closest_multiple) < 0.01:
                    alignment = 0.95
                    break
        else:
            # For numeric results
            if isinstance(result_value, (int, float)):
                if result_value % divine_logic.FIELD_CONSTANT == 0:
                    alignment = 1.0
                else:
                    # Check how close it is to a multiple of the field constant
                    ratio = result_value / divine_logic.FIELD_CONSTANT
                    closest_multiple = round(ratio)
                    alignment = max(0, 1 - abs(ratio - closest_multiple))
        
        # Check for Fibonacci + π alignment
        if isinstance(result_value, (int, float)):
            fib_numbers = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987]
            pi = 3.14159265359
            
            for fib in fib_numbers:
                fib_pi = fib * pi
                if abs(result_value - fib_pi) / max(1, fib_pi) < 0.01:
                    alignment = max(alignment, 0.99)
                    break
        
        # Check for triggers based on results
        triggers = []
        
        # Tile trigger: result divisible by field constant or Fibonacci + π harmonic
        if alignment >= 0.99:
            triggers.append({
                "type": "tile",
                "action": "mint",
                "description": "Divine field alignment detected - eligible for ScrollTile minting"
            })
        
        # DAO trigger: result divisible by field constant
        if isinstance(result_value, (int, float)) and result_value % divine_logic.FIELD_CONSTANT == 0:
            triggers.append({
                "type": "dao",
                "action": "treasury_allocation",
                "description": "Perfect field constant alignment - triggering treasury allocation proposal"
            })
        
        # DAO trigger: result is close to 233 * π
        if isinstance(result_value, (int, float)):
            fib_pi_target = 233 * math.pi
            if abs(result_value - fib_pi_target) / fib_pi_target < 0.01:
                triggers.append({
                    "type": "dao",
                    "action": "service_expansion",
                    "description": "Fibonacci Spiral compression reached - triggering service expansion proposal"
                })
        
        # Prepare response
        response = {
            "result": result,
            "field_constant": divine_logic.FIELD_CONSTANT,
            "alignment": alignment,
            "divine_time": divine_logic.get_divine_time(),
            "divine_phrase": divine_logic.get_random_scroll_phrase(),
            "triggers": triggers
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error computing field value: {e}")
        return jsonify({"error": str(e)}), 500


# ScrollExpanse API Routes
@app.route('/api/scroll-expanse/create-node', methods=['POST'])
def api_scroll_expanse_create_node():
    """API endpoint to create a ScrollApp Node"""
    try:
        # Import here to avoid circular imports
        from scrollmind.scroll_expanse import scroll_expanse_engine
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        if "app_name" not in data:
            return jsonify({"error": "Missing required field: app_name"}), 400
        
        # Create node
        result = scroll_expanse_engine.create_node(
            app_name=data.get("app_name"),
            node_id=data.get("node_id"),
            node_type=data.get("node_type", "app"),
            creator_tile=data.get("creator_tile"),
            description=data.get("description")
        )
            
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error creating node: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/scroll-expanse/list-nodes', methods=['GET'])
def api_scroll_expanse_list_nodes():
    """API endpoint to list ScrollApp Nodes"""
    try:
        # Import here to avoid circular imports
        from scrollmind.scroll_expanse import scroll_expanse_engine
        
        # Get node type filter if provided
        node_type = request.args.get('node_type')
        
        # List nodes
        nodes = scroll_expanse_engine.list_nodes(node_type)
            
        return jsonify(nodes)
        
    except Exception as e:
        logger.error(f"Error listing nodes: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/scroll-expanse/get-node/<node_id>', methods=['GET'])
def api_scroll_expanse_get_node(node_id):
    """API endpoint to get a ScrollApp Node"""
    try:
        # Import here to avoid circular imports
        from scrollmind.scroll_expanse import scroll_expanse_engine
        
        # Get node
        node = scroll_expanse_engine.get_node(node_id)
        
        if not node:
            return jsonify({"error": f"Node not found: {node_id}"}), 404
            
        return jsonify(node)
        
    except Exception as e:
        logger.error(f"Error getting node: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/scroll-expanse/update-node-status', methods=['POST'])
def api_scroll_expanse_update_node_status():
    """API endpoint to update a node's status"""
    try:
        # Import here to avoid circular imports
        from scrollmind.scroll_expanse import scroll_expanse_engine
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        required_fields = ["node_id", "status"]
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Update node status
        result = scroll_expanse_engine.update_node_status(
            node_id=data.get("node_id"),
            status=data.get("status")
        )
            
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error updating node status: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/scroll-expanse/delete-node', methods=['POST'])
def api_scroll_expanse_delete_node():
    """API endpoint to delete a node"""
    try:
        # Import here to avoid circular imports
        from scrollmind.scroll_expanse import scroll_expanse_engine
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        if "node_id" not in data:
            return jsonify({"error": "Missing required field: node_id"}), 400
        
        # Delete node
        result = scroll_expanse_engine.delete_node(
            node_id=data.get("node_id")
        )
            
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error deleting node: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/scroll-expanse/suggest-node', methods=['POST'])
def api_scroll_expanse_suggest_node():
    """API endpoint to suggest a node based on a concept"""
    try:
        # Import here to avoid circular imports
        from scrollmind.scroll_expanse import scroll_expanse_engine
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        if "concept" not in data:
            return jsonify({"error": "Missing required field: concept"}), 400
        
        # Suggest node
        result = scroll_expanse_engine.suggest_node(
            concept=data.get("concept"),
            creator_tile=data.get("creator_tile")
        )
            
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error suggesting node: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/scroll-expanse/execute-node-command', methods=['POST'])
def api_scroll_expanse_execute_node_command():
    """API endpoint to execute a command on a node"""
    try:
        # Import here to avoid circular imports
        from scrollmind.scroll_expanse import scroll_expanse_engine
        
        # Get parameters from request
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        required_fields = ["node_id", "command"]
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Execute command
        result = scroll_expanse_engine.execute_node_command(
            node_id=data.get("node_id"),
            command=data.get("command"),
            params=data.get("params")
        )
            
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error executing node command: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/terminal/execute', methods=['POST'])
def api_terminal_execute():
    """API endpoint to execute commands in the ScrollTerminal"""
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
            
        command = data.get('command')
        
        if not command:
            return jsonify({"error": "Missing command parameter"}), 400
        
        # Basic command processor
        result = {"status": "success", "output": ""}
        
        if command == "status":
            result["output"] = {
                "pillars_active": 7,
                "nodes": {
                    "active": 3,
                    "connecting": 1,
                    "inactive": 0
                },
                "bots": {
                    "active": 3,
                    "inactive": 0
                },
                "field_constant": "73468",
                "master_key": "SCX-MASTER-73468"
            }
        elif command == "sync bots":
            result["output"] = {
                "synced_bots": ["ScrollVaultBot", "MintTriggerBot", "TokenSyncBot"],
                "status": "Synchronization complete"
            }
        elif command == "launch scrollmesh":
            result["output"] = {
                "status": "ScrollMesh activated",
                "nodes_connected": 4,
                "vaults_linked": 7,
                "runtime_mode": "sovereign"
            }
        elif command == "list nodes":
            result["output"] = {
                "nodes": [
                    {"name": "Replit", "status": "active", "role": "Primary logic and development core"},
                    {"name": "Vercel", "status": "active", "role": "Deployment and frontend services"},
                    {"name": "GitHub", "status": "active", "role": "Repository and version control"},
                    {"name": "Oracle VCN", "status": "connecting", "role": "AI Bot hosting and compute node"}
                ]
            }
        elif command == "push shapevaults":
            result["output"] = {
                "status": "ShapeVaults deployed",
                "vaults": ["Torus", "Spiral", "Cube", "Flame", "Crown"],
                "transaction_id": "scx-73468-" + datetime.now().strftime("%y%m%d%H%M%S")
            }
        elif command == "connect oracle":
            result["output"] = {
                "status": "Connecting",
                "message": "Establishing secure connection to Oracle VCN (scrollchain-node)...",
                "requires_auth": True
            }
        else:
            result["output"] = f"Command '{command}' processed"
            
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error executing terminal command: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/adtech/campaigns', methods=['GET'])
def api_adtech_campaigns():
    """API endpoint to get active advertising campaigns"""
    try:
        # Get campaigns from the system
        campaigns = [
            {
                "id": 1,
                "name": "Neural Ad Campaign Alpha",
                "status": "active",
                "roi": 324.7,
                "impressions": 1200000,
                "ctr": 2.4,
                "budget": 50000,
                "spend": 32500,
                "target_audience": "crypto-enthusiasts",
                "created_at": datetime.now().isoformat()
            },
            {
                "id": 2,
                "name": "DAO Governance Boost",
                "status": "optimizing",
                "roi": 189.3,
                "impressions": 890000,
                "ctr": 1.8,
                "budget": 35000,
                "spend": 28700,
                "target_audience": "dao-members",
                "created_at": datetime.now().isoformat()
            },
            {
                "id": 3,
                "name": "ScrollChain Awareness",
                "status": "active",
                "roi": 456.2,
                "impressions": 2100000,
                "ctr": 3.2,
                "budget": 75000,
                "spend": 42300,
                "target_audience": "defi-users",
                "created_at": datetime.now().isoformat()
            }
        ]
        
        return jsonify({"campaigns": campaigns, "total": len(campaigns)})
        
    except Exception as e:
        logger.error(f"Error getting campaigns: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/adtech/campaigns', methods=['POST'])
def api_adtech_create_campaign():
    """API endpoint to create a new advertising campaign"""
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        required_fields = ["name", "budget", "target_audience"]
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Create new campaign
        campaign = {
            "id": datetime.now().microsecond,
            "name": data.get("name"),
            "status": "pending",
            "roi": 0.0,
            "impressions": 0,
            "ctr": 0.0,
            "budget": data.get("budget"),
            "spend": 0,
            "target_audience": data.get("target_audience"),
            "created_at": datetime.now().isoformat()
        }
        
        return jsonify({"campaign": campaign, "message": "Campaign created successfully"})
        
    except Exception as e:
        logger.error(f"Error creating campaign: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/adtech/audience-intelligence', methods=['GET'])
def api_adtech_audience_intelligence():
    """API endpoint to get audience intelligence data"""
    try:
        audience_segments = [
            {
                "id": "crypto-enthusiasts",
                "name": "Crypto Enthusiasts",
                "size": 125000,
                "engagement_rate": 0.85,
                "conversion_rate": 0.12,
                "avg_value": 250.75,
                "demographics": {
                    "age_ranges": {"18-25": 0.15, "26-35": 0.45, "36-45": 0.30, "46+": 0.10},
                    "locations": {"US": 0.40, "EU": 0.35, "APAC": 0.25}
                }
            },
            {
                "id": "defi-users",
                "name": "DeFi Users",
                "size": 89000,
                "engagement_rate": 0.72,
                "conversion_rate": 0.18,
                "avg_value": 420.50,
                "demographics": {
                    "age_ranges": {"18-25": 0.20, "26-35": 0.50, "36-45": 0.25, "46+": 0.05},
                    "locations": {"US": 0.35, "EU": 0.40, "APAC": 0.25}
                }
            },
            {
                "id": "nft-collectors",
                "name": "NFT Collectors",
                "size": 67000,
                "engagement_rate": 0.89,
                "conversion_rate": 0.22,
                "avg_value": 180.25,
                "demographics": {
                    "age_ranges": {"18-25": 0.30, "26-35": 0.40, "36-45": 0.25, "46+": 0.05},
                    "locations": {"US": 0.45, "EU": 0.30, "APAC": 0.25}
                }
            }
        ]
        
        return jsonify({"segments": audience_segments, "total_reach": sum(s["size"] for s in audience_segments)})
        
    except Exception as e:
        logger.error(f"Error getting audience intelligence: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/adtech/dao-proposals', methods=['GET'])
def api_adtech_dao_proposals():
    """API endpoint to get DAO proposals related to advertising"""
    try:
        proposals = [
            {
                "id": 1,
                "title": "Increase Ad Revenue Share to Community",
                "description": "Proposal to increase the community revenue share from advertising from 15% to 25%",
                "proposer": "0x742d35Cc6634C0532925a3b8D0C0d4c4c9C9FC4A",
                "votes_for": 847,
                "votes_against": 123,
                "total_voting_power": 2500,
                "status": "active",
                "time_remaining": "2d 14h 32m",
                "created_at": datetime.now().isoformat()
            },
            {
                "id": 2,
                "title": "New Campaign Approval Process",
                "description": "Implement a decentralized approval process for new advertising campaigns",
                "proposer": "0x8ba1f109551bD432803012645Hac136c34c8c4c7",
                "votes_for": 523,
                "votes_against": 89,
                "total_voting_power": 2500,
                "status": "active",
                "time_remaining": "4d 8h 15m",
                "created_at": datetime.now().isoformat()
            }
        ]
        
        return jsonify({"proposals": proposals, "total": len(proposals)})
        
    except Exception as e:
        logger.error(f"Error getting DAO proposals: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/adtech/dao-treasury', methods=['GET'])
def api_adtech_dao_treasury():
    """API endpoint to get DAO treasury information"""
    try:
        treasury_data = {
            "total_assets": 2437892.50,
            "staked_tokens": {
                "amount": 1847293,
                "symbol": "SCX",
                "usd_value": 924646.50
            },
            "yield_data": {
                "apy": 12.7,
                "monthly_yield": 26847.32,
                "total_earned": 156782.45
            },
            "revenue_streams": [
                {
                    "source": "Advertising Revenue",
                    "amount": 45672.18,
                    "percentage": 42.5
                },
                {
                    "source": "Staking Rewards",
                    "amount": 34521.67,
                    "percentage": 32.1
                },
                {
                    "source": "DAO Operations",
                    "amount": 27389.45,
                    "percentage": 25.4
                }
            ],
            "last_updated": datetime.now().isoformat()
        }
        
        return jsonify(treasury_data)
        
    except Exception as e:
        logger.error(f"Error getting treasury data: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/adtech/live-metrics', methods=['GET'])
def api_adtech_live_metrics():
    """API endpoint to get real-time platform metrics"""
    try:
        import random
        
        metrics = {
            "campaign_roi": round(300 + random.random() * 100, 1),
            "active_campaigns": random.randint(40, 55),
            "dao_treasury": 2437892.50 + random.randint(-10000, 50000),
            "neural_score": round(75 + random.random() * 25, 1),
            "total_impressions": random.randint(8000000, 12000000),
            "avg_ctr": round(1.5 + random.random() * 2, 2),
            "conversion_rate": round(0.08 + random.random() * 0.15, 3),
            "network_utilization": round(random.random() * 100, 1),
            "timestamp": datetime.now().isoformat()
        }
        
        return jsonify(metrics)
        
    except Exception as e:
        logger.error(f"Error getting live metrics: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/adtech/activity-feed', methods=['GET'])
def api_adtech_activity_feed():
    """API endpoint to get live activity feed"""
    try:
        activities = [
            {
                "id": 1,
                "type": "campaign",
                "title": "New campaign launched: Neural Ad Alpha",
                "description": "High-performance AI-optimized campaign targeting crypto enthusiasts",
                "timestamp": datetime.now().isoformat(),
                "icon": "rocket",
                "priority": "high"
            },
            {
                "id": 2,
                "type": "governance",
                "title": "Proposal #47 reached quorum",
                "description": "Revenue sharing proposal has sufficient votes for execution",
                "timestamp": datetime.now().isoformat(),
                "icon": "vote-yea",
                "priority": "medium"
            },
            {
                "id": 3,
                "type": "treasury",
                "title": "Staking rewards distributed",
                "description": "$12,847 in rewards distributed to SCX stakers",
                "timestamp": datetime.now().isoformat(),
                "icon": "gift",
                "priority": "low"
            }
        ]
        
        return jsonify({"activities": activities, "count": len(activities)})
        
    except Exception as e:
        logger.error(f"Error getting activity feed: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/adtech/market-intelligence', methods=['GET'])
def api_adtech_market_intelligence():
    """API endpoint to get real-time market intelligence using Perplexity AI"""
    try:
        import requests
        import os
        
        # Check if Perplexity API key is available
        api_key = os.environ.get('PERPLEXITY_API_KEY')
        if not api_key:
            return jsonify({
                "error": "Perplexity API key not configured",
                "message": "Please provide PERPLEXITY_API_KEY to enable market intelligence"
            }), 400
        
        # Query for current advertising and blockchain market trends
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            "model": "llama-3.1-sonar-small-128k-online",
            "messages": [
                {
                    "role": "system",
                    "content": "You are a market intelligence analyst. Provide concise, data-driven insights about current advertising technology and blockchain/DAO trends. Focus on metrics, adoption rates, and market movements."
                },
                {
                    "role": "user",
                    "content": "What are the current trends in digital advertising technology, blockchain-based advertising platforms, and DAO governance in the advertising industry? Include any relevant market data or performance metrics."
                }
            ],
            "max_tokens": 500,
            "temperature": 0.2,
            "top_p": 0.9,
            "return_related_questions": False,
            "stream": False
        }
        
        response = requests.post(
            'https://api.perplexity.ai/chat/completions',
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            intelligence_content = data['choices'][0]['message']['content']
            citations = data.get('citations', [])
            
            return jsonify({
                "intelligence": intelligence_content,
                "citations": citations,
                "timestamp": datetime.now().isoformat(),
                "source": "Perplexity AI",
                "status": "success"
            })
        else:
            return jsonify({
                "error": f"Perplexity API error: {response.status_code}",
                "message": response.text
            }), response.status_code
            
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error in market intelligence: {e}")
        return jsonify({
            "error": "Network error",
            "message": "Unable to fetch market intelligence data"
        }), 503
    except Exception as e:
        logger.error(f"Error getting market intelligence: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/adtech/campaign-optimization', methods=['POST'])
def api_adtech_campaign_optimization():
    """API endpoint to get AI-powered campaign optimization suggestions"""
    try:
        import requests
        import os
        
        data = request.json
        if not data:
            return jsonify({"error": "No campaign data provided"}), 400
        
        campaign_data = data.get('campaign', {})
        if not campaign_data:
            return jsonify({"error": "Campaign data required"}), 400
        
        # Check if Perplexity API key is available
        api_key = os.environ.get('PERPLEXITY_API_KEY')
        if not api_key:
            return jsonify({
                "error": "AI optimization requires API configuration",
                "suggestions": [
                    "Increase budget allocation to high-performing segments",
                    "Optimize targeting based on conversion data",
                    "A/B test creative variations",
                    "Adjust bidding strategy for peak hours"
                ]
            })
        
        # Build optimization query
        campaign_summary = f"""
        Campaign: {campaign_data.get('name', 'Unnamed')}
        Current ROI: {campaign_data.get('roi', 0)}%
        CTR: {campaign_data.get('ctr', 0)}%
        Budget: ${campaign_data.get('budget', 0)}
        Target Audience: {campaign_data.get('target_audience', 'General')}
        Status: {campaign_data.get('status', 'Unknown')}
        """
        
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            "model": "llama-3.1-sonar-small-128k-online",
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert digital marketing strategist specializing in campaign optimization. Provide actionable, specific recommendations to improve campaign performance based on current metrics."
                },
                {
                    "role": "user",
                    "content": f"Analyze this advertising campaign and provide 3-5 specific optimization recommendations:\n\n{campaign_summary}\n\nFocus on actionable strategies to improve ROI, CTR, and overall performance."
                }
            ],
            "max_tokens": 400,
            "temperature": 0.3,
            "top_p": 0.9,
            "return_related_questions": False,
            "stream": False
        }
        
        response = requests.post(
            'https://api.perplexity.ai/chat/completions',
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            optimization_content = data['choices'][0]['message']['content']
            
            return jsonify({
                "optimizations": optimization_content,
                "timestamp": datetime.now().isoformat(),
                "source": "AI Analysis",
                "campaign_id": campaign_data.get('id'),
                "status": "success"
            })
        else:
            return jsonify({
                "error": f"AI service error: {response.status_code}",
                "suggestions": [
                    "Increase budget allocation to high-performing segments",
                    "Optimize targeting based on conversion data",
                    "A/B test creative variations",
                    "Adjust bidding strategy for peak hours"
                ]
            }), response.status_code
            
    except Exception as e:
        logger.error(f"Error in campaign optimization: {e}")
        return jsonify({
            "error": str(e),
            "suggestions": [
                "Review campaign performance metrics",
                "Analyze audience engagement patterns",
                "Test different creative approaches",
                "Optimize budget allocation"
            ]
        }), 500


@app.errorhandler(404)
def page_not_found(e):
    return render_template('base.html', title='404 - Page Not Found', error_message='The requested page was not found.'), 404


@app.errorhandler(500)
def internal_server_error(e):
    return render_template('base.html', title='500 - Server Error', error_message='An internal server error occurred.'), 500
