"""
ScrollChain Reputation-Backed Autonomous Capital Grid (Layer 45)
Implements reputation-weighted capital allocation, NFT-gated access, and DAO integration
"""
import os
import json
import logging
import random
import uuid
import math
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CapitalGridService:
    """Layer 45: Reputation-Backed Autonomous Capital Grid Service"""
    
    def __init__(self):
        """Initialize the capital grid service"""
        self.grid_dir = os.path.join("grid")
        self.vaults_dir = os.path.join("vaults")
        self.config = {}
        self.reputation_index = {}
        self.flow_config = {}
        self.nft_registry = {}
        self.dao_weights = {}
        
        # Ensure directory structure exists
        self._ensure_directories()
        
        # Load configuration files
        self._load_config()
        self._load_reputation_index()
        self._load_flow_config()
        self._load_nft_registry()
        self._load_dao_weights()
        
        logger.info("Reputation-Backed Autonomous Capital Grid initialized.")
    
    def _ensure_directories(self):
        """Ensure required directories exist"""
        os.makedirs(self.grid_dir, exist_ok=True)
        os.makedirs(self.vaults_dir, exist_ok=True)
        os.makedirs(os.path.join(self.vaults_dir, "dao"), exist_ok=True)
        os.makedirs(os.path.join(self.vaults_dir, "proposals"), exist_ok=True)
        os.makedirs(os.path.join(self.vaults_dir, "realm-nft"), exist_ok=True)
        
        # Create subdirectories for each realm
        for realm in ["realm-solar", "realm-construction", "realm-finance", 
                     "realm-health", "realm-mint", "realm-core"]:
            os.makedirs(os.path.join(self.vaults_dir, realm), exist_ok=True)
    
    def _load_config(self):
        """Load grid configuration or create if it doesn't exist"""
        config_file = os.path.join(self.grid_dir, "config.json")
        
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    self.config = json.load(f)
                logger.info("Loaded capital grid configuration")
            except Exception as e:
                logger.error(f"Error loading capital grid configuration: {str(e)}")
                self._create_default_config()
        else:
            self._create_default_config()
    
    def _create_default_config(self):
        """Create default grid configuration"""
        self.config = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "reputation_weights": {
                "transaction_history": 0.25,
                "nft_holdings": 0.20,
                "dao_participation": 0.30,
                "community_contribution": 0.15,
                "age_of_account": 0.10
            },
            "nft_tiers": {
                "pioneer": {
                    "weight": 1.5,
                    "access_level": "full",
                    "yield_multiplier": 1.5
                },
                "contributor": {
                    "weight": 1.25,
                    "access_level": "high",
                    "yield_multiplier": 1.25
                },
                "member": {
                    "weight": 1.0,
                    "access_level": "standard",
                    "yield_multiplier": 1.0
                },
                "observer": {
                    "weight": 0.75,
                    "access_level": "limited",
                    "yield_multiplier": 0.75
                },
                "none": {
                    "weight": 0.5,
                    "access_level": "basic",
                    "yield_multiplier": 0.5
                }
            },
            "capital_thresholds": {
                "tier_1": 10000,
                "tier_2": 50000,
                "tier_3": 100000,
                "tier_4": 500000,
                "tier_5": 1000000
            },
            "flow_settings": {
                "min_reputation_score": 20,
                "min_flow_amount": 100,
                "max_flow_amount": 1000000,
                "approval_threshold": 0.6,
                "emergency_threshold": 0.8
            }
        }
        
        # Save config
        config_file = os.path.join(self.grid_dir, "config.json")
        try:
            with open(config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            logger.info("Created default capital grid configuration")
        except Exception as e:
            logger.error(f"Error saving default configuration: {str(e)}")
    
    def _load_reputation_index(self):
        """Load reputation index or create if it doesn't exist"""
        reputation_file = os.path.join(self.grid_dir, "reputation_index.json")
        
        if os.path.exists(reputation_file):
            try:
                with open(reputation_file, 'r') as f:
                    self.reputation_index = json.load(f)
                logger.info(f"Loaded reputation index with {len(self.reputation_index.get('entities', {}))} entities")
            except Exception as e:
                logger.error(f"Error loading reputation index: {str(e)}")
                self._create_default_reputation_index()
        else:
            self._create_default_reputation_index()
    
    def _create_default_reputation_index(self):
        """Create default reputation index"""
        self.reputation_index = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "entities": {
                "entity1": {
                    "name": "Solar Innovations Corp",
                    "type": "corporate",
                    "created_at": datetime.utcnow().isoformat(),
                    "reputation_score": 85,
                    "nft_tier": "pioneer",
                    "realm_access": ["realm-solar", "realm-construction", "realm-core"],
                    "voting_weight": 1.5,
                    "components": {
                        "transaction_history": 90,
                        "nft_holdings": 85,
                        "dao_participation": 80,
                        "community_contribution": 85,
                        "age_of_account": 90
                    }
                },
                "entity2": {
                    "name": "GreenBuild Partners",
                    "type": "partner",
                    "created_at": datetime.utcnow().isoformat(),
                    "reputation_score": 75,
                    "nft_tier": "contributor",
                    "realm_access": ["realm-construction", "realm-solar"],
                    "voting_weight": 1.25,
                    "components": {
                        "transaction_history": 70,
                        "nft_holdings": 75,
                        "dao_participation": 80,
                        "community_contribution": 70,
                        "age_of_account": 75
                    }
                },
                "entity3": {
                    "name": "HealthTech Solutions",
                    "type": "corporate",
                    "created_at": datetime.utcnow().isoformat(),
                    "reputation_score": 65,
                    "nft_tier": "member",
                    "realm_access": ["realm-health", "realm-core"],
                    "voting_weight": 1.0,
                    "components": {
                        "transaction_history": 60,
                        "nft_holdings": 65,
                        "dao_participation": 70,
                        "community_contribution": 65,
                        "age_of_account": 60
                    }
                },
                "entity4": {
                    "name": "Finance Innovations",
                    "type": "partner",
                    "created_at": datetime.utcnow().isoformat(),
                    "reputation_score": 55,
                    "nft_tier": "member",
                    "realm_access": ["realm-finance", "realm-core"],
                    "voting_weight": 1.0,
                    "components": {
                        "transaction_history": 60,
                        "nft_holdings": 50,
                        "dao_participation": 60,
                        "community_contribution": 45,
                        "age_of_account": 65
                    }
                },
                "entity5": {
                    "name": "NFT Creators Guild",
                    "type": "community",
                    "created_at": datetime.utcnow().isoformat(),
                    "reputation_score": 60,
                    "nft_tier": "contributor",
                    "realm_access": ["realm-mint", "realm-core"],
                    "voting_weight": 1.25,
                    "components": {
                        "transaction_history": 55,
                        "nft_holdings": 95,
                        "dao_participation": 60,
                        "community_contribution": 80,
                        "age_of_account": 45
                    }
                }
            }
        }
        
        # Save reputation index
        reputation_file = os.path.join(self.grid_dir, "reputation_index.json")
        try:
            with open(reputation_file, 'w') as f:
                json.dump(self.reputation_index, f, indent=2)
            logger.info("Created default reputation index")
        except Exception as e:
            logger.error(f"Error saving default reputation index: {str(e)}")
    
    def _load_flow_config(self):
        """Load flow configuration or create if it doesn't exist"""
        flow_file = os.path.join(self.grid_dir, "flow_config.json")
        
        if os.path.exists(flow_file):
            try:
                with open(flow_file, 'r') as f:
                    self.flow_config = json.load(f)
                logger.info(f"Loaded flow configuration with {len(self.flow_config.get('flows', {}))} flows")
            except Exception as e:
                logger.error(f"Error loading flow configuration: {str(e)}")
                self._create_default_flow_config()
        else:
            self._create_default_flow_config()
    
    def _create_default_flow_config(self):
        """Create default flow configuration"""
        self.flow_config = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "flows": {},
            "templates": {
                "standard": {
                    "approval_threshold": 0.6,
                    "execution_delay": 24,  # hours
                    "minimum_votes": 3,
                    "vote_duration": 72     # hours
                },
                "expedited": {
                    "approval_threshold": 0.75,
                    "execution_delay": 4,   # hours
                    "minimum_votes": 2,
                    "vote_duration": 24     # hours
                },
                "emergency": {
                    "approval_threshold": 0.8,
                    "execution_delay": 1,   # hour
                    "minimum_votes": 2,
                    "vote_duration": 12     # hours
                }
            },
            "statistics": {
                "total_flows": 0,
                "completed_flows": 0,
                "pending_flows": 0,
                "rejected_flows": 0,
                "total_capital": 0,
                "average_approval_time": 0
            }
        }
        
        # Save flow config
        flow_file = os.path.join(self.grid_dir, "flow_config.json")
        try:
            with open(flow_file, 'w') as f:
                json.dump(self.flow_config, f, indent=2)
            logger.info("Created default flow configuration")
        except Exception as e:
            logger.error(f"Error saving default flow configuration: {str(e)}")
    
    def _load_nft_registry(self):
        """Load NFT registry or create if it doesn't exist"""
        registry_file = os.path.join(self.vaults_dir, "realm-nft", "nft_registry.json")
        
        if os.path.exists(registry_file):
            try:
                with open(registry_file, 'r') as f:
                    self.nft_registry = json.load(f)
                logger.info(f"Loaded NFT registry with {len(self.nft_registry.get('nfts', {}))} NFTs")
            except Exception as e:
                logger.error(f"Error loading NFT registry: {str(e)}")
                self._create_default_nft_registry()
        else:
            self._create_default_nft_registry()
    
    def _create_default_nft_registry(self):
        """Create default NFT registry"""
        self.nft_registry = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "nfts": {
                "solarvault-token-001": {
                    "id": "solarvault-token-001",
                    "name": "SolarVault Token",
                    "realm": "realm-solar",
                    "purpose": "Represents verified lead vault",
                    "cid": "QmSolarNFT123456789",
                    "created_at": datetime.utcnow().isoformat(),
                    "metadata_path": "vaults/realm-nft/solarvault_token.json"
                },
                "roofingcred-nft-001": {
                    "id": "roofingcred-nft-001",
                    "name": "RoofingCred NFT",
                    "realm": "realm-construction",
                    "purpose": "Reputation NFT for lead + claim",
                    "cid": "QmRoof123456789",
                    "created_at": datetime.utcnow().isoformat(),
                    "metadata_path": "vaults/realm-nft/roofingcred_nft.json"
                },
                "scrollmint-pioneer-001": {
                    "id": "scrollmint-pioneer-001",
                    "name": "ScrollMint Pioneer",
                    "realm": "realm-mint",
                    "purpose": "Early asset tokenization access",
                    "cid": "QmMint123456789",
                    "created_at": datetime.utcnow().isoformat(),
                    "metadata_path": "vaults/realm-nft/scrollmint_pioneer.json"
                },
                "reputationbond-x-001": {
                    "id": "reputationbond-x-001",
                    "name": "ReputationBond X",
                    "realm": "realm-core",
                    "purpose": "Weighted vault-backed reputation pass",
                    "cid": "QmRepX123456789",
                    "created_at": datetime.utcnow().isoformat(),
                    "metadata_path": "vaults/realm-nft/reputationbond_x.json"
                }
            },
            "metadata": {
                "base_ipfs_uri": "ipfs://Qm",
                "base_ens_uri": "scrollchain.grid.eth",
                "token_standard": "ERC-721",
                "collection_name": "ScrollChain Reputation NFTs"
            }
        }
        
        # Save NFT registry
        registry_file = os.path.join(self.vaults_dir, "realm-nft", "nft_registry.json")
        try:
            with open(registry_file, 'w') as f:
                json.dump(self.nft_registry, f, indent=2)
            logger.info("Created default NFT registry")
        except Exception as e:
            logger.error(f"Error saving default NFT registry: {str(e)}")
    
    def _load_dao_weights(self):
        """Load DAO weights or create if it doesn't exist"""
        weights_file = os.path.join(self.vaults_dir, "dao", "dao_weights.json")
        
        if os.path.exists(weights_file):
            try:
                with open(weights_file, 'r') as f:
                    self.dao_weights = json.load(f)
                logger.info(f"Loaded DAO weights with {len(self.dao_weights.get('entities', {}))} entities")
            except Exception as e:
                logger.error(f"Error loading DAO weights: {str(e)}")
                self._create_default_dao_weights()
        else:
            self._create_default_dao_weights()
    
    def _create_default_dao_weights(self):
        """Create default DAO weights"""
        self.dao_weights = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "weighting_factors": {
                "reputation_score": 0.4,
                "nft_tier": 0.3,
                "scrolldao_record": 0.3
            },
            "entities": {
                "entity1": {
                    "reputation_score": 85,
                    "nft_tier": "pioneer",
                    "scrolldao_record": {
                        "proposals_created": 12,
                        "votes_cast": 47,
                        "approved_votes": 39,
                        "rejected_votes": 8,
                        "participation_rate": 0.89,
                        "first_activity": "2024-12-01T12:00:00Z",
                        "last_activity": "2025-05-05T14:30:00Z"
                    },
                    "voting_power": 87.5
                },
                "entity2": {
                    "reputation_score": 70,
                    "nft_tier": "contributor",
                    "scrolldao_record": {
                        "proposals_created": 5,
                        "votes_cast": 31,
                        "approved_votes": 28,
                        "rejected_votes": 3,
                        "participation_rate": 0.75,
                        "first_activity": "2025-01-05T09:15:00Z",
                        "last_activity": "2025-05-04T11:20:00Z"
                    },
                    "voting_power": 68.5
                },
                "entity3": {
                    "reputation_score": 55,
                    "nft_tier": "member",
                    "scrolldao_record": {
                        "proposals_created": 2,
                        "votes_cast": 22,
                        "approved_votes": 17,
                        "rejected_votes": 5,
                        "participation_rate": 0.65,
                        "first_activity": "2025-02-10T16:45:00Z",
                        "last_activity": "2025-05-01T10:10:00Z"
                    },
                    "voting_power": 51.0
                },
                "entity4": {
                    "reputation_score": 40,
                    "nft_tier": "observer",
                    "scrolldao_record": {
                        "proposals_created": 0,
                        "votes_cast": 15,
                        "approved_votes": 11,
                        "rejected_votes": 4,
                        "participation_rate": 0.50,
                        "first_activity": "2025-03-03T08:20:00Z",
                        "last_activity": "2025-04-28T15:35:00Z"
                    },
                    "voting_power": 35.0
                },
                "entity5": {
                    "reputation_score": 25,
                    "nft_tier": "none",
                    "scrolldao_record": {
                        "proposals_created": 0,
                        "votes_cast": 8,
                        "approved_votes": 6,
                        "rejected_votes": 2,
                        "participation_rate": 0.35,
                        "first_activity": "2025-04-01T14:50:00Z",
                        "last_activity": "2025-04-25T09:05:00Z"
                    },
                    "voting_power": 21.5
                }
            },
            "proposals": {
                "prop-001": {
                    "id": "prop-001",
                    "title": "Solar Vertical Expansion",
                    "description": "Expand the solar vertical with new lead generation capabilities and advanced AI matching.",
                    "creator": "entity1",
                    "created_at": "2025-05-01T10:00:00Z",
                    "status": "approved",
                    "votes": {
                        "entity1": {"vote": "approve", "weight": 87.5, "timestamp": "2025-05-01T10:05:00Z"},
                        "entity2": {"vote": "approve", "weight": 68.5, "timestamp": "2025-05-01T11:30:00Z"},
                        "entity3": {"vote": "approve", "weight": 51.0, "timestamp": "2025-05-01T13:45:00Z"},
                        "entity4": {"vote": "reject", "weight": 35.0, "timestamp": "2025-05-01T14:20:00Z"},
                        "entity5": {"vote": "approve", "weight": 21.5, "timestamp": "2025-05-01T15:10:00Z"}
                    },
                    "total_votes": 263.5,
                    "approved_votes": 228.5,
                    "approval_ratio": 0.867
                }
            },
            "votes": {}
        }
        
        # Save DAO weights
        weights_file = os.path.join(self.vaults_dir, "dao", "dao_weights.json")
        try:
            with open(weights_file, 'w') as f:
                json.dump(self.dao_weights, f, indent=2)
            logger.info("Created default DAO weights")
        except Exception as e:
            logger.error(f"Error saving default DAO weights: {str(e)}")
    
    def _save_config(self):
        """Save grid configuration"""
        config_file = os.path.join(self.grid_dir, "config.json")
        try:
            self.config["updated_at"] = datetime.utcnow().isoformat()
            with open(config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            logger.debug("Grid configuration saved")
        except Exception as e:
            logger.error(f"Error saving grid configuration: {str(e)}")
    
    def _save_reputation_index(self):
        """Save reputation index"""
        reputation_file = os.path.join(self.grid_dir, "reputation_index.json")
        try:
            self.reputation_index["updated_at"] = datetime.utcnow().isoformat()
            with open(reputation_file, 'w') as f:
                json.dump(self.reputation_index, f, indent=2)
            logger.debug("Reputation index saved")
        except Exception as e:
            logger.error(f"Error saving reputation index: {str(e)}")
    
    def _save_flow_config(self):
        """Save flow configuration"""
        flow_file = os.path.join(self.grid_dir, "flow_config.json")
        try:
            self.flow_config["updated_at"] = datetime.utcnow().isoformat()
            with open(flow_file, 'w') as f:
                json.dump(self.flow_config, f, indent=2)
            logger.debug("Flow configuration saved")
        except Exception as e:
            logger.error(f"Error saving flow configuration: {str(e)}")
    
    def _save_nft_registry(self):
        """Save NFT registry"""
        registry_file = os.path.join(self.vaults_dir, "realm-nft", "nft_registry.json")
        try:
            self.nft_registry["updated_at"] = datetime.utcnow().isoformat()
            with open(registry_file, 'w') as f:
                json.dump(self.nft_registry, f, indent=2)
            logger.debug("NFT registry saved")
        except Exception as e:
            logger.error(f"Error saving NFT registry: {str(e)}")
    
    def _save_dao_weights(self):
        """Save DAO weights"""
        weights_file = os.path.join(self.vaults_dir, "dao", "dao_weights.json")
        try:
            self.dao_weights["updated_at"] = datetime.utcnow().isoformat()
            with open(weights_file, 'w') as f:
                json.dump(self.dao_weights, f, indent=2)
            logger.debug("DAO weights saved")
        except Exception as e:
            logger.error(f"Error saving DAO weights: {str(e)}")
    
    def calculate_reputation(self, entity_id, activity_data=None):
        """Calculate reputation score for an entity based on various factors"""
        if not self.reputation_index or "entities" not in self.reputation_index:
            logger.error("Reputation index not initialized")
            return None
        
        # Check if entity exists
        if entity_id not in self.reputation_index["entities"]:
            logger.warning(f"Entity {entity_id} not found in reputation index")
            return None
        
        entity = self.reputation_index["entities"][entity_id]
        
        # If activity data is provided, update the components with new data
        if activity_data:
            components = entity.get("components", {})
            
            # Update transaction history
            if "transaction_count" in activity_data:
                tx_count = activity_data["transaction_count"]
                # Simple logic: more transactions = higher score (max 100)
                components["transaction_history"] = min(100, components.get("transaction_history", 50) + (tx_count / 10))
            
            # Update NFT holdings
            if "nft_holdings" in activity_data:
                nft_count = activity_data["nft_holdings"]
                # Simple logic: more NFTs = higher score (max 100)
                components["nft_holdings"] = min(100, 50 + (nft_count * 10))
            
            # Update DAO participation
            if "dao_votes" in activity_data:
                vote_count = activity_data["dao_votes"]
                # Simple logic: more votes = higher score (max 100)
                components["dao_participation"] = min(100, components.get("dao_participation", 50) + (vote_count * 5))
            
            # Update community contribution
            if "contributions" in activity_data:
                contribution_count = activity_data["contributions"]
                # Simple logic: more contributions = higher score (max 100)
                components["community_contribution"] = min(100, components.get("community_contribution", 50) + (contribution_count * 8))
            
            # Update age of account if days_active is provided
            if "days_active" in activity_data:
                days_active = activity_data["days_active"]
                # Simple logic: older account = higher score (max 100)
                # 1 year (365 days) or more = 100 points
                components["age_of_account"] = min(100, (days_active / 365) * 100)
            
            # Save updated components
            entity["components"] = components
        
        # Calculate weighted score based on components and weights
        weights = self.config.get("reputation_weights", {})
        components = entity.get("components", {})
        
        weighted_score = 0
        total_weight = 0
        
        for factor, weight in weights.items():
            if factor in components:
                weighted_score += components[factor] * weight
                total_weight += weight
        
        # Normalize score if weights don't sum to 1
        if total_weight > 0 and total_weight != 1:
            weighted_score = weighted_score / total_weight
        
        # Round to nearest integer
        reputation_score = round(weighted_score)
        
        # Update entity reputation score
        entity["reputation_score"] = reputation_score
        
        # Determine NFT tier based on reputation score
        nft_tiers = self.config.get("nft_tiers", {})
        current_tier = entity.get("nft_tier", "none")
        
        # Simple tier assignment based on reputation score
        if reputation_score >= 80:
            new_tier = "pioneer"
        elif reputation_score >= 70:
            new_tier = "contributor"
        elif reputation_score >= 50:
            new_tier = "member"
        elif reputation_score >= 30:
            new_tier = "observer"
        else:
            new_tier = "none"
        
        # Only update if tier has changed
        if new_tier != current_tier:
            entity["nft_tier"] = new_tier
            
            # Calculate new voting weight based on NFT tier
            if new_tier in nft_tiers:
                entity["voting_weight"] = nft_tiers[new_tier].get("weight", 1.0)
        
        # Save updated reputation index
        self._save_reputation_index()
        
        return reputation_score
    
    def get_reputation(self, entity_id):
        """Get current reputation for an entity"""
        if not self.reputation_index or "entities" not in self.reputation_index:
            logger.error("Reputation index not initialized")
            return None
        
        # Check if entity exists
        if entity_id not in self.reputation_index["entities"]:
            logger.warning(f"Entity {entity_id} not found in reputation index")
            return None
        
        entity = self.reputation_index["entities"][entity_id]
        
        return {
            "entity_id": entity_id,
            "name": entity.get("name", "Unknown"),
            "type": entity.get("type", "Unknown"),
            "reputation_score": entity.get("reputation_score", 0),
            "nft_tier": entity.get("nft_tier", "none"),
            "voting_weight": entity.get("voting_weight", 1.0),
            "components": entity.get("components", {}),
            "realm_access": entity.get("realm_access", [])
        }
    
    def create_nft(self, name, realm, purpose, attributes=None, cid=None):
        """Create a new reputation-backed NFT"""
        if attributes is None:
            attributes = {}
        
        now = datetime.utcnow().isoformat()
        nft_id = f"{name.lower().replace(' ', '-')}-{uuid.uuid4().hex[:8]}"
        
        # Generate CID if not provided
        if not cid:
            cid = f"Qm{uuid.uuid4().hex[:44]}"
        
        # Create NFT entry
        nft = {
            "id": nft_id,
            "name": name,
            "realm": realm,
            "purpose": purpose,
            "cid": cid,
            "created_at": now,
            "metadata_path": f"vaults/realm-nft/{nft_id.lower()}.json"
        }
        
        # Add custom attributes
        for key, value in attributes.items():
            nft[key] = value
        
        # Add to NFT registry
        if "nfts" not in self.nft_registry:
            self.nft_registry["nfts"] = {}
        
        self.nft_registry["nfts"][nft_id] = nft
        self.nft_registry["updated_at"] = now
        
        # Save NFT registry
        self._save_nft_registry()
        
        # Create NFT metadata file
        metadata_file = os.path.join(self.vaults_dir, "realm-nft", f"{nft_id.lower()}.json")
        
        # Generate extended metadata
        nft_metadata = {
            "id": nft_id,
            "name": name,
            "realm": realm,
            "purpose": purpose,
            "description": attributes.get("description", f"{name} - {purpose}"),
            "created_at": now,
            "cid": cid,
            "image": attributes.get("image", ""),
            "attributes": attributes,
            "ipfs_uri": f"ipfs://{cid}",
            "ens_uri": f"{self.nft_registry.get('metadata', {}).get('base_ens_uri', 'scrollchain.eth')}/{realm}/{nft_id}",
            "token_standard": self.nft_registry.get("metadata", {}).get("token_standard", "ERC-721"),
            "collection_name": self.nft_registry.get("metadata", {}).get("collection_name", "ScrollChain NFTs")
        }
        
        try:
            with open(metadata_file, 'w') as f:
                json.dump(nft_metadata, f, indent=2)
            logger.info(f"Created NFT: {nft_id}")
        except Exception as e:
            logger.error(f"Error saving NFT metadata: {str(e)}")
        
        return nft
    
    def setup_capital_flow(self, source_id, target_id, amount, flow_type, metadata=None):
        """Set up a capital flow between entities based on reputation"""
        if not self.flow_config:
            logger.error("Flow configuration not initialized")
            return None
        
        if metadata is None:
            metadata = {}
        
        now = datetime.utcnow()
        flow_id = f"flow-{uuid.uuid4().hex[:8]}"
        
        # Validate source and target entities
        source_entity = self.reputation_index.get("entities", {}).get(source_id)
        target_entity = self.reputation_index.get("entities", {}).get(target_id)
        
        if not source_entity:
            logger.error(f"Source entity {source_id} not found")
            return None
        
        if not target_entity:
            logger.error(f"Target entity {target_id} not found")
            return None
        
        # Check minimum reputation requirement
        min_reputation = self.config.get("flow_settings", {}).get("min_reputation_score", 20)
        if source_entity.get("reputation_score", 0) < min_reputation:
            logger.error(f"Source entity {source_id} does not meet minimum reputation requirement")
            return None
        
        # Check flow amount limits
        min_amount = self.config.get("flow_settings", {}).get("min_flow_amount", 100)
        max_amount = self.config.get("flow_settings", {}).get("max_flow_amount", 1000000)
        
        if amount < min_amount:
            logger.error(f"Flow amount {amount} is below minimum {min_amount}")
            return None
        
        if amount > max_amount:
            logger.error(f"Flow amount {amount} exceeds maximum {max_amount}")
            return None
        
        # Determine flow template
        template_name = flow_type if flow_type in self.flow_config.get("templates", {}) else "standard"
        template = self.flow_config.get("templates", {}).get(template_name, {})
        
        # Create flow object
        flow = {
            "id": flow_id,
            "source_id": source_id,
            "target_id": target_id,
            "amount": amount,
            "flow_type": flow_type,
            "created_at": now.isoformat(),
            "status": "pending",
            "metadata": metadata,
            "approval_threshold": template.get("approval_threshold", 0.6),
            "minimum_votes": template.get("minimum_votes", 3),
            "vote_end_time": (now + timedelta(hours=template.get("vote_duration", 72))).isoformat(),
            "execution_time": (now + timedelta(hours=template.get("vote_duration", 72) + template.get("execution_delay", 24))).isoformat(),
            "votes": {},
            "vote_summary": {
                "total_votes": 0,
                "approve_votes": 0,
                "reject_votes": 0,
                "abstain_votes": 0,
                "weighted_approve": 0,
                "weighted_reject": 0,
                "weighted_abstain": 0
            }
        }
        
        # Add to flow configuration
        if "flows" not in self.flow_config:
            self.flow_config["flows"] = {}
        
        self.flow_config["flows"][flow_id] = flow
        
        # Update statistics
        if "statistics" not in self.flow_config:
            self.flow_config["statistics"] = {
                "total_flows": 0,
                "completed_flows": 0,
                "pending_flows": 0,
                "rejected_flows": 0,
                "total_capital": 0,
                "average_approval_time": 0
            }
        
        self.flow_config["statistics"]["total_flows"] += 1
        self.flow_config["statistics"]["pending_flows"] += 1
        self.flow_config["statistics"]["total_capital"] += amount
        
        # Save flow configuration
        self._save_flow_config()
        
        logger.info(f"Created capital flow: {flow_id} from {source_id} to {target_id} for {amount}")
        
        return flow
    
    def process_dao_vote(self, flow_id, voter_id, vote, weight=None):
        """Process a DAO vote for a capital flow"""
        if not self.flow_config or "flows" not in self.flow_config:
            logger.error("Flow configuration not initialized")
            return None
        
        # Check if flow exists
        if flow_id not in self.flow_config["flows"]:
            logger.error(f"Flow {flow_id} not found")
            return None
        
        flow = self.flow_config["flows"][flow_id]
        
        # Check if voting period has ended
        now = datetime.utcnow()
        vote_end_time = datetime.fromisoformat(flow["vote_end_time"])
        
        if now > vote_end_time:
            logger.error(f"Voting period for flow {flow_id} has ended")
            return None
        
        # Check if voter has already voted
        if voter_id in flow["votes"]:
            logger.error(f"Entity {voter_id} has already voted on flow {flow_id}")
            return None
        
        # Get voter entity
        voter_entity = self.reputation_index.get("entities", {}).get(voter_id)
        if not voter_entity:
            logger.error(f"Voter entity {voter_id} not found")
            return None
        
        # Determine voting weight
        if weight is None:
            # Use entity's voting weight
            weight = voter_entity.get("voting_weight", 1.0)
            
            # Look for additional weights in DAO weights
            dao_entity = self.dao_weights.get("entities", {}).get(voter_id)
            if dao_entity:
                weight = dao_entity.get("voting_power", weight)
        
        # Record vote
        vote_record = {
            "voter_id": voter_id,
            "vote": vote,
            "weight": weight,
            "timestamp": now.isoformat()
        }
        
        flow["votes"][voter_id] = vote_record
        
        # Update vote summary
        summary = flow["vote_summary"]
        summary["total_votes"] += 1
        
        if vote == "approve":
            summary["approve_votes"] += 1
            summary["weighted_approve"] += weight
        elif vote == "reject":
            summary["reject_votes"] += 1
            summary["weighted_reject"] += weight
        elif vote == "abstain":
            summary["abstain_votes"] += 1
            summary["weighted_abstain"] += weight
        
        # Check if flow can be automatically approved or rejected
        total_weight = summary["weighted_approve"] + summary["weighted_reject"] + summary["weighted_abstain"]
        
        if summary["total_votes"] >= flow["minimum_votes"]:
            # Check approval ratio
            if summary["weighted_approve"] / total_weight >= flow["approval_threshold"]:
                flow["status"] = "approved"
                flow["approved_at"] = now.isoformat()
                
                # Update statistics
                self.flow_config["statistics"]["pending_flows"] -= 1
                self.flow_config["statistics"]["completed_flows"] += 1
                
                # Calculate average approval time
                approval_time = (now - datetime.fromisoformat(flow["created_at"])).total_seconds() / 3600  # hours
                current_avg = self.flow_config["statistics"].get("average_approval_time", 0)
                completed_flows = self.flow_config["statistics"].get("completed_flows", 1)
                
                # Weighted average calculation
                self.flow_config["statistics"]["average_approval_time"] = (
                    (current_avg * (completed_flows - 1) + approval_time) / completed_flows
                )
            
            # Check rejection threshold (if more than 50% rejected)
            elif summary["weighted_reject"] / total_weight > 0.5:
                flow["status"] = "rejected"
                flow["rejected_at"] = now.isoformat()
                
                # Update statistics
                self.flow_config["statistics"]["pending_flows"] -= 1
                self.flow_config["statistics"]["rejected_flows"] += 1
        
        # Save flow configuration
        self._save_flow_config()
        
        # Update DAO weights if necessary
        if voter_id in self.dao_weights.get("entities", {}):
            dao_entity = self.dao_weights["entities"][voter_id]
            
            # Update vote count
            dao_record = dao_entity.get("scrolldao_record", {})
            dao_record["votes_cast"] = dao_record.get("votes_cast", 0) + 1
            
            if vote == "approve":
                dao_record["approved_votes"] = dao_record.get("approved_votes", 0) + 1
            elif vote == "reject":
                dao_record["rejected_votes"] = dao_record.get("rejected_votes", 0) + 1
            
            # Update last activity
            dao_record["last_activity"] = now.isoformat()
            
            # Calculate participation rate
            total_proposals = self.dao_weights.get("proposals", {})
            total_possible_votes = len(total_proposals)
            if total_possible_votes > 0:
                dao_record["participation_rate"] = dao_record.get("votes_cast", 0) / total_possible_votes
            
            dao_entity["scrolldao_record"] = dao_record
            
            # Save DAO weights
            self._save_dao_weights()
        
        logger.info(f"Processed vote from {voter_id} on flow {flow_id}: {vote} with weight {weight}")
        
        return {
            "flow_id": flow_id,
            "voter_id": voter_id,
            "vote": vote,
            "weight": weight,
            "flow_status": flow["status"],
            "vote_summary": flow["vote_summary"]
        }
    
    def get_flow_status(self, flow_id):
        """Get status of a capital flow"""
        if not self.flow_config or "flows" not in self.flow_config:
            logger.error("Flow configuration not initialized")
            return None
        
        # Check if flow exists
        if flow_id not in self.flow_config["flows"]:
            logger.error(f"Flow {flow_id} not found")
            return None
        
        flow = self.flow_config["flows"][flow_id]
        
        # Get source and target entities
        source_entity = self.reputation_index.get("entities", {}).get(flow["source_id"], {})
        target_entity = self.reputation_index.get("entities", {}).get(flow["target_id"], {})
        
        # Calculate remaining time for voting and execution
        now = datetime.utcnow()
        vote_end_time = datetime.fromisoformat(flow["vote_end_time"])
        execution_time = datetime.fromisoformat(flow["execution_time"])
        
        vote_time_remaining = max(0, (vote_end_time - now).total_seconds() / 3600)  # hours
        execution_time_remaining = max(0, (execution_time - now).total_seconds() / 3600)  # hours
        
        # Check if automatic status update is needed
        if flow["status"] == "pending" and now > vote_end_time:
            summary = flow["vote_summary"]
            total_weight = summary["weighted_approve"] + summary["weighted_reject"] + summary["weighted_abstain"]
            
            if total_weight > 0 and summary["total_votes"] >= flow["minimum_votes"]:
                if summary["weighted_approve"] / total_weight >= flow["approval_threshold"]:
                    flow["status"] = "approved"
                    flow["approved_at"] = now.isoformat()
                    
                    # Update statistics
                    self.flow_config["statistics"]["pending_flows"] -= 1
                    self.flow_config["statistics"]["completed_flows"] += 1
                else:
                    flow["status"] = "rejected"
                    flow["rejected_at"] = now.isoformat()
                    
                    # Update statistics
                    self.flow_config["statistics"]["pending_flows"] -= 1
                    self.flow_config["statistics"]["rejected_flows"] += 1
                
                # Save flow configuration
                self._save_flow_config()
        
        # Check if execution is ready for approved flows
        if flow["status"] == "approved" and now >= execution_time and flow.get("executed_at") is None:
            flow["status"] = "executed"
            flow["executed_at"] = now.isoformat()
            
            # Save flow configuration
            self._save_flow_config()
        
        return {
            "flow_id": flow_id,
            "source": {
                "id": flow["source_id"],
                "name": source_entity.get("name", "Unknown"),
                "reputation_score": source_entity.get("reputation_score", 0)
            },
            "target": {
                "id": flow["target_id"],
                "name": target_entity.get("name", "Unknown"),
                "reputation_score": target_entity.get("reputation_score", 0)
            },
            "amount": flow["amount"],
            "flow_type": flow["flow_type"],
            "created_at": flow["created_at"],
            "status": flow["status"],
            "vote_summary": flow["vote_summary"],
            "vote_count": len(flow["votes"]),
            "vote_end_time": flow["vote_end_time"],
            "vote_time_remaining": vote_time_remaining,
            "execution_time": flow["execution_time"],
            "execution_time_remaining": execution_time_remaining,
            "approval_threshold": flow["approval_threshold"],
            "minimum_votes": flow["minimum_votes"]
        }
    
    def update_config(self, new_config):
        """Update the capital grid configuration"""
        # Validate minimal structure
        if not isinstance(new_config, dict):
            logger.error("Invalid configuration format")
            return False
        
        # Update only provided values, keep existing ones
        for key, value in new_config.items():
            if key in self.config:
                self.config[key] = value
        
        # Save updated configuration
        self._save_config()
        
        logger.info("Updated capital grid configuration")
        return True
    
    def create_preset_nfts(self):
        """Create the four preset NFTs mentioned in the documentation"""
        # SolarVault Token
        solar_nft = self.create_nft(
            name="SolarVault Token",
            realm="realm-solar",
            purpose="Represents verified lead vault",
            attributes={
                "description": "This NFT represents a verified solar lead vault that has been processed and validated by the ScrollChain system.",
                "tier": "contributor",
                "transferable": True,
                "yield_rate": 0.06,
                "yield_frequency": "monthly"
            },
            cid="QmSolarNFT123456789"
        )
        
        # RoofingCred NFT
        roofing_nft = self.create_nft(
            name="RoofingCred NFT",
            realm="realm-construction",
            purpose="Reputation NFT for lead + claim",
            attributes={
                "description": "This NFT represents reputation and credibility in the roofing sector, backed by verified leads and claims.",
                "tier": "member",
                "transferable": True,
                "yield_rate": 0.04,
                "yield_frequency": "monthly"
            },
            cid="QmRoof123456789"
        )
        
        # ScrollMint Pioneer
        mint_nft = self.create_nft(
            name="ScrollMint Pioneer",
            realm="realm-mint",
            purpose="Early asset tokenization access",
            attributes={
                "description": "Early access token for the ScrollMint asset tokenization platform with premium features.",
                "tier": "pioneer",
                "transferable": True,
                "yield_rate": 0.08,
                "yield_frequency": "monthly"
            },
            cid="QmMint123456789"
        )
        
        # ReputationBond X
        reputation_nft = self.create_nft(
            name="ReputationBond X",
            realm="realm-core",
            purpose="Weighted vault-backed reputation pass",
            attributes={
                "description": "Premium reputation bond backed by the ScrollChain vault system with enhanced voting power.",
                "tier": "pioneer",
                "transferable": True,
                "yield_rate": 0.07,
                "yield_frequency": "monthly",
                "voting_multiplier": 1.5
            },
            cid="QmRepX123456789"
        )
        
        return {
            "solarvault_token": solar_nft,
            "roofingcred_nft": roofing_nft,
            "scrollmint_pioneer": mint_nft,
            "reputationbond_x": reputation_nft
        }
    
    def get_all_nfts(self):
        """Get all NFTs in the registry"""
        if not self.nft_registry or "nfts" not in self.nft_registry:
            logger.error("NFT registry not initialized")
            return {"error": "NFT registry not initialized"}
        
        return {
            "nfts": self.nft_registry["nfts"],
            "count": len(self.nft_registry["nfts"]),
            "metadata": self.nft_registry.get("metadata", {}),
            "updated_at": self.nft_registry.get("updated_at", "")
        }
    
    def simulate_capital_flow(self, days=30, entities=None, initial_capital=10000):
        """Simulate capital flow in the grid over time"""
        simulation_data = {
            "entities": {},
            "flows": [],
            "days": days,
            "summary": {
                "total_initial_capital": initial_capital,
                "total_final_capital": 0,
                "total_yield_earned": 0,
                "growth_percentage": 0,
                "total_flows": 0,
                "completed_flows": 0,
                "rejected_flows": 0
            }
        }
        
        # Use provided entities or default to all in reputation index
        if entities is None:
            entities = list(self.reputation_index.get("entities", {}).keys())
        
        # Initialize entity data
        for entity_id in entities:
            entity = self.reputation_index.get("entities", {}).get(entity_id, {})
            if entity:
                # Calculate initial capital based on reputation
                entity_capital = initial_capital * (entity.get("reputation_score", 50) / 100)
                
                # Initialize entity in simulation
                simulation_data["entities"][entity_id] = {
                    "id": entity_id,
                    "name": entity.get("name", f"Entity {entity_id}"),
                    "reputation": entity.get("reputation_score", 50),
                    "nftTier": entity.get("nft_tier", "none"),
                    "capital": entity_capital,
                    "x": random.uniform(100, 900),  # Random position for visualization
                    "y": random.uniform(100, 500)
                }
        
        # Simulate flows over time
        now = datetime.utcnow()
        entity_ids = list(simulation_data["entities"].keys())
        
        # Simulation parameters
        flow_count = max(5, days // 2)  # At least 5 flows, more for longer simulations
        approval_rate = 0.75  # 75% of flows are approved
        
        for i in range(flow_count):
            # Select random source and target
            if len(entity_ids) < 2:
                continue
                
            source_id = random.choice(entity_ids)
            target_id = random.choice([e for e in entity_ids if e != source_id])
            
            source = simulation_data["entities"][source_id]
            target = simulation_data["entities"][target_id]
            
            # Determine flow amount (5-20% of source capital)
            flow_percentage = random.uniform(0.05, 0.2)
            flow_amount = source["capital"] * flow_percentage
            
            # Skip if source doesn't have enough capital
            if flow_amount < 100 or source["capital"] <= flow_amount:
                continue
            
            # Determine flow type
            flow_types = ["standard", "expedited", "emergency"]
            flow_type = random.choices(
                flow_types, 
                weights=[0.7, 0.2, 0.1],  # 70% standard, 20% expedited, 10% emergency
                k=1
            )[0]
            
            # Generate random timestamp within simulation period
            flow_day = random.randint(1, days - 1)  # Leave last day for processing
            flow_time = now + timedelta(days=flow_day)
            
            # Determine if flow is approved or rejected
            is_approved = random.random() < approval_rate
            
            # Create flow record
            flow = {
                "id": f"sim-flow-{i+1}",
                "source": source_id,
                "target": target_id,
                "amount": flow_amount,
                "type": flow_type,
                "status": "approved" if is_approved else "rejected",
                "timestamp": flow_time.isoformat()
            }
            
            simulation_data["flows"].append(flow)
            simulation_data["summary"]["total_flows"] += 1
            
            if is_approved:
                simulation_data["summary"]["completed_flows"] += 1
                
                # Update capitals
                source["capital"] -= flow_amount
                target["capital"] += flow_amount
            else:
                simulation_data["summary"]["rejected_flows"] += 1
        
        # Calculate yield for each entity based on tier and reputation
        for entity_id, entity in simulation_data["entities"].items():
            # Get yield multiplier based on NFT tier
            tier = entity["nftTier"]
            tier_data = self.config.get("nft_tiers", {}).get(tier, {"yield_multiplier": 1.0})
            yield_multiplier = tier_data.get("yield_multiplier", 1.0)
            
            # Calculate yield (simple formula: capital * reputation / 1000 * yield_multiplier * days/365)
            annual_yield_rate = (entity["reputation"] / 1000) * yield_multiplier
            days_fraction = days / 365
            yield_amount = entity["capital"] * annual_yield_rate * days_fraction
            
            # Add yield to capital
            entity["capital"] += yield_amount
            simulation_data["summary"]["total_yield_earned"] += yield_amount
        
        # Calculate final summary stats
        simulation_data["summary"]["total_final_capital"] = sum(e["capital"] for e in simulation_data["entities"].values())
        growth = simulation_data["summary"]["total_final_capital"] - simulation_data["summary"]["total_initial_capital"]
        simulation_data["summary"]["growth_percentage"] = (growth / simulation_data["summary"]["total_initial_capital"]) * 100
        
        return simulation_data