"""
ScrollExpanse Engine

This module implements the ScrollExpanse Engine that powers the dynamic
creation of ScrollApps and Nodes in the ScrollChain ecosystem.
"""
import os
import json
import logging
import random
from datetime import datetime
from typing import Dict, List, Any, Optional

# Import divine logic
from scrollmind.divine_logic import divine_logic

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ScrollExpanseEngine:
    """
    ScrollExpanse Engine
    
    Enables the dynamic creation of ScrollApps and Nodes in the 
    ScrollChain ecosystem, allowing users to spawn applications on demand.
    """
    
    # Constants
    NODE_TYPES = ["app", "service", "vault", "oracle", "terminal", "grid"]
    NODE_PREFIX = "SCX-NODE"
    
    def __init__(self):
        """Initialize the ScrollExpanse Engine"""
        self.nodes_dir = "nodes"
        self.node_map_file = os.path.join("vaults", "NodeMap.json")
        self.node_map = {}
        
        # Ensure directories exist
        os.makedirs(self.nodes_dir, exist_ok=True)
        os.makedirs("vaults", exist_ok=True)
        
        # Load node map
        self._load_node_map()
        
        logger.info("ScrollExpanse Engine initialized")
    
    def _load_node_map(self):
        """Load the node map from file"""
        if os.path.exists(self.node_map_file):
            try:
                with open(self.node_map_file, 'r') as f:
                    self.node_map = json.load(f)
                logger.info(f"Loaded node map with {len(self.node_map)} nodes")
            except Exception as e:
                logger.error(f"Error loading node map: {e}")
                self.node_map = {}
        else:
            logger.info("No node map file found, starting with empty map")
            self.node_map = {}
    
    def _save_node_map(self):
        """Save the node map to file"""
        try:
            with open(self.node_map_file, 'w') as f:
                json.dump(self.node_map, f, indent=2)
            logger.info(f"Saved node map with {len(self.node_map)} nodes")
        except Exception as e:
            logger.error(f"Error saving node map: {e}")
    
    def generate_node_id(self) -> str:
        """Generate a unique node ID"""
        # Count existing nodes and add 1
        count = len(self.node_map) + 1
        
        # Generate ID with padding
        node_id = f"{self.NODE_PREFIX}-{count:03d}"
        
        # Ensure uniqueness
        while node_id in self.node_map:
            count += 1
            node_id = f"{self.NODE_PREFIX}-{count:03d}"
        
        return node_id
    
    def create_node(self, 
                   app_name: str, 
                   node_id: Optional[str] = None, 
                   node_type: str = "app",
                   creator_tile: Optional[str] = None,
                   description: Optional[str] = None) -> Dict[str, Any]:
        """
        Create a new ScrollApp Node
        
        Args:
            app_name: Name of the app
            node_id: Optional node ID (will be generated if not provided)
            node_type: Type of node (app, service, vault, oracle, terminal, grid)
            creator_tile: Optional creator's ScrollTile ID
            description: Optional node description
            
        Returns:
            The newly created node info
        """
        # Validate app name
        if not app_name:
            return {"error": "App name is required"}
        
        # Validate node type
        if node_type not in self.NODE_TYPES:
            return {"error": f"Invalid node type. Must be one of: {', '.join(self.NODE_TYPES)}"}
        
        # Generate node ID if not provided
        if not node_id:
            node_id = self.generate_node_id()
        
        # Set creation timestamp
        timestamp = datetime.utcnow().isoformat()
        
        # Set default description if not provided
        if not description:
            description = f"A {node_type} node in the ScrollChain ecosystem"
        
        # Create node directory
        node_dir = os.path.join(self.nodes_dir, node_id)
        os.makedirs(node_dir, exist_ok=True)
        
        # Create node manifest
        manifest = {
            "id": node_id,
            "name": app_name,
            "type": node_type,
            "description": description,
            "creator": creator_tile,
            "creation_date": timestamp,
            "field_constant": divine_logic.FIELD_CONSTANT,
            "compression_stage": random.choice(divine_logic.COMPRESSION_STAGES),
            "harmony_weight": random.uniform(0.8, 1.2),
            "status": "active"
        }
        
        # Save manifest
        manifest_file = os.path.join(node_dir, "manifest.json")
        try:
            with open(manifest_file, 'w') as f:
                json.dump(manifest, f, indent=2)
            logger.info(f"Created node manifest: {manifest_file}")
        except Exception as e:
            logger.error(f"Error creating node manifest: {e}")
            return {"error": f"Error creating node manifest: {str(e)}"}
        
        # Create template index.py file based on node type
        template = self._generate_node_template(app_name, node_id, node_type)
        index_file = os.path.join(node_dir, "index.py")
        try:
            with open(index_file, 'w') as f:
                f.write(template)
            logger.info(f"Created node template: {index_file}")
        except Exception as e:
            logger.error(f"Error creating node template: {e}")
            return {"error": f"Error creating node template: {str(e)}"}
        
        # Add node to map
        self.node_map[node_id] = {
            "id": node_id,
            "name": app_name,
            "type": node_type,
            "path": f"/nodes/{node_id}",
            "creator": creator_tile,
            "created": timestamp
        }
        
        # Save node map
        self._save_node_map()
        
        logger.info(f"Created node {node_id}: {app_name}")
        
        return {
            "status": "success",
            "message": f"Stack {app_name} [{node_id}] created.",
            "node": self.node_map[node_id]
        }
    
    def _generate_node_template(self, app_name: str, node_id: str, node_type: str) -> str:
        """Generate a template file for a node based on its type"""
        # Base template header
        header = f"""'''
{app_name} Node [{node_id}]
Type: {node_type}
Created: {datetime.utcnow().isoformat()}
Field Constant: {divine_logic.FIELD_CONSTANT}

This is a ScrollExpanse node in the ScrollChain ecosystem.
'''
"""
        
        # Common imports
        imports = """
import os
import json
import logging
from datetime import datetime
from flask import Blueprint, render_template, jsonify, request

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
"""
        
        # Different templates based on node type
        if node_type == "app":
            template = f"""
# Create Blueprint
{app_name.lower().replace(' ', '_')}_bp = Blueprint('{app_name.lower().replace(' ', '_')}', __name__)

@{app_name.lower().replace(' ', '_')}_bp.route('/')
def index():
    '''Render the main page'''
    return render_template('{app_name.lower().replace(' ', '_')}.html', title="{app_name}")

@{app_name.lower().replace(' ', '_')}_bp.route('/api/data')
def get_data():
    '''API endpoint to get data'''
    return jsonify({{
        "name": "{app_name}",
        "node_id": "{node_id}",
        "type": "{node_type}",
        "field_constant": {divine_logic.FIELD_CONSTANT},
        "timestamp": datetime.utcnow().isoformat()
    }})

# Add routes to the application
def register_routes(app):
    app.register_blueprint({app_name.lower().replace(' ', '_')}_bp, url_prefix='/{app_name.lower().replace(' ', '_')}')
"""
        
        elif node_type == "service":
            template = f"""
class {app_name.replace(' ', '')}Service:
    '''
    {app_name} Service
    
    A service node in the ScrollChain ecosystem.
    '''
    
    def __init__(self):
        '''Initialize the service'''
        self.node_id = "{node_id}"
        self.name = "{app_name}"
        self.manifest_path = os.path.join("nodes", "{node_id}", "manifest.json")
        self.data = {{}}
        self._load_data()
        
        logger.info(f"{{self.name}} Service initialized")
    
    def _load_data(self):
        '''Load service data'''
        if os.path.exists(self.manifest_path):
            try:
                with open(self.manifest_path, 'r') as f:
                    self.data = json.load(f)
            except Exception as e:
                logger.error(f"Error loading manifest: {{e}}")
    
    def get_status(self):
        '''Get service status'''
        return {{
            "node_id": self.node_id,
            "name": self.name,
            "status": "active",
            "field_constant": {divine_logic.FIELD_CONSTANT},
            "timestamp": datetime.utcnow().isoformat()
        }}
    
    def process_request(self, data):
        '''Process a service request'''
        return {{
            "success": True,
            "message": f"{{self.name}} processed request",
            "node_id": self.node_id,
            "data": data,
            "timestamp": datetime.utcnow().isoformat()
        }}

# Create service instance
{app_name.lower().replace(' ', '_')}_service = {app_name.replace(' ', '')}Service()
"""
        
        elif node_type == "vault":
            template = f"""
class {app_name.replace(' ', '')}Vault:
    '''
    {app_name} Vault
    
    A vault node in the ScrollChain ecosystem.
    '''
    
    def __init__(self):
        '''Initialize the vault'''
        self.node_id = "{node_id}"
        self.name = "{app_name}"
        self.vault_path = os.path.join("nodes", "{node_id}", "vault_data.json")
        self.vault_data = {{
            "assets": {{}},
            "transactions": [],
            "created": datetime.utcnow().isoformat(),
            "field_constant": {divine_logic.FIELD_CONSTANT}
        }}
        self._load_vault()
        
        logger.info(f"{{self.name}} Vault initialized")
    
    def _load_vault(self):
        '''Load vault data'''
        if os.path.exists(self.vault_path):
            try:
                with open(self.vault_path, 'r') as f:
                    self.vault_data = json.load(f)
            except Exception as e:
                logger.error(f"Error loading vault data: {{e}}")
        else:
            self._save_vault()
    
    def _save_vault(self):
        '''Save vault data'''
        try:
            with open(self.vault_path, 'w') as f:
                json.dump(self.vault_data, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving vault data: {{e}}")
    
    def deposit(self, asset_id, amount, source):
        '''Deposit an asset'''
        timestamp = datetime.utcnow().isoformat()
        
        # Update asset
        if asset_id not in self.vault_data["assets"]:
            self.vault_data["assets"][asset_id] = {{
                "amount": 0,
                "last_update": timestamp
            }}
        
        self.vault_data["assets"][asset_id]["amount"] += amount
        self.vault_data["assets"][asset_id]["last_update"] = timestamp
        
        # Add transaction
        transaction = {{
            "type": "deposit",
            "asset_id": asset_id,
            "amount": amount,
            "source": source,
            "timestamp": timestamp
        }}
        
        self.vault_data["transactions"].append(transaction)
        
        # Save vault
        self._save_vault()
        
        return transaction
    
    def withdraw(self, asset_id, amount, destination):
        '''Withdraw an asset'''
        timestamp = datetime.utcnow().isoformat()
        
        # Check if asset exists and has sufficient balance
        if asset_id not in self.vault_data["assets"]:
            return {{"error": f"Asset {{asset_id}} not found"}}
        
        if self.vault_data["assets"][asset_id]["amount"] < amount:
            return {{"error": f"Insufficient balance for {{asset_id}}"}}
        
        # Update asset
        self.vault_data["assets"][asset_id]["amount"] -= amount
        self.vault_data["assets"][asset_id]["last_update"] = timestamp
        
        # Add transaction
        transaction = {{
            "type": "withdraw",
            "asset_id": asset_id,
            "amount": amount,
            "destination": destination,
            "timestamp": timestamp
        }}
        
        self.vault_data["transactions"].append(transaction)
        
        # Save vault
        self._save_vault()
        
        return transaction
    
    def get_balance(self, asset_id=None):
        '''Get vault balance'''
        if asset_id:
            if asset_id in self.vault_data["assets"]:
                return self.vault_data["assets"][asset_id]
            return {{"error": f"Asset {{asset_id}} not found"}}
        
        return self.vault_data["assets"]
    
    def get_transactions(self, limit=None):
        '''Get transaction history'''
        transactions = self.vault_data["transactions"]
        
        # Sort by timestamp, newest first
        transactions = sorted(transactions, key=lambda x: x["timestamp"], reverse=True)
        
        if limit:
            return transactions[:limit]
        return transactions

# Create vault instance
{app_name.lower().replace(' ', '_')}_vault = {app_name.replace(' ', '')}Vault()
"""
        
        else:
            # Generic template for other node types
            template = f"""
class {app_name.replace(' ', '')}Node:
    '''
    {app_name} Node
    
    A {node_type} node in the ScrollChain ecosystem.
    '''
    
    def __init__(self):
        '''Initialize the node'''
        self.node_id = "{node_id}"
        self.name = "{app_name}"
        self.type = "{node_type}"
        self.manifest_path = os.path.join("nodes", "{node_id}", "manifest.json")
        self.data_path = os.path.join("nodes", "{node_id}", "data.json")
        self.data = {{}}
        self._load_data()
        
        logger.info(f"{{self.name}} Node initialized")
    
    def _load_data(self):
        '''Load node data'''
        if os.path.exists(self.data_path):
            try:
                with open(self.data_path, 'r') as f:
                    self.data = json.load(f)
            except Exception as e:
                logger.error(f"Error loading data: {{e}}")
        else:
            self.data = {{
                "node_id": self.node_id,
                "name": self.name,
                "type": self.type,
                "created": datetime.utcnow().isoformat(),
                "field_constant": {divine_logic.FIELD_CONSTANT}
            }}
            self._save_data()
    
    def _save_data(self):
        '''Save node data'''
        try:
            with open(self.data_path, 'w') as f:
                json.dump(self.data, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving data: {{e}}")
    
    def get_info(self):
        '''Get node info'''
        return {{
            "node_id": self.node_id,
            "name": self.name,
            "type": self.type,
            "status": "active",
            "field_constant": {divine_logic.FIELD_CONSTANT},
            "timestamp": datetime.utcnow().isoformat()
        }}
    
    def execute(self, command, params=None):
        '''Execute a node command'''
        timestamp = datetime.utcnow().isoformat()
        
        if not params:
            params = {{}}
        
        result = {{
            "command": command,
            "params": params,
            "status": "executed",
            "timestamp": timestamp
        }}
        
        # Add result to data
        if "history" not in self.data:
            self.data["history"] = []
        
        self.data["history"].append(result)
        
        # Save data
        self._save_data()
        
        return result

# Create node instance
{app_name.lower().replace(' ', '_')}_node = {app_name.replace(' ', '')}Node()
"""
        
        return header + imports + template
    
    def list_nodes(self, node_type=None) -> Dict[str, Any]:
        """
        List all nodes, optionally filtered by type
        
        Args:
            node_type: Optional node type to filter by
            
        Returns:
            Dict of nodes
        """
        if node_type:
            filtered_nodes = {
                node_id: node for node_id, node in self.node_map.items()
                if node["type"] == node_type
            }
            return filtered_nodes
        
        return self.node_map
    
    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific node by ID
        
        Args:
            node_id: ID of the node
            
        Returns:
            Node info or None if not found
        """
        return self.node_map.get(node_id)
    
    def update_node_status(self, node_id: str, status: str) -> Dict[str, Any]:
        """
        Update a node's status
        
        Args:
            node_id: ID of the node
            status: New status (active, inactive, archived)
            
        Returns:
            Result of the update
        """
        if node_id not in self.node_map:
            return {"error": f"Node {node_id} not found"}
        
        # Update in node map
        self.node_map[node_id]["status"] = status
        self._save_node_map()
        
        # Update in manifest
        manifest_file = os.path.join(self.nodes_dir, node_id, "manifest.json")
        if os.path.exists(manifest_file):
            try:
                with open(manifest_file, 'r') as f:
                    manifest = json.load(f)
                
                manifest["status"] = status
                manifest["updated_date"] = datetime.utcnow().isoformat()
                
                with open(manifest_file, 'w') as f:
                    json.dump(manifest, f, indent=2)
            except Exception as e:
                logger.error(f"Error updating manifest: {e}")
                return {"error": f"Error updating manifest: {str(e)}"}
        
        logger.info(f"Updated node {node_id} status to {status}")
        
        return {
            "status": "success",
            "message": f"Node {node_id} status updated to {status}",
            "node": self.node_map[node_id]
        }
    
    def delete_node(self, node_id: str) -> Dict[str, Any]:
        """
        Delete a node
        
        Args:
            node_id: ID of the node
            
        Returns:
            Result of the deletion
        """
        if node_id not in self.node_map:
            return {"error": f"Node {node_id} not found"}
        
        # Archive in node map
        self.node_map[node_id]["status"] = "deleted"
        self.node_map[node_id]["deleted_date"] = datetime.utcnow().isoformat()
        self._save_node_map()
        
        logger.info(f"Deleted node {node_id}")
        
        return {
            "status": "success",
            "message": f"Node {node_id} deleted",
            "node_id": node_id
        }
    
    def suggest_node(self, concept: str, creator_tile: Optional[str] = None) -> Dict[str, Any]:
        """
        Suggest a node based on a concept
        
        Args:
            concept: The concept to base the node on
            creator_tile: Optional creator's ScrollTile ID
            
        Returns:
            Suggested node info
        """
        # Use divine logic to determine node type
        compression_stage = divine_logic.get_compression_stage(concept)
        
        # Map compression stage to node type
        if compression_stage == 1:
            node_type = "oracle"
        elif compression_stage == 3:
            node_type = "app"
        elif compression_stage == 4:
            node_type = "service"
        elif compression_stage == 8:
            node_type = "vault"
        else:
            node_type = random.choice(self.NODE_TYPES)
        
        # Generate app name
        app_name = f"{concept.title()}Node"
        
        # Generate node ID
        node_id = self.generate_node_id()
        
        # Generate description
        description = f"A {node_type} node based on the concept of {concept}, operating at compression stage {compression_stage}"
        
        # Create suggestion
        suggestion = {
            "id": node_id,
            "name": app_name,
            "type": node_type,
            "description": description,
            "creator": creator_tile,
            "compression_stage": compression_stage,
            "field_constant": divine_logic.FIELD_CONSTANT,
            "suggested_date": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Suggested node: {suggestion}")
        
        return {
            "status": "success",
            "message": f"Node suggestion generated: {app_name} [{node_id}]",
            "suggestion": suggestion
        }
    
    def execute_node_command(self, node_id: str, command: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute a command on a node
        
        Args:
            node_id: ID of the node
            command: Command to execute
            params: Optional parameters for the command
            
        Returns:
            Result of the command execution
        """
        if node_id not in self.node_map:
            return {"error": f"Node {node_id} not found"}
        
        # Check if node is active
        if self.node_map[node_id].get("status") != "active":
            return {"error": f"Node {node_id} is not active"}
        
        # Placeholder for actual command execution
        # In a real system, this would load the node module and execute the command
        
        result = {
            "node_id": node_id,
            "command": command,
            "params": params,
            "status": "executed",
            "timestamp": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Executed command on node {node_id}: {command}")
        
        return {
            "status": "success",
            "message": f"Command {command} executed on node {node_id}",
            "result": result
        }

# Create a singleton instance
scroll_expanse_engine = ScrollExpanseEngine()