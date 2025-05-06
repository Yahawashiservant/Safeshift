"""
ScrollChain Scroll Syndicate DAO Governance System

This module implements the DAO governance for the Scroll Syndicate, 
enabling ScrollTile holders to participate in the governance process
and make decisions about the ScrollChain ecosystem.
"""
import os
import json
import uuid
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Union

# Import divine logic for harmonics
try:
    from scrollmind.divine_logic import divine_logic
except ImportError:
    divine_logic = None

# Import QCC engine for tile interaction
try:
    from commerce_clusters.qcc_engine import qcc_engine
except ImportError:
    qcc_engine = None

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ScrollSyndicateDAO:
    """
    Scroll Syndicate DAO Governance System
    
    Enables governance for ScrollTile holders, allowing them to:
    - Submit and vote on proposals
    - Control treasury funds
    - Manage the Quantum Commerce Cluster ecosystem
    - Mint new tiles and approve offerings
    """
    
    # Constants
    FIELD_CONSTANT = 73468
    PROPOSAL_TYPES = [
        "new_offering",
        "bot_behavior",
        "service_expansion",
        "treasury_allocation",
        "tile_minting",
        "parameter_change",
        "divine_alignment"
    ]
    
    # Voting thresholds
    VOTING_THRESHOLDS = {
        "new_offering": 0.5,        # 50% approval needed
        "bot_behavior": 0.6,        # 60% approval needed
        "service_expansion": 0.5,   # 50% approval needed
        "treasury_allocation": 0.7, # 70% approval needed
        "tile_minting": 0.8,        # 80% approval needed
        "parameter_change": 0.6,    # 60% approval needed
        "divine_alignment": 0.9     # 90% approval needed
    }
    
    def __init__(self):
        """Initialize the Scroll Syndicate DAO"""
        self.dao_dir = "dao"
        self.vaults_dir = "vaults"
        self.dao_file = os.path.join(self.dao_dir, "scroll-syndicate.json")
        self.treasury_file = os.path.join(self.vaults_dir, "SyndicateVault.json")
        
        self.dao_data = {}
        self.treasury_data = {}
        self.proposals = {}
        self.votes = {}
        self.members = []
        
        # Ensure directories exist
        os.makedirs(self.dao_dir, exist_ok=True)
        os.makedirs(self.vaults_dir, exist_ok=True)
        
        # Initialize DAO if it doesn't exist
        self._load_dao()
        if not self.dao_data:
            self._initialize_dao()
        
        # Load treasury
        self._load_treasury()
        if not self.treasury_data:
            self._initialize_treasury()
        
        logger.info("Scroll Syndicate DAO initialized")
    
    def _load_dao(self):
        """Load DAO data from file"""
        if os.path.exists(self.dao_file):
            try:
                with open(self.dao_file, 'r') as f:
                    self.dao_data = json.load(f)
                logger.info(f"Loaded Scroll Syndicate DAO data")
                
                # Extract members and proposals for easy access
                self.members = self.dao_data.get("members", [])
                self.proposals = self.dao_data.get("proposals", {})
            except Exception as e:
                logger.error(f"Error loading DAO data: {e}")
                self.dao_data = {}
    
    def _save_dao(self):
        """Save DAO data to file"""
        # Update members and proposals in dao_data
        self.dao_data["members"] = self.members
        self.dao_data["proposals"] = self.proposals
        
        try:
            with open(self.dao_file, 'w') as f:
                json.dump(self.dao_data, f, indent=2)
            logger.info(f"Saved Scroll Syndicate DAO data")
        except Exception as e:
            logger.error(f"Error saving DAO data: {e}")
    
    def _initialize_dao(self):
        """Initialize a new DAO"""
        creation_date = datetime.utcnow().isoformat()
        
        # Default founder member tile
        founder_tile = "SCX-SYN-001"
        
        self.dao_data = {
            "name": "Scroll Syndicate",
            "type": "Quantum Commerce Cluster Council",
            "description": "Governance DAO for ScrollTile holders in the Quantum Commerce Cluster ecosystem",
            "creation_date": creation_date,
            "tile_threshold": 1,  # Minimum tiles needed to be a member
            "founder": "Yahwashiservant",
            "members": [founder_tile],
            "proposals": {},
            "vault_link": "/vaults/SyndicateVault.json",
            "earn_logic": "exec_count × service_rating ÷ 73468",
            "field_constant": self.FIELD_CONSTANT,
            "divine_alignment": True,
            "updated_date": creation_date
        }
        
        # Initialize members list
        self.members = [founder_tile]
        
        self._save_dao()
        logger.info("Initialized new Scroll Syndicate DAO")
    
    def _load_treasury(self):
        """Load treasury data from file"""
        if os.path.exists(self.treasury_file):
            try:
                with open(self.treasury_file, 'r') as f:
                    self.treasury_data = json.load(f)
                logger.info(f"Loaded Syndicate Treasury data")
            except Exception as e:
                logger.error(f"Error loading treasury data: {e}")
                self.treasury_data = {}
    
    def _save_treasury(self):
        """Save treasury data to file"""
        try:
            with open(self.treasury_file, 'w') as f:
                json.dump(self.treasury_data, f, indent=2)
            logger.info(f"Saved Syndicate Treasury data")
        except Exception as e:
            logger.error(f"Error saving treasury data: {e}")
    
    def _initialize_treasury(self):
        """Initialize a new treasury"""
        creation_date = datetime.utcnow().isoformat()
        
        self.treasury_data = {
            "name": "Syndicate Treasury Vault",
            "vault_id": "SYN-VAULT-001",
            "creation_date": creation_date,
            "balance": 0.0,
            "currency": "USD",
            "transactions": [],
            "allocations": {},
            "earnings_formula": "(bot_execution_count × harmonic_weight) / 73468",
            "field_constant": self.FIELD_CONSTANT,
            "updated_date": creation_date
        }
        
        self._save_treasury()
        logger.info("Initialized new Syndicate Treasury")
    
    def create_proposal(self, proposal_type, title, description, creator_tile, parameters=None):
        """
        Create a new proposal in the DAO
        
        Args:
            proposal_type: Type of proposal (see PROPOSAL_TYPES)
            title: Title of the proposal
            description: Description of the proposal
            creator_tile: Tile ID of the proposal creator
            parameters: Additional parameters for the proposal
            
        Returns:
            The newly created proposal
        """
        # Validate proposal type
        if proposal_type not in self.PROPOSAL_TYPES:
            logger.error(f"Invalid proposal type: {proposal_type}")
            return {"error": f"Invalid proposal type. Must be one of: {', '.join(self.PROPOSAL_TYPES)}"}
        
        # Validate creator is a member
        if creator_tile not in self.members:
            logger.error(f"Proposal creator is not a DAO member: {creator_tile}")
            return {"error": "Only DAO members can create proposals"}
        
        # Generate proposal ID
        proposal_id = f"PROP-{str(uuid.uuid4())[:8]}"
        
        # Set creation timestamp
        timestamp = datetime.utcnow().isoformat()
        
        # Calculate voting period
        voting_period_days = 7  # Default 7 day voting period
        voting_end_date = (datetime.utcnow() + timedelta(days=voting_period_days)).isoformat()
        
        # Set default parameters if none provided
        if parameters is None:
            parameters = {}
        
        # Create the proposal
        proposal = {
            "id": proposal_id,
            "type": proposal_type,
            "title": title,
            "description": description,
            "creator": creator_tile,
            "creation_date": timestamp,
            "voting_end_date": voting_end_date,
            "status": "active",
            "parameters": parameters,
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
        
        # Add to proposals
        self.proposals[proposal_id] = proposal
        
        # Save DAO data
        self._save_dao()
        
        logger.info(f"Created proposal {proposal_id}: {title}")
        
        return proposal
    
    def vote_on_proposal(self, proposal_id, tile_id, vote):
        """
        Vote on a proposal
        
        Args:
            proposal_id: ID of the proposal
            tile_id: Tile ID of the voter
            vote: Vote ("for", "against", or "abstain")
            
        Returns:
            Result of the voting action
        """
        # Validate proposal exists
        if proposal_id not in self.proposals:
            logger.error(f"Proposal not found: {proposal_id}")
            return {"error": "Proposal not found"}
        
        # Get the proposal
        proposal = self.proposals[proposal_id]
        
        # Validate proposal is active
        if proposal["status"] != "active":
            logger.error(f"Cannot vote on inactive proposal: {proposal_id}")
            return {"error": f"Proposal is not active (status: {proposal['status']})"}
        
        # Validate voting period hasn't ended
        now = datetime.utcnow().isoformat()
        if now > proposal["voting_end_date"]:
            logger.error(f"Voting period has ended for proposal: {proposal_id}")
            return {"error": "Voting period has ended"}
        
        # Validate voter is a member
        if tile_id not in self.members:
            logger.error(f"Voter is not a DAO member: {tile_id}")
            return {"error": "Only DAO members can vote on proposals"}
        
        # Validate vote
        if vote not in ["for", "against", "abstain"]:
            logger.error(f"Invalid vote: {vote}")
            return {"error": "Invalid vote. Must be 'for', 'against', or 'abstain'"}
        
        # Check if already voted and remove previous vote if so
        for vote_type in ["for", "against", "abstain"]:
            if tile_id in proposal["votes"][vote_type]:
                proposal["votes"][vote_type].remove(tile_id)
                proposal["vote_counts"][vote_type] -= 1
        
        # Add new vote
        proposal["votes"][vote].append(tile_id)
        proposal["vote_counts"][vote] += 1
        
        # Save DAO data
        self._save_dao()
        
        logger.info(f"Recorded vote '{vote}' from {tile_id} on proposal {proposal_id}")
        
        # Check if this vote finalizes the proposal
        self._check_proposal_finalization(proposal_id)
        
        return {
            "success": True,
            "message": f"Vote recorded: {vote}",
            "proposal_id": proposal_id,
            "current_votes": proposal["vote_counts"]
        }
    
    def _check_proposal_finalization(self, proposal_id):
        """Check if a proposal should be finalized based on votes"""
        # Get the proposal
        proposal = self.proposals[proposal_id]
        
        # If not active, no need to check
        if proposal["status"] != "active":
            return
        
        # Check if voting period has ended
        now = datetime.utcnow().isoformat()
        voting_ended = now > proposal["voting_end_date"]
        
        # Check if all members have voted
        total_votes = sum(proposal["vote_counts"].values())
        all_voted = total_votes >= len(self.members)
        
        # Check if proposal has reached decision threshold
        threshold = self.VOTING_THRESHOLDS.get(proposal["type"], 0.5)
        for_votes = proposal["vote_counts"]["for"]
        against_votes = proposal["vote_counts"]["against"]
        
        # If no votes cast, cannot determine outcome
        if for_votes + against_votes == 0:
            return
        
        for_percentage = for_votes / (for_votes + against_votes)
        threshold_reached = for_percentage >= threshold
        
        # Determine if we should finalize
        if voting_ended or all_voted:
            # Determine result
            if threshold_reached:
                result = "approved"
            else:
                result = "rejected"
            
            # Update proposal
            proposal["status"] = "completed"
            proposal["result"] = result
            
            # If approved, execute the proposal
            if result == "approved":
                self._execute_proposal(proposal_id)
            
            # Save DAO data
            self._save_dao()
            
            logger.info(f"Finalized proposal {proposal_id} with result: {result}")
    
    def _execute_proposal(self, proposal_id):
        """Execute an approved proposal"""
        # Get the proposal
        proposal = self.proposals[proposal_id]
        
        # Set execution timestamp
        timestamp = datetime.utcnow().isoformat()
        
        # Execute based on proposal type
        proposal_type = proposal["type"]
        parameters = proposal["parameters"]
        
        execution_result = None
        
        if proposal_type == "new_offering":
            # Create a new offering
            if qcc_engine:
                cluster_id = parameters.get("cluster_id")
                name = parameters.get("name")
                offering_type = parameters.get("offering_type")
                description = parameters.get("description")
                pricing = parameters.get("pricing", {})
                features = parameters.get("features", [])
                
                if cluster_id and name and offering_type and description:
                    offering = qcc_engine.create_offering(
                        cluster_id=cluster_id,
                        name=name,
                        offering_type=offering_type,
                        description=description,
                        pricing=pricing,
                        features=features
                    )
                    
                    execution_result = {
                        "success": offering is not None,
                        "offering_id": offering["id"] if offering else None
                    }
                else:
                    execution_result = {
                        "success": False,
                        "error": "Missing required parameters for offering creation"
                    }
            else:
                execution_result = {
                    "success": False,
                    "error": "QCC Engine not available"
                }
        
        elif proposal_type == "tile_minting":
            # Mint a new tile
            if qcc_engine:
                name = parameters.get("name")
                owner = parameters.get("owner")
                realm = parameters.get("realm")
                tile_type = parameters.get("tile_type", "standard")
                attributes = parameters.get("attributes", {})
                image_uri = parameters.get("image_uri")
                
                if name and owner and realm:
                    tile = qcc_engine.mint_scroll_tile(
                        name=name,
                        owner=owner,
                        realm=realm,
                        tile_type=tile_type,
                        attributes=attributes,
                        image_uri=image_uri
                    )
                    
                    # Add tile owner as member if not already
                    if owner not in self.members:
                        self.members.append(owner)
                    
                    execution_result = {
                        "success": tile is not None,
                        "tile_id": tile["id"] if tile else None
                    }
                else:
                    execution_result = {
                        "success": False,
                        "error": "Missing required parameters for tile minting"
                    }
            else:
                execution_result = {
                    "success": False,
                    "error": "QCC Engine not available"
                }
        
        elif proposal_type == "treasury_allocation":
            # Allocate treasury funds
            amount = parameters.get("amount")
            recipient = parameters.get("recipient")
            purpose = parameters.get("purpose")
            
            if amount and recipient and purpose:
                allocation_result = self._allocate_treasury_funds(amount, recipient, purpose)
                execution_result = allocation_result
            else:
                execution_result = {
                    "success": False,
                    "error": "Missing required parameters for treasury allocation"
                }
        
        elif proposal_type == "parameter_change":
            # Change DAO parameters
            param_name = parameters.get("param_name")
            param_value = parameters.get("param_value")
            
            if param_name and param_value is not None:
                # Update the parameter
                self.dao_data[param_name] = param_value
                execution_result = {
                    "success": True,
                    "param_name": param_name,
                    "param_value": param_value
                }
            else:
                execution_result = {
                    "success": False,
                    "error": "Missing required parameters for parameter change"
                }
        
        # Update proposal with execution result
        proposal["executed"] = True
        proposal["execution_date"] = timestamp
        proposal["execution_result"] = execution_result
        
        # Save DAO data
        self._save_dao()
        
        logger.info(f"Executed proposal {proposal_id} with result: {execution_result}")
        
        return execution_result
    
    def _allocate_treasury_funds(self, amount, recipient, purpose):
        """Allocate funds from the treasury"""
        # Load latest treasury data
        self._load_treasury()
        
        # Check if enough funds
        if amount > self.treasury_data["balance"]:
            return {
                "success": False,
                "error": f"Insufficient funds. Requested: {amount}, Available: {self.treasury_data['balance']}"
            }
        
        # Set transaction timestamp
        timestamp = datetime.utcnow().isoformat()
        
        # Create transaction
        transaction = {
            "id": f"TX-{str(uuid.uuid4())[:8]}",
            "type": "allocation",
            "amount": amount,
            "recipient": recipient,
            "purpose": purpose,
            "date": timestamp
        }
        
        # Add to transactions
        self.treasury_data["transactions"].append(transaction)
        
        # Deduct from balance
        self.treasury_data["balance"] -= amount
        
        # Add to allocations
        allocation_id = f"ALLOC-{str(uuid.uuid4())[:8]}"
        
        if "allocations" not in self.treasury_data:
            self.treasury_data["allocations"] = {}
        
        self.treasury_data["allocations"][allocation_id] = {
            "id": allocation_id,
            "amount": amount,
            "recipient": recipient,
            "purpose": purpose,
            "date": timestamp,
            "transaction_id": transaction["id"]
        }
        
        # Update treasury
        self.treasury_data["updated_date"] = timestamp
        self._save_treasury()
        
        logger.info(f"Allocated {amount} to {recipient} for {purpose}")
        
        return {
            "success": True,
            "allocation_id": allocation_id,
            "transaction_id": transaction["id"],
            "new_balance": self.treasury_data["balance"]
        }
    
    def add_treasury_funds(self, amount, source, note=None):
        """Add funds to the treasury"""
        # Load latest treasury data
        self._load_treasury()
        
        # Set transaction timestamp
        timestamp = datetime.utcnow().isoformat()
        
        # Create transaction
        transaction = {
            "id": f"TX-{str(uuid.uuid4())[:8]}",
            "type": "deposit",
            "amount": amount,
            "source": source,
            "note": note,
            "date": timestamp
        }
        
        # Add to transactions
        self.treasury_data["transactions"].append(transaction)
        
        # Add to balance
        self.treasury_data["balance"] += amount
        
        # Update treasury
        self.treasury_data["updated_date"] = timestamp
        self._save_treasury()
        
        logger.info(f"Added {amount} to treasury from {source}")
        
        return {
            "success": True,
            "transaction_id": transaction["id"],
            "new_balance": self.treasury_data["balance"]
        }
    
    def add_member(self, tile_id):
        """Add a member to the DAO"""
        # Check if already a member
        if tile_id in self.members:
            return {
                "success": False,
                "error": f"Tile {tile_id} is already a member"
            }
        
        # Validate tile exists if QCC engine is available
        if qcc_engine:
            tile = qcc_engine.get_tile(tile_id)
            if not tile:
                return {
                    "success": False,
                    "error": f"Tile {tile_id} does not exist"
                }
        
        # Add to members
        self.members.append(tile_id)
        
        # Save DAO data
        self._save_dao()
        
        logger.info(f"Added member {tile_id} to DAO")
        
        return {
            "success": True,
            "tile_id": tile_id,
            "total_members": len(self.members)
        }
    
    def remove_member(self, tile_id):
        """Remove a member from the DAO"""
        # Check if a member
        if tile_id not in self.members:
            return {
                "success": False,
                "error": f"Tile {tile_id} is not a member"
            }
        
        # Check if the founder
        if tile_id == self.dao_data.get("founder_tile"):
            return {
                "success": False,
                "error": "Cannot remove the founder tile"
            }
        
        # Remove from members
        self.members.remove(tile_id)
        
        # Save DAO data
        self._save_dao()
        
        logger.info(f"Removed member {tile_id} from DAO")
        
        return {
            "success": True,
            "tile_id": tile_id,
            "total_members": len(self.members)
        }
    
    def get_dao_info(self):
        """Get information about the DAO"""
        return self.dao_data
    
    def get_treasury_info(self):
        """Get information about the treasury"""
        self._load_treasury()  # Ensure latest data
        return self.treasury_data
    
    def get_proposal(self, proposal_id):
        """Get a specific proposal"""
        return self.proposals.get(proposal_id)
    
    def get_all_proposals(self, status=None):
        """Get all proposals, optionally filtered by status"""
        if status:
            return {pid: p for pid, p in self.proposals.items() if p["status"] == status}
        return self.proposals
    
    def get_members(self):
        """Get all DAO members"""
        return self.members
    
    def get_treasury_balance(self):
        """Get the current treasury balance"""
        self._load_treasury()  # Ensure latest data
        return self.treasury_data.get("balance", 0.0)
    
    def get_transaction_history(self, limit=None):
        """Get treasury transaction history"""
        self._load_treasury()  # Ensure latest data
        transactions = self.treasury_data.get("transactions", [])
        
        # Sort by date, newest first
        transactions = sorted(transactions, key=lambda x: x["date"], reverse=True)
        
        if limit:
            return transactions[:limit]
        return transactions
    
    def get_allocations(self):
        """Get all treasury allocations"""
        self._load_treasury()  # Ensure latest data
        return self.treasury_data.get("allocations", {})
    
    def create_scroll_commerce_proposal(self):
        """Create the first proposal for launching ScrollCommerce interface"""
        # Define the proposal
        proposal_type = "service_expansion"
        title = "Launch ScrollCommerce Frontend Interface"
        description = (
            "Proposal to launch the user-facing ScrollCommerce interface for "
            "the Quantum Commerce Cluster ecosystem. This will allow users to "
            "browse available offerings, interact with commerce clusters, and "
            "mint new tiles."
        )
        parameters = {
            "interface_path": "/commerce",
            "features": [
                "Offering marketplace",
                "Tile minting interface",
                "Cluster management dashboard",
                "Bot squad configuration",
                "Revenue tracking"
            ],
            "deployment_target": "vercel",
            "estimated_launch": (datetime.utcnow() + timedelta(days=7)).isoformat()
        }
        
        # If no founder tile in members, add default
        if not self.members:
            self.members = ["SCX-SYN-001"]
            self._save_dao()
        
        # Create the proposal
        proposal = self.create_proposal(
            proposal_type=proposal_type,
            title=title,
            description=description,
            creator_tile=self.members[0],  # Use first member as creator
            parameters=parameters
        )
        
        logger.info(f"Created ScrollCommerce proposal: {proposal['id']}")
        
        return proposal
    
    def mint_phoenix_tile(self):
        """Mint the Phoenix Tile - the crown jewel of the system"""
        if not qcc_engine:
            return {
                "success": False,
                "error": "QCC Engine not available for minting"
            }
        
        # Define Phoenix Tile attributes
        attributes = {
            "Function": "Phoenix Protocol Anchor",
            "Assigned Bots": ["BuilderBot", "TreasuryBot", "SyndicateBot", "VaultBot", "OracleBot"],
            "Compression Signature": str(self.FIELD_CONSTANT),
            "Phase Layer": "1-3-4-8-∞",
            "Earn Logic": "(bot_execution_count × harmonic_weight) / 73468",
            "Divine Resonance": "Ascended",
            "Governance": "Autonomous",
            "Scroll Language": "Phoenix Recursion"
        }
        
        # Mint the Phoenix Tile
        phoenix_tile = qcc_engine.mint_scroll_tile(
            name="Scroll Phoenix: Transcendence Cluster",
            owner="Yahwashiservant",
            realm="phoenix",
            tile_type="phoenix",
            attributes=attributes,
            image_uri="https://scrollchain-infinity.vercel.app/public/img/phoenix_tile.png"
        )
        
        # Update to fixed ID for the Phoenix Tile
        phoenix_id = "SCX-PHX-001"
        phoenix_tile["id"] = phoenix_id
        
        # Get the cluster for this tile
        phoenix_cluster = None
        for cluster_id, cluster in qcc_engine.clusters.items():
            if cluster["tile_id"] == phoenix_tile["id"]:
                phoenix_cluster = cluster
                break
        
        # If cluster found, enhance it
        if phoenix_cluster:
            phoenix_cluster["harmony_weight"] = 2.0  # Maximum harmony
            phoenix_cluster["status"] = "transcendent"
            
            # Add all possible bots
            for bot_name in qcc_engine.BOT_ROLES:
                if bot_name not in phoenix_cluster["bot_squad"]:
                    bot_role = qcc_engine.BOT_ROLES[bot_name]
                    phoenix_cluster["bot_squad"][bot_name] = {
                        "role": bot_name,
                        "description": bot_role["description"],
                        "capabilities": bot_role["capabilities"],
                        "efficiency": 1.0,  # Maximum efficiency
                        "autonomy_level": 1.0,  # Maximum autonomy
                        "compression_stage": bot_role["compression_stage"],
                        "status": "active",
                        "last_execution": None
                    }
            
            # Save QCC data
            qcc_engine._save_clusters()
        
        # Add Phoenix Tile to DAO if not already a member
        if phoenix_id not in self.members:
            self.members.append(phoenix_id)
            self._save_dao()
        
        logger.info(f"Minted Phoenix Tile: {phoenix_id}")
        
        return {
            "success": True,
            "tile_id": phoenix_id,
            "name": phoenix_tile["name"],
            "cluster": phoenix_cluster["id"] if phoenix_cluster else None
        }

# Create a singleton instance
scroll_syndicate_dao = ScrollSyndicateDAO()