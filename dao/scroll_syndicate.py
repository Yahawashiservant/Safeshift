import os
import json
import logging
import time
from datetime import datetime

logger = logging.getLogger(__name__)

class ScrollSyndicateDAO:
    """
    Scroll Syndicate DAO for ScrollChain - manages DAO governance, proposals, and treasury
    """
    
    def __init__(self):
        """Initialize the Scroll Syndicate DAO"""
        self.dao_file = os.path.join("dao", "scroll-syndicate.json")
        self.treasury_file = os.path.join("vaults", "SyndicateVault.json")
        
        # Initialize DAO data
        self.dao_data = self._load_dao_data()
        self.treasury_data = self._load_treasury_data()
        
        logger.info("Scroll Syndicate DAO initialized")
    
    def _load_dao_data(self):
        """Load DAO data from file"""
        if os.path.exists(self.dao_file):
            try:
                with open(self.dao_file, "r") as f:
                    dao_data = json.load(f)
                    logger.info("Loaded Scroll Syndicate DAO data")
                    return dao_data
            except Exception as e:
                logger.error(f"Error loading DAO data: {e}")
                return self._create_default_dao_data()
        else:
            return self._create_default_dao_data()
    
    def _create_default_dao_data(self):
        """Create default DAO data"""
        dao_data = {
            "name": "Scroll Syndicate",
            "type": "Quantum Commerce Cluster Council",
            "description": "Governance DAO for ScrollTile holders in the Quantum Commerce Cluster ecosystem",
            "creation_date": datetime.now().isoformat(),
            "tile_threshold": 1,
            "founder": "ScrollChain",
            "members": [],
            "proposals": {},
            "ritual_proposals": [
                {
                    "trigger": "result % 73468 === 0",
                    "action": "treasury_allocation",
                    "description": "Ritual alignment with harmonic field constant"
                },
                {
                    "trigger": "result == 233 * π",
                    "action": "service_expansion",
                    "description": "Fibonacci Spiral compression reached"
                },
                {
                    "trigger": "result == 73468 / 8",
                    "action": "parameter_change",
                    "description": "Divine compression sequence detected"
                }
            ],
            "vault_link": "/vaults/SyndicateVault.json",
            "earn_logic": "exec_count × service_rating ÷ 73468",
            "field_constant": 73468,
            "divine_alignment": True,
            "updated_date": datetime.now().isoformat()
        }
        
        os.makedirs(os.path.dirname(self.dao_file), exist_ok=True)
        with open(self.dao_file, "w") as f:
            json.dump(dao_data, f, indent=2)
            
        return dao_data
    
    def _save_dao_data(self):
        """Save DAO data to file"""
        self.dao_data["updated_date"] = datetime.now().isoformat()
        
        os.makedirs(os.path.dirname(self.dao_file), exist_ok=True)
        with open(self.dao_file, "w") as f:
            json.dump(self.dao_data, f, indent=2)
    
    def _load_treasury_data(self):
        """Load treasury data from file"""
        if os.path.exists(self.treasury_file):
            try:
                with open(self.treasury_file, "r") as f:
                    treasury_data = json.load(f)
                    logger.info("Loaded Syndicate Treasury data")
                    return treasury_data
            except Exception as e:
                logger.error(f"Error loading treasury data: {e}")
                return self._create_default_treasury_data()
        else:
            return self._create_default_treasury_data()
    
    def _create_default_treasury_data(self):
        """Create default treasury data"""
        treasury_data = {
            "name": "Scroll Syndicate Treasury",
            "balance": 10000,
            "token_balance": 100000,
            "assets": [],
            "transactions": [],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        os.makedirs(os.path.dirname(self.treasury_file), exist_ok=True)
        with open(self.treasury_file, "w") as f:
            json.dump(treasury_data, f, indent=2)
            
        return treasury_data
    
    def _save_treasury_data(self):
        """Save treasury data to file"""
        self.treasury_data["updated_at"] = datetime.now().isoformat()
        
        os.makedirs(os.path.dirname(self.treasury_file), exist_ok=True)
        with open(self.treasury_file, "w") as f:
            json.dump(self.treasury_data, f, indent=2)
    
    def get_dao_info(self):
        """Get DAO information"""
        # Return a copy to prevent accidental modification
        return {
            "name": self.dao_data["name"],
            "type": self.dao_data["type"],
            "description": self.dao_data["description"],
            "creation_date": self.dao_data["creation_date"],
            "tile_threshold": self.dao_data["tile_threshold"],
            "founder": self.dao_data["founder"],
            "members_count": len(self.dao_data["members"]),
            "proposals_count": len(self.dao_data["proposals"]),
            "treasury_balance": self.treasury_data["balance"],
            "token_balance": self.treasury_data["token_balance"],
            "field_constant": self.dao_data["field_constant"],
            "ritual_proposals": self.dao_data.get("ritual_proposals", [])
        }
    
    def get_all_proposals(self, status=None):
        """Get all proposals, optionally filtered by status"""
        if status:
            return {k: v for k, v in self.dao_data["proposals"].items() if v["status"] == status}
        else:
            return self.dao_data["proposals"]
    
    def get_proposal(self, proposal_id):
        """Get a specific proposal by ID"""
        return self.dao_data["proposals"].get(proposal_id)
    
    def create_proposal(self, proposal_type, title, description, creator_tile, parameters=None):
        """Create a new proposal"""
        # Generate a unique ID
        proposal_id = f"PROP-{len(self.dao_data['proposals']) + 1:03d}"
        
        # Create the proposal
        proposal = {
            "id": proposal_id,
            "type": proposal_type,
            "title": title,
            "description": description,
            "creator": creator_tile,
            "creation_date": datetime.now().isoformat(),
            "voting_end_date": datetime.fromtimestamp(time.time() + 7 * 24 * 60 * 60).isoformat(),  # 7 days from now
            "status": "active",
            "parameters": parameters or {},
            "votes": {
                "for": [],
                "against": [],
                "abstain": []
            },
            "vote_counts": {
                "for": 0,
                "against": 0,
                "abstain": 0
            },
            "executed": False,
            "execution_date": None,
            "result": None
        }
        
        # Add the proposal to the DAO
        self.dao_data["proposals"][proposal_id] = proposal
        
        # Save the DAO data
        self._save_dao_data()
        
        return proposal
    
    def vote_on_proposal(self, proposal_id, tile_id, vote):
        """Vote on a proposal"""
        # Check if the proposal exists
        proposal = self.get_proposal(proposal_id)
        if not proposal:
            return {"error": f"Proposal not found: {proposal_id}"}
        
        # Check if the proposal is active
        if proposal["status"] != "active":
            return {"error": f"Proposal is not active: {proposal_id}"}
        
        # Check if the tile has already voted
        for vote_type in proposal["votes"]:
            if tile_id in proposal["votes"][vote_type]:
                return {"error": f"Tile has already voted: {tile_id}"}
        
        # Add the vote
        if vote in proposal["votes"]:
            proposal["votes"][vote].append(tile_id)
            proposal["vote_counts"][vote] += 1
        else:
            return {"error": f"Invalid vote type: {vote}"}
        
        # Check if the proposal has reached a decision
        self._check_proposal_decision(proposal)
        
        # Save the DAO data
        self._save_dao_data()
        
        return {"success": True, "proposal_id": proposal_id, "tile_id": tile_id, "vote": vote}
    
    def _check_proposal_decision(self, proposal):
        """Check if a proposal has reached a decision"""
        # Simple majority voting for now
        total_votes = sum(proposal["vote_counts"].values())
        
        # Need at least 3 votes to make a decision
        if total_votes < 3:
            return
        
        # If "for" votes are more than "against" votes and at least 51% of total votes
        if proposal["vote_counts"]["for"] > proposal["vote_counts"]["against"] and \
           proposal["vote_counts"]["for"] / total_votes > 0.5:
            proposal["status"] = "passed"
        
        # If "against" votes are at least 51% of total votes
        elif proposal["vote_counts"]["against"] / total_votes > 0.5:
            proposal["status"] = "rejected"
    
    def execute_proposal(self, proposal_id):
        """Execute a passed proposal"""
        # Check if the proposal exists
        proposal = self.get_proposal(proposal_id)
        if not proposal:
            return {"error": f"Proposal not found: {proposal_id}"}
        
        # Check if the proposal has passed
        if proposal["status"] != "passed":
            return {"error": f"Proposal has not passed: {proposal_id}"}
        
        # Check if the proposal has already been executed
        if proposal["executed"]:
            return {"error": f"Proposal has already been executed: {proposal_id}"}
        
        # Execute the proposal based on its type
        result = None
        
        if proposal["type"] == "treasury_allocation":
            # Allocate funds from the treasury
            if "amount" in proposal["parameters"]:
                amount = float(proposal["parameters"]["amount"])
                if amount <= self.treasury_data["balance"]:
                    self.treasury_data["balance"] -= amount
                    
                    # Record the transaction
                    transaction = {
                        "type": "allocation",
                        "amount": amount,
                        "proposal_id": proposal_id,
                        "description": proposal["description"],
                        "timestamp": datetime.now().isoformat()
                    }
                    
                    self.treasury_data["transactions"].append(transaction)
                    self._save_treasury_data()
                    
                    result = {"allocated": amount}
                else:
                    return {"error": f"Insufficient treasury balance for allocation: {amount}"}
            else:
                return {"error": "Allocation amount not specified in proposal parameters"}
        
        elif proposal["type"] == "service_expansion":
            # Record the service expansion
            result = {"expanded": proposal["parameters"].get("service_name", "Unknown Service")}
        
        elif proposal["type"] == "parameter_change":
            # Change a DAO parameter
            if "parameter" in proposal["parameters"] and "value" in proposal["parameters"]:
                parameter = proposal["parameters"]["parameter"]
                value = proposal["parameters"]["value"]
                
                if parameter in self.dao_data:
                    self.dao_data[parameter] = value
                    self._save_dao_data()
                    
                    result = {"parameter": parameter, "value": value}
                else:
                    return {"error": f"Invalid DAO parameter: {parameter}"}
            else:
                return {"error": "Parameter name and value not specified in proposal parameters"}
        
        else:
            # Generic execution for other proposal types
            result = {"executed": True}
        
        # Mark the proposal as executed
        proposal["executed"] = True
        proposal["execution_date"] = datetime.now().isoformat()
        proposal["result"] = result
        proposal["status"] = "executed"
        
        # Save the DAO data
        self._save_dao_data()
        
        return {"success": True, "proposal_id": proposal_id, "result": result}
    
    def add_member(self, tile_id):
        """Add a member to the DAO"""
        if tile_id in self.dao_data["members"]:
            return {"error": f"Tile is already a member: {tile_id}"}
        
        self.dao_data["members"].append(tile_id)
        self._save_dao_data()
        
        return {"success": True, "tile_id": tile_id}
    
    def mint_phoenix_tile(self):
        """Mint the Phoenix Tile"""
        # Import here to avoid circular imports
        from commerce_clusters.qcc_engine import qcc_engine
        
        # Create the Phoenix Tile
        phoenix_tile = qcc_engine.mint_scroll_tile(
            name="Phoenix Protocol Tile",
            owner="Scroll Syndicate DAO",
            realm="phoenix",
            tile_type="protocol",
            attributes={
                "dao": True,
                "governance": True,
                "voting_power": 20,
                "yield_boost": 2.0,
                "phoenix_protocol": True
            },
            image_uri="/static/images/tiles/phoenix.png"
        )
        
        # Add the Phoenix Tile as a DAO member
        self.add_member(phoenix_tile["id"])
        
        return phoenix_tile
    
    def create_ritual_proposal(self, trigger_type, trigger_value, title=None, description=None, parameters=None):
        """Create a proposal triggered by a ritual"""
        # Find matching ritual trigger
        ritual_trigger = None
        for trigger in self.dao_data.get("ritual_proposals", []):
            if trigger.get("trigger") == trigger_type:
                ritual_trigger = trigger
                break
        
        if not ritual_trigger:
            return {"error": f"No ritual trigger found for: {trigger_type}"}
        
        # Create a title if not provided
        if not title:
            title = f"Ritual Proposal: {ritual_trigger.get('description', 'Divine Ritual')}"
        
        # Create a description if not provided
        if not description:
            description = f"Automatically generated from ritual. Trigger: {trigger_type}, Value: {trigger_value}"
        
        # Create default parameters if not provided
        if not parameters:
            parameters = {
                "trigger_type": trigger_type,
                "trigger_value": trigger_value,
                "ritual_date": datetime.now().isoformat()
            }
        
        # Create the proposal
        proposal = self.create_proposal(
            proposal_type=ritual_trigger.get("action", "ritual"),
            title=title,
            description=description,
            creator_tile="SCX-RITUAL-SYSTEM",
            parameters=parameters
        )
        
        # Add ritual trigger info to the proposal
        proposal["trigger_description"] = ritual_trigger.get("description")
        self._save_dao_data()
        
        return proposal


# Create the DAO instance
scroll_syndicate_dao = ScrollSyndicateDAO()