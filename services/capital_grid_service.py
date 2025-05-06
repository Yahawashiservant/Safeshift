"""
ScrollChain Reputation-Backed Autonomous Capital Grid (Layer 45)
Implements reputation-weighted capital allocation, NFT-gated access, and DAO integration
"""

import os
import json
import logging
import uuid
from datetime import datetime

logger = logging.getLogger(__name__)

# Ensure directories exist
GRID_DIR = os.path.join("grid")
VAULT_DIR = os.path.join("vaults", "realm-nft")
FLOW_DIR = os.path.join("grid", "flow")
NFT_DIR = os.path.join("vaults", "nft")
REPUTATION_DIR = os.path.join("vaults", "reputation")

os.makedirs(GRID_DIR, exist_ok=True)
os.makedirs(VAULT_DIR, exist_ok=True)
os.makedirs(FLOW_DIR, exist_ok=True)
os.makedirs(NFT_DIR, exist_ok=True)
os.makedirs(REPUTATION_DIR, exist_ok=True)

# Configuration files
GRID_CONFIG = os.path.join(GRID_DIR, "grid_config.json")
REPUTATION_INDEX = os.path.join(REPUTATION_DIR, "reputation_index.json")
FLOW_CONFIG = os.path.join(FLOW_DIR, "flow_config.json")
NFT_REGISTRY = os.path.join(VAULT_DIR, "nft_registry.json")
DAO_WEIGHTS = os.path.join(GRID_DIR, "dao_weights.json")

class CapitalGridService:
    """Layer 45: Reputation-Backed Autonomous Capital Grid Service"""
    
    def __init__(self):
        self.config = self._load_config()
        self.reputation_index = self._load_reputation_index()
        self.flow_config = self._load_flow_config()
        self.nft_registry = self._load_nft_registry()
        self.dao_weights = self._load_dao_weights()
        
        # Import required services (lazy import to avoid circular dependencies)
        try:
            from services.monetization_service import monetization_service
            self.monetization_service = monetization_service
        except ImportError:
            logger.warning("Monetization service not available")
            self.monetization_service = None
    
    def _load_config(self):
        """Load grid configuration or create if it doesn't exist"""
        try:
            if os.path.exists(GRID_CONFIG):
                with open(GRID_CONFIG, 'r') as f:
                    config = json.load(f)
                logger.info("Loaded capital grid configuration")
                return config
        except Exception as e:
            logger.error(f"Error loading capital grid configuration: {e}")
        
        # Create default configuration
        config = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "grid_settings": {
                "default_reputation_threshold": 50,  # 0-100 scale
                "capital_multiplier": 2.5,  # multiplier based on reputation
                "nft_gate_required": True,  # require NFT for access
                "auto_mint": True,  # auto-mint NFTs for qualified vaults
                "dao_integration": True  # enable DAO voting and weights
            },
            "reputation_factors": {
                "vault_activity": 0.3,  # 30% weight
                "wallet_actions": 0.2,  # 20% weight
                "token_behaviors": 0.2,  # 20% weight
                "dao_participation": 0.15,  # 15% weight
                "time_factor": 0.15  # 15% weight
            },
            "nft_tiers": {
                "pioneer": {
                    "min_reputation": 80,
                    "capital_multiplier": 3.0,
                    "access_level": "full"
                },
                "contributor": {
                    "min_reputation": 60,
                    "capital_multiplier": 2.0,
                    "access_level": "standard"
                },
                "member": {
                    "min_reputation": 40,
                    "capital_multiplier": 1.5,
                    "access_level": "basic"
                },
                "observer": {
                    "min_reputation": 20,
                    "capital_multiplier": 1.0,
                    "access_level": "limited"
                }
            },
            "capital_channels": {
                "vault_lending": True,
                "nft_backed_loans": True,
                "dao_approved_capital": True,
                "automated_liquidity": True
            }
        }
        
        # Save configuration
        try:
            with open(GRID_CONFIG, 'w') as f:
                json.dump(config, f, indent=2)
            logger.info("Created new capital grid configuration")
        except Exception as e:
            logger.error(f"Error creating capital grid configuration: {e}")
        
        return config
    
    def _load_reputation_index(self):
        """Load reputation index or create if it doesn't exist"""
        try:
            if os.path.exists(REPUTATION_INDEX):
                with open(REPUTATION_INDEX, 'r') as f:
                    reputation_index = json.load(f)
                logger.info("Loaded reputation index")
                return reputation_index
        except Exception as e:
            logger.error(f"Error loading reputation index: {e}")
        
        # Create default reputation index
        reputation_index = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "entities": {}
        }
        
        # Save reputation index
        try:
            with open(REPUTATION_INDEX, 'w') as f:
                json.dump(reputation_index, f, indent=2)
            logger.info("Created new reputation index")
        except Exception as e:
            logger.error(f"Error creating reputation index: {e}")
        
        return reputation_index
    
    def _load_flow_config(self):
        """Load flow configuration or create if it doesn't exist"""
        try:
            if os.path.exists(FLOW_CONFIG):
                with open(FLOW_CONFIG, 'r') as f:
                    flow_config = json.load(f)
                logger.info("Loaded flow configuration")
                return flow_config
        except Exception as e:
            logger.error(f"Error loading flow configuration: {e}")
        
        # Create default flow configuration
        flow_config = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "flows": {
                "vault_to_vault": {
                    "enabled": True,
                    "fee": 0.1  # 0.1%
                },
                "nft_backed": {
                    "enabled": True,
                    "collateral_ratio": 1.5,
                    "max_loan_duration_days": 30
                },
                "reputation_based": {
                    "enabled": True,
                    "min_reputation": 70,
                    "max_capital_percent": 20
                },
                "dao_governed": {
                    "enabled": True,
                    "approval_threshold": 0.66  # 66% approval required
                }
            },
            "channels": {},
            "active_flows": []
        }
        
        # Save flow configuration
        try:
            with open(FLOW_CONFIG, 'w') as f:
                json.dump(flow_config, f, indent=2)
            logger.info("Created new flow configuration")
        except Exception as e:
            logger.error(f"Error creating flow configuration: {e}")
        
        return flow_config
    
    def _load_nft_registry(self):
        """Load NFT registry or create if it doesn't exist"""
        try:
            if os.path.exists(NFT_REGISTRY):
                with open(NFT_REGISTRY, 'r') as f:
                    nft_registry = json.load(f)
                logger.info("Loaded NFT registry")
                return nft_registry
        except Exception as e:
            logger.error(f"Error loading NFT registry: {e}")
        
        # Create default NFT registry
        nft_registry = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "nfts": {},
            "metadata": {
                "base_ipfs_uri": "ipfs://Qm",
                "base_ens_uri": "scrollchain.grid.eth",
                "token_standard": "ERC-721",
                "collection_name": "ScrollChain Reputation NFTs"
            }
        }
        
        # Save NFT registry
        try:
            with open(NFT_REGISTRY, 'w') as f:
                json.dump(nft_registry, f, indent=2)
            logger.info("Created new NFT registry")
        except Exception as e:
            logger.error(f"Error creating NFT registry: {e}")
        
        return nft_registry
    
    def _load_dao_weights(self):
        """Load DAO weights or create if it doesn't exist"""
        try:
            if os.path.exists(DAO_WEIGHTS):
                with open(DAO_WEIGHTS, 'r') as f:
                    dao_weights = json.load(f)
                logger.info("Loaded DAO weights")
                return dao_weights
        except Exception as e:
            logger.error(f"Error loading DAO weights: {e}")
        
        # Create default DAO weights
        dao_weights = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "weighting_factors": {
                "reputation_score": 0.4,  # 40% weight
                "nft_tier": 0.3,  # 30% weight
                "scrolldao_record": 0.3  # 30% weight
            },
            "entities": {},
            "proposals": {},
            "votes": {}
        }
        
        # Save DAO weights
        try:
            with open(DAO_WEIGHTS, 'w') as f:
                json.dump(dao_weights, f, indent=2)
            logger.info("Created new DAO weights")
        except Exception as e:
            logger.error(f"Error creating DAO weights: {e}")
        
        return dao_weights
    
    def _save_config(self):
        """Save grid configuration"""
        try:
            self.config["updated_at"] = datetime.utcnow().isoformat()
            with open(GRID_CONFIG, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving grid configuration: {e}")
    
    def _save_reputation_index(self):
        """Save reputation index"""
        try:
            self.reputation_index["updated_at"] = datetime.utcnow().isoformat()
            with open(REPUTATION_INDEX, 'w') as f:
                json.dump(self.reputation_index, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving reputation index: {e}")
    
    def _save_flow_config(self):
        """Save flow configuration"""
        try:
            self.flow_config["updated_at"] = datetime.utcnow().isoformat()
            with open(FLOW_CONFIG, 'w') as f:
                json.dump(self.flow_config, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving flow configuration: {e}")
    
    def _save_nft_registry(self):
        """Save NFT registry"""
        try:
            self.nft_registry["updated_at"] = datetime.utcnow().isoformat()
            with open(NFT_REGISTRY, 'w') as f:
                json.dump(self.nft_registry, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving NFT registry: {e}")
    
    def _save_dao_weights(self):
        """Save DAO weights"""
        try:
            self.dao_weights["updated_at"] = datetime.utcnow().isoformat()
            with open(DAO_WEIGHTS, 'w') as f:
                json.dump(self.dao_weights, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving DAO weights: {e}")
    
    def calculate_reputation(self, entity_id, activity_data=None):
        """Calculate reputation score for an entity based on various factors"""
        try:
            # Get existing reputation data if available
            entity_reputation = self.reputation_index.get("entities", {}).get(entity_id)
            
            # Start with base reputation if exists, otherwise start at 50
            base_reputation = 50
            if entity_reputation:
                base_reputation = entity_reputation.get("current_score", 50)
            
            # If no activity data provided, just return current reputation
            if not activity_data:
                return {
                    "entity_id": entity_id,
                    "reputation_score": base_reputation,
                    "last_updated": datetime.utcnow().isoformat()
                }
            
            # Calculate reputation factors
            reputation_factors = self.config.get("reputation_factors", {})
            
            # Vault activity factor (0-100)
            vault_activity = activity_data.get("vault_activity", 0) * reputation_factors.get("vault_activity", 0.3)
            
            # Wallet actions factor (0-100)
            wallet_actions = activity_data.get("wallet_actions", 0) * reputation_factors.get("wallet_actions", 0.2)
            
            # Token behaviors factor (0-100)
            token_behaviors = activity_data.get("token_behaviors", 0) * reputation_factors.get("token_behaviors", 0.2)
            
            # DAO participation factor (0-100)
            dao_participation = activity_data.get("dao_participation", 0) * reputation_factors.get("dao_participation", 0.15)
            
            # Time factor - longer history gets higher score (0-100)
            time_factor = activity_data.get("time_factor", 0) * reputation_factors.get("time_factor", 0.15)
            
            # Calculate weighted reputation score
            reputation_score = vault_activity + wallet_actions + token_behaviors + dao_participation + time_factor
            
            # Ensure score is within 0-100 range
            reputation_score = max(0, min(100, reputation_score))
            
            # Update reputation index
            if "entities" not in self.reputation_index:
                self.reputation_index["entities"] = {}
            
            self.reputation_index["entities"][entity_id] = {
                "current_score": reputation_score,
                "previous_score": base_reputation,
                "history": entity_reputation.get("history", []) + [
                    {
                        "timestamp": datetime.utcnow().isoformat(),
                        "score": reputation_score,
                        "factors": {
                            "vault_activity": vault_activity,
                            "wallet_actions": wallet_actions,
                            "token_behaviors": token_behaviors,
                            "dao_participation": dao_participation,
                            "time_factor": time_factor
                        }
                    }
                ] if entity_reputation else [
                    {
                        "timestamp": datetime.utcnow().isoformat(),
                        "score": reputation_score,
                        "factors": {
                            "vault_activity": vault_activity,
                            "wallet_actions": wallet_actions,
                            "token_behaviors": token_behaviors,
                            "dao_participation": dao_participation,
                            "time_factor": time_factor
                        }
                    }
                ],
                "last_updated": datetime.utcnow().isoformat()
            }
            
            # Save updated reputation index
            self._save_reputation_index()
            
            return {
                "entity_id": entity_id,
                "reputation_score": reputation_score,
                "factors": {
                    "vault_activity": vault_activity,
                    "wallet_actions": wallet_actions,
                    "token_behaviors": token_behaviors,
                    "dao_participation": dao_participation,
                    "time_factor": time_factor
                },
                "change": reputation_score - base_reputation,
                "last_updated": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error calculating reputation: {e}")
            return {
                "entity_id": entity_id,
                "error": str(e),
                "reputation_score": 0
            }
    
    def get_reputation(self, entity_id):
        """Get current reputation for an entity"""
        try:
            entity_reputation = self.reputation_index.get("entities", {}).get(entity_id)
            
            if not entity_reputation:
                return {
                    "entity_id": entity_id,
                    "reputation_score": 0,
                    "status": "not_found"
                }
            
            # Determine NFT tier based on reputation score
            nft_tier = "none"
            nft_tiers = self.config.get("nft_tiers", {})
            score = entity_reputation.get("current_score", 0)
            
            for tier, tier_data in nft_tiers.items():
                if score >= tier_data.get("min_reputation", 0):
                    nft_tier = tier
                    break
            
            return {
                "entity_id": entity_id,
                "reputation_score": entity_reputation.get("current_score", 0),
                "last_updated": entity_reputation.get("last_updated"),
                "nft_tier": nft_tier,
                "capital_multiplier": nft_tiers.get(nft_tier, {}).get("capital_multiplier", 1.0),
                "access_level": nft_tiers.get(nft_tier, {}).get("access_level", "limited"),
                "history_count": len(entity_reputation.get("history", [])),
                "status": "found"
            }
            
        except Exception as e:
            logger.error(f"Error getting reputation: {e}")
            return {
                "entity_id": entity_id,
                "error": str(e),
                "reputation_score": 0,
                "status": "error"
            }
    
    def create_nft(self, name, realm, purpose, attributes=None, cid=None):
        """Create a new reputation-backed NFT"""
        try:
            # Generate NFT ID
            nft_id = str(uuid.uuid4())
            
            # Generate CID if not provided
            if not cid:
                cid = f"QmNFT{nft_id[:8]}"
            
            # Create NFT metadata
            nft_metadata = {
                "id": nft_id,
                "name": name,
                "realm": realm,
                "purpose": purpose,
                "attributes": attributes or {},
                "cid": cid,
                "created_at": datetime.utcnow().isoformat(),
                "type": "reputation_nft"
            }
            
            # Save to NFT registry
            if "nfts" not in self.nft_registry:
                self.nft_registry["nfts"] = {}
            
            self.nft_registry["nfts"][nft_id] = nft_metadata
            self._save_nft_registry()
            
            # Save NFT JSON file
            nft_file_path = os.path.join(VAULT_DIR, f"{nft_id}.json")
            
            # Add more metadata for the file
            full_metadata = {
                **nft_metadata,
                "ipfs_uri": f"ipfs://{cid}",
                "ens_uri": f"{self.nft_registry['metadata']['base_ens_uri']}/reputation/{nft_id}",
                "token_standard": self.nft_registry["metadata"]["token_standard"],
                "collection_name": self.nft_registry["metadata"]["collection_name"]
            }
            
            # Save NFT metadata to file
            with open(nft_file_path, 'w') as f:
                json.dump(full_metadata, f, indent=2)
            
            # Create tokenized version if monetization service is available
            if self.monetization_service:
                try:
                    monetization_result = self.monetization_service.create_nft_metadata(
                        name=name,
                        asset_type="reputation_token",
                        description=purpose,
                        creator="ScrollChain",
                        attributes={
                            "realm": realm,
                            "cid": cid,
                            "nft_id": nft_id,
                            **attributes if attributes else {}
                        }
                    )
                    
                    # Link monetization metadata to NFT
                    if "error" not in monetization_result:
                        self.nft_registry["nfts"][nft_id]["monetization_id"] = monetization_result["id"]
                        self.nft_registry["nfts"][nft_id]["monetization_path"] = monetization_result["metadata_path"]
                        self._save_nft_registry()
                except Exception as e:
                    logger.error(f"Error creating monetization metadata: {e}")
            
            return {
                "nft_id": nft_id,
                "name": name,
                "realm": realm,
                "cid": cid,
                "status": "created",
                "file_path": nft_file_path,
                "ipfs_uri": full_metadata["ipfs_uri"],
                "ens_uri": full_metadata["ens_uri"]
            }
            
        except Exception as e:
            logger.error(f"Error creating NFT: {e}")
            return {
                "error": str(e),
                "status": "error"
            }
    
    def setup_capital_flow(self, source_id, target_id, amount, flow_type, metadata=None):
        """Set up a capital flow between entities based on reputation"""
        try:
            # Generate flow ID
            flow_id = str(uuid.uuid4())
            
            # Get reputation scores
            source_reputation = self.get_reputation(source_id)
            target_reputation = self.get_reputation(target_id)
            
            # Check reputation threshold based on flow type
            flow_types = self.flow_config.get("flows", {})
            
            if flow_type not in flow_types:
                return {
                    "error": f"Invalid flow type: {flow_type}",
                    "status": "error"
                }
            
            flow_settings = flow_types[flow_type]
            
            # Check if flow type is enabled
            if not flow_settings.get("enabled", False):
                return {
                    "error": f"Flow type {flow_type} is disabled",
                    "status": "disabled"
                }
            
            # Check reputation threshold for reputation-based flows
            if flow_type == "reputation_based":
                min_reputation = flow_settings.get("min_reputation", 70)
                
                if source_reputation["reputation_score"] < min_reputation:
                    return {
                        "error": f"Source reputation score {source_reputation['reputation_score']} is below minimum {min_reputation}",
                        "status": "insufficient_reputation"
                    }
                
                # Check maximum capital percentage
                max_capital_percent = flow_settings.get("max_capital_percent", 20)
                # This would require additional context about entity's total capital
                # For now, we'll just use a placeholder check
                if amount > 1000:  # Placeholder
                    return {
                        "error": f"Amount {amount} exceeds maximum allowed for reputation-based flow",
                        "status": "amount_too_high"
                    }
            
            # For NFT-backed flows, check if source entity has NFT
            if flow_type == "nft_backed":
                # This would require additional context about entity's NFTs
                # For now, we'll just use source_reputation's NFT tier
                if source_reputation["nft_tier"] == "none":
                    return {
                        "error": "Source entity does not have required NFT for this flow type",
                        "status": "missing_nft"
                    }
                
                # Check collateral ratio
                collateral_ratio = flow_settings.get("collateral_ratio", 1.5)
                # This would require additional context about entity's collateral
                # For now, we'll just use a placeholder check
                if amount > 500:  # Placeholder
                    return {
                        "error": f"Amount {amount} exceeds maximum allowed based on collateral ratio",
                        "status": "insufficient_collateral"
                    }
            
            # Create flow record
            flow_record = {
                "id": flow_id,
                "source_id": source_id,
                "target_id": target_id,
                "amount": amount,
                "flow_type": flow_type,
                "source_reputation": source_reputation["reputation_score"],
                "target_reputation": target_reputation["reputation_score"],
                "status": "pending",
                "created_at": datetime.utcnow().isoformat(),
                "metadata": metadata or {}
            }
            
            # For DAO-governed flows, set status to awaiting approval
            if flow_type == "dao_governed":
                flow_record["status"] = "awaiting_approval"
                flow_record["approval_threshold"] = flow_settings.get("approval_threshold", 0.66)
                flow_record["approvals"] = {}
                flow_record["total_votes"] = 0
                flow_record["approved_votes"] = 0
            
            # Add flow record to flow config
            if "active_flows" not in self.flow_config:
                self.flow_config["active_flows"] = []
            
            self.flow_config["active_flows"].append(flow_record)
            
            # Save flow config
            self._save_flow_config()
            
            # Add flow to channel if specified
            if metadata and "channel" in metadata:
                channel_id = metadata["channel"]
                
                if "channels" not in self.flow_config:
                    self.flow_config["channels"] = {}
                
                if channel_id not in self.flow_config["channels"]:
                    self.flow_config["channels"][channel_id] = {
                        "id": channel_id,
                        "name": metadata.get("channel_name", f"Channel {channel_id}"),
                        "flows": [],
                        "created_at": datetime.utcnow().isoformat()
                    }
                
                self.flow_config["channels"][channel_id]["flows"].append(flow_id)
                self.flow_config["channels"][channel_id]["updated_at"] = datetime.utcnow().isoformat()
                
                # Save flow config
                self._save_flow_config()
            
            return {
                "flow_id": flow_id,
                "source_id": source_id,
                "target_id": target_id,
                "amount": amount,
                "flow_type": flow_type,
                "status": flow_record["status"],
                "created_at": flow_record["created_at"]
            }
            
        except Exception as e:
            logger.error(f"Error setting up capital flow: {e}")
            return {
                "error": str(e),
                "status": "error"
            }
    
    def process_dao_vote(self, flow_id, voter_id, vote, weight=None):
        """Process a DAO vote for a capital flow"""
        try:
            # Find the flow
            flow = None
            for f in self.flow_config.get("active_flows", []):
                if f["id"] == flow_id:
                    flow = f
                    break
            
            if not flow:
                return {
                    "error": f"Flow {flow_id} not found",
                    "status": "not_found"
                }
            
            # Check if flow is awaiting approval
            if flow["status"] != "awaiting_approval":
                return {
                    "error": f"Flow {flow_id} is not awaiting approval (current status: {flow['status']})",
                    "status": "invalid_state"
                }
            
            # Get voter reputation and weight
            voter_reputation = self.get_reputation(voter_id)
            
            # Calculate vote weight if not provided
            if weight is None:
                # Get weighting factors
                weighting_factors = self.dao_weights.get("weighting_factors", {})
                
                # Calculate weight based on reputation score
                reputation_weight = voter_reputation["reputation_score"] * weighting_factors.get("reputation_score", 0.4)
                
                # Calculate weight based on NFT tier
                nft_tier_weights = {
                    "pioneer": 1.0,
                    "contributor": 0.75,
                    "member": 0.5,
                    "observer": 0.25,
                    "none": 0.1
                }
                nft_weight = nft_tier_weights.get(voter_reputation["nft_tier"], 0.1) * weighting_factors.get("nft_tier", 0.3)
                
                # Calculate weight based on DAO record (placeholder)
                dao_record_weight = 0.5 * weighting_factors.get("scrolldao_record", 0.3)
                
                # Calculate total weight (0-100)
                weight = reputation_weight + nft_weight + dao_record_weight
            
            # Record vote
            if "approvals" not in flow:
                flow["approvals"] = {}
            
            flow["approvals"][voter_id] = {
                "vote": vote,
                "weight": weight,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Update vote counts
            flow["total_votes"] = sum(v["weight"] for v in flow["approvals"].values())
            flow["approved_votes"] = sum(v["weight"] for v in flow["approvals"].values() if v["vote"] == "approve")
            
            # Check if threshold has been reached
            approval_ratio = flow["approved_votes"] / flow["total_votes"] if flow["total_votes"] > 0 else 0
            
            if approval_ratio >= flow["approval_threshold"]:
                flow["status"] = "approved"
                flow["approved_at"] = datetime.utcnow().isoformat()
            elif len(flow["approvals"]) >= 5 and approval_ratio < 0.3:  # Early rejection if 5+ votes with < 30% approval
                flow["status"] = "rejected"
                flow["rejected_at"] = datetime.utcnow().isoformat()
            
            # Save flow config
            self._save_flow_config()
            
            # Update DAO weights to record vote
            if "votes" not in self.dao_weights:
                self.dao_weights["votes"] = {}
            
            self.dao_weights["votes"][f"{flow_id}_{voter_id}"] = {
                "flow_id": flow_id,
                "voter_id": voter_id,
                "vote": vote,
                "weight": weight,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self._save_dao_weights()
            
            return {
                "flow_id": flow_id,
                "voter_id": voter_id,
                "vote": vote,
                "weight": weight,
                "approval_ratio": approval_ratio,
                "threshold": flow["approval_threshold"],
                "status": flow["status"],
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error processing DAO vote: {e}")
            return {
                "error": str(e),
                "status": "error"
            }
    
    def get_flow_status(self, flow_id):
        """Get status of a capital flow"""
        try:
            # Find the flow
            flow = None
            for f in self.flow_config.get("active_flows", []):
                if f["id"] == flow_id:
                    flow = f
                    break
            
            if not flow:
                return {
                    "error": f"Flow {flow_id} not found",
                    "status": "not_found"
                }
            
            # Get additional data based on flow type
            if flow["flow_type"] == "dao_governed":
                approval_ratio = flow["approved_votes"] / flow["total_votes"] if flow.get("total_votes", 0) > 0 else 0
                votes_needed = max(0, (flow["approval_threshold"] * flow["total_votes"]) - flow["approved_votes"]) if flow.get("total_votes", 0) > 0 else "Unknown"
                
                return {
                    "flow_id": flow_id,
                    "source_id": flow["source_id"],
                    "target_id": flow["target_id"],
                    "amount": flow["amount"],
                    "flow_type": flow["flow_type"],
                    "status": flow["status"],
                    "created_at": flow["created_at"],
                    "total_votes": flow.get("total_votes", 0),
                    "approved_votes": flow.get("approved_votes", 0),
                    "approval_ratio": approval_ratio,
                    "threshold": flow.get("approval_threshold", 0.66),
                    "votes_needed": votes_needed,
                    "vote_count": len(flow.get("approvals", {}))
                }
            else:
                return {
                    "flow_id": flow_id,
                    "source_id": flow["source_id"],
                    "target_id": flow["target_id"],
                    "amount": flow["amount"],
                    "flow_type": flow["flow_type"],
                    "status": flow["status"],
                    "created_at": flow["created_at"]
                }
            
        except Exception as e:
            logger.error(f"Error getting flow status: {e}")
            return {
                "error": str(e),
                "status": "error"
            }
    
    def update_config(self, new_config):
        """Update the capital grid configuration"""
        try:
            # Update config
            for key, value in new_config.items():
                if key in self.config:
                    if isinstance(value, dict) and isinstance(self.config[key], dict):
                        # Merge dictionaries
                        self.config[key].update(value)
                    else:
                        # Replace value
                        self.config[key] = value
            
            # Save updated config
            self._save_config()
            
            return {"status": "updated", "config": self.config}
            
        except Exception as e:
            logger.error(f"Error updating configuration: {e}")
            return {"error": str(e)}
    
    def create_preset_nfts(self):
        """Create the four preset NFTs mentioned in the documentation"""
        try:
            nfts = []
            
            # 1. SolarVault Token
            solar_nft = self.create_nft(
                name="SolarVault Token",
                realm="realm-solar",
                purpose="Represents verified lead vault",
                attributes={
                    "tier": "pioneer",
                    "access_level": "full",
                    "transferable": False,
                    "yield_boosted": True
                },
                cid="QmSolarNFT123456789"
            )
            nfts.append(solar_nft)
            
            # 2. RoofingCred NFT
            roofing_nft = self.create_nft(
                name="RoofingCred NFT",
                realm="realm-construction",
                purpose="Reputation NFT for lead + claim",
                attributes={
                    "tier": "contributor",
                    "access_level": "standard",
                    "transferable": False,
                    "industry": "construction"
                },
                cid="QmRoof123456789"
            )
            nfts.append(roofing_nft)
            
            # 3. ScrollMint Pioneer
            mint_nft = self.create_nft(
                name="ScrollMint Pioneer",
                realm="realm-mint",
                purpose="Early asset tokenization access",
                attributes={
                    "tier": "pioneer",
                    "access_level": "full",
                    "transferable": True,
                    "early_access": True
                },
                cid="QmMint123456789"
            )
            nfts.append(mint_nft)
            
            # 4. ReputationBond X
            reputation_nft = self.create_nft(
                name="ReputationBond X",
                realm="realm-core",
                purpose="Weighted vault-backed reputation pass",
                attributes={
                    "tier": "pioneer",
                    "access_level": "full",
                    "transferable": False,
                    "bond_type": "reputation",
                    "weight_multiplier": 1.5
                },
                cid="QmRepX123456789"
            )
            nfts.append(reputation_nft)
            
            return {
                "status": "created",
                "nfts": nfts,
                "count": len(nfts)
            }
            
        except Exception as e:
            logger.error(f"Error creating preset NFTs: {e}")
            return {"error": str(e)}
    
    def get_all_nfts(self):
        """Get all NFTs in the registry"""
        try:
            return {
                "nfts": list(self.nft_registry.get("nfts", {}).values()),
                "count": len(self.nft_registry.get("nfts", {})),
                "metadata": self.nft_registry.get("metadata", {})
            }
        except Exception as e:
            logger.error(f"Error getting all NFTs: {e}")
            return {"error": str(e)}
    
    def simulate_capital_flow(self, days=30, entities=None, initial_capital=10000):
        """Simulate capital flow in the grid over time"""
        try:
            # Use provided entities or create sample entities
            if not entities:
                entities = {
                    "entity1": {"reputation": 85, "nft_tier": "pioneer"},
                    "entity2": {"reputation": 70, "nft_tier": "contributor"},
                    "entity3": {"reputation": 55, "nft_tier": "member"},
                    "entity4": {"reputation": 40, "nft_tier": "observer"},
                    "entity5": {"reputation": 25, "nft_tier": "none"}
                }
            
            # Initialize simulation state
            simulation = {
                "days": days,
                "initial_capital": initial_capital,
                "entities": {},
                "flows": [],
                "daily_state": [],
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Initialize entity states
            for entity_id, entity_data in entities.items():
                reputation = entity_data.get("reputation", 50)
                nft_tier = entity_data.get("nft_tier", "none")
                
                # Get capital multiplier based on NFT tier
                nft_tiers = self.config.get("nft_tiers", {})
                capital_multiplier = nft_tiers.get(nft_tier, {}).get("capital_multiplier", 1.0)
                
                # Calculate initial allocation based on reputation and multiplier
                allocation = initial_capital * (reputation / 100) * capital_multiplier
                
                simulation["entities"][entity_id] = {
                    "reputation": reputation,
                    "nft_tier": nft_tier,
                    "capital_multiplier": capital_multiplier,
                    "initial_allocation": allocation,
                    "current_capital": allocation,
                    "yield_earned": 0,
                    "flows_in": 0,
                    "flows_out": 0
                }
            
            # Run simulation for specified days
            import random
            
            for day in range(1, days + 1):
                daily_state = {
                    "day": day,
                    "entities": {},
                    "new_flows": [],
                    "completed_flows": []
                }
                
                # Update entity states for this day
                for entity_id, entity_state in simulation["entities"].items():
                    # Calculate daily yield based on reputation and capital
                    daily_yield_rate = 0.0001 * entity_state["reputation"] * entity_state["capital_multiplier"]
                    daily_yield = entity_state["current_capital"] * daily_yield_rate
                    
                    # Update entity state
                    entity_state["yield_earned"] += daily_yield
                    entity_state["current_capital"] += daily_yield
                    
                    # Copy entity state to daily state
                    daily_state["entities"][entity_id] = {
                        "reputation": entity_state["reputation"],
                        "current_capital": entity_state["current_capital"],
                        "daily_yield": daily_yield
                    }
                
                # Generate random capital flows
                entity_ids = list(simulation["entities"].keys())
                
                # Determine number of flows to generate
                flow_count = random.randint(1, max(1, len(entity_ids) // 2))
                
                for _ in range(flow_count):
                    source_id = random.choice(entity_ids)
                    # Ensure target is not the same as source
                    potential_targets = [e for e in entity_ids if e != source_id]
                    
                    if not potential_targets:
                        continue
                    
                    target_id = random.choice(potential_targets)
                    
                    # Determine flow amount (1-5% of source capital)
                    source_capital = simulation["entities"][source_id]["current_capital"]
                    flow_amount = source_capital * random.uniform(0.01, 0.05)
                    
                    # Determine flow type based on source reputation
                    source_reputation = simulation["entities"][source_id]["reputation"]
                    flow_type = "vault_to_vault"  # default
                    
                    if source_reputation >= 70:
                        flow_types = ["reputation_based", "nft_backed", "dao_governed"]
                        flow_type = random.choice(flow_types)
                    elif source_reputation >= 50:
                        flow_types = ["vault_to_vault", "nft_backed"]
                        flow_type = random.choice(flow_types)
                    
                    # Create flow
                    flow_id = f"flow_{len(simulation['flows']) + 1}"
                    flow = {
                        "id": flow_id,
                        "source_id": source_id,
                        "target_id": target_id,
                        "amount": flow_amount,
                        "flow_type": flow_type,
                        "day_created": day,
                        "day_completed": None,
                        "status": "pending"
                    }
                    
                    # For DAO flows, determine if approved
                    if flow_type == "dao_governed":
                        approval_chance = simulation["entities"][source_id]["reputation"] / 100
                        if random.random() < approval_chance:
                            flow["status"] = "approved"
                            flow["day_completed"] = day + random.randint(1, 3)  # 1-3 days to complete
                        else:
                            flow["status"] = "rejected"
                    else:
                        # Non-DAO flows complete in 1-2 days
                        flow["day_completed"] = day + random.randint(1, 2)
                    
                    # Add flow to simulation
                    simulation["flows"].append(flow)
                    daily_state["new_flows"].append(flow)
                    
                    # Update entity states if flow is approved
                    if flow["status"] != "rejected":
                        simulation["entities"][source_id]["flows_out"] += flow_amount
                        simulation["entities"][source_id]["current_capital"] -= flow_amount
                        
                        if flow["day_completed"] == day:
                            simulation["entities"][target_id]["flows_in"] += flow_amount
                            simulation["entities"][target_id]["current_capital"] += flow_amount
                            daily_state["completed_flows"].append(flow_id)
                
                # Process previously created flows that complete today
                for flow in simulation["flows"]:
                    if flow["status"] != "rejected" and flow["day_completed"] == day and flow["day_created"] != day:
                        simulation["entities"][flow["target_id"]]["flows_in"] += flow["amount"]
                        simulation["entities"][flow["target_id"]]["current_capital"] += flow["amount"]
                        daily_state["completed_flows"].append(flow["id"])
                
                # Add daily state to simulation
                simulation["daily_state"].append(daily_state)
            
            # Calculate final statistics
            total_initial = sum(entity["initial_allocation"] for entity in simulation["entities"].values())
            total_final = sum(entity["current_capital"] for entity in simulation["entities"].values())
            total_yield = sum(entity["yield_earned"] for entity in simulation["entities"].values())
            
            simulation["summary"] = {
                "total_initial_capital": total_initial,
                "total_final_capital": total_final,
                "total_yield_earned": total_yield,
                "growth_percentage": ((total_final - total_initial) / total_initial) * 100,
                "total_flows": len(simulation["flows"]),
                "completed_flows": sum(1 for flow in simulation["flows"] if flow["status"] != "rejected" and flow["day_completed"] <= days),
                "rejected_flows": sum(1 for flow in simulation["flows"] if flow["status"] == "rejected")
            }
            
            # Save simulation result to file
            simulation_file = os.path.join(FLOW_DIR, f"simulation_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.json")
            with open(simulation_file, 'w') as f:
                json.dump(simulation, f, indent=2)
            
            return {
                "status": "completed",
                "simulation": simulation,
                "file_path": simulation_file
            }
            
        except Exception as e:
            logger.error(f"Error simulating capital flow: {e}")
            return {"error": str(e)}

# Create a singleton instance
capital_grid_service = CapitalGridService()