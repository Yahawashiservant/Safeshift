"""
ScrollChain Monetization DNA Embedding (Layer 42)
Implements monetization strategies for ScrollChain assets
"""

import os
import json
import logging
import uuid
from datetime import datetime

logger = logging.getLogger(__name__)

# Ensure directories exist
CONFIG_DIR = os.path.join("economy", "monetization")
NFT_DIR = os.path.join("vaults", "nft")
MARKET_DIR = os.path.join("market")

os.makedirs(CONFIG_DIR, exist_ok=True)
os.makedirs(NFT_DIR, exist_ok=True)
os.makedirs(MARKET_DIR, exist_ok=True)

# Configuration file
CONFIG_FILE = os.path.join(CONFIG_DIR, "monetization_config.json")
TRANSACTION_LOG = os.path.join(CONFIG_DIR, "transaction_log.json")
STOREFRONT_FILE = os.path.join(MARKET_DIR, "storefront.json")

class MonetizationService:
    """Layer 42: Monetization DNA Embedding Service"""
    
    def __init__(self):
        self.config = self._load_config()
        
        # Ensure transaction log exists
        if not os.path.exists(TRANSACTION_LOG):
            with open(TRANSACTION_LOG, 'w') as f:
                json.dump({"transactions": [], "created_at": datetime.utcnow().isoformat()}, f, indent=2)
        
        # Ensure storefront exists
        if not os.path.exists(STOREFRONT_FILE):
            with open(STOREFRONT_FILE, 'w') as f:
                json.dump({"assets": [], "created_at": datetime.utcnow().isoformat()}, f, indent=2)
    
    def _load_config(self):
        """Load monetization configuration or create if not exists"""
        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, 'r') as f:
                    config = json.load(f)
                logger.info("Loaded monetization configuration")
                return config
        except Exception as e:
            logger.error(f"Error loading monetization configuration: {e}")
        
        # Create default configuration
        config = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "royalty_settings": {
                "default_creator_royalty": 5.0,  # 5%
                "default_platform_fee": 2.5,  # 2.5%
                "default_dao_treasury": 1.0  # 1%
            },
            "yield_rates": {
                "base_rate": 3.0,  # 3% annual yield
                "premium_rate": 7.0,  # 7% annual yield
                "dao_governance_boost": 2.0  # 2% additional for DAO governance
            },
            "token_types": {
                "vault_token": {
                    "description": "Token representing ownership stake in a vault",
                    "yield_profile": "standard"
                },
                "agent_token": {
                    "description": "Token representing agent abilities and permissions",
                    "yield_profile": "premium"
                },
                "sbt_token": {
                    "description": "Soul-bound token representing non-transferable achievements",
                    "yield_profile": "governance"
                }
            },
            "token_economics": {
                "max_supply": 100000000,
                "initial_distribution": {
                    "creators": 20,  # 20%
                    "community": 30,  # 30%
                    "dao_treasury": 20,  # 20%
                    "ecosystem_growth": 20,  # 20%
                    "team_investors": 10  # 10%
                }
            }
        }
        
        # Save the new configuration
        try:
            with open(CONFIG_FILE, 'w') as f:
                json.dump(config, f, indent=2)
            logger.info("Created new monetization configuration")
        except Exception as e:
            logger.error(f"Error creating monetization configuration: {e}")
        
        return config
    
    def _save_config(self):
        """Save current monetization configuration"""
        try:
            self.config["updated_at"] = datetime.utcnow().isoformat()
            with open(CONFIG_FILE, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving monetization configuration: {e}")
    
    def create_nft_metadata(self, name, asset_type, description, creator, attributes=None):
        """Create NFT metadata with monetization DNA embedded"""
        try:
            # Generate a unique ID
            asset_id = str(uuid.uuid4())
            
            # Determine royalty settings
            royalty_settings = self.config["royalty_settings"]
            
            # Create metadata
            metadata = {
                "id": asset_id,
                "name": name,
                "asset_type": asset_type,
                "description": description,
                "creator": creator,
                "created_at": datetime.utcnow().isoformat(),
                "attributes": attributes or {},
                "monetization_dna": {
                    "royalty": {
                        "creator_royalty": royalty_settings["default_creator_royalty"],
                        "platform_fee": royalty_settings["default_platform_fee"],
                        "dao_treasury": royalty_settings["default_dao_treasury"]
                    },
                    "yield_profile": self.config["token_types"].get(
                        asset_type, {"yield_profile": "standard"}
                    )["yield_profile"],
                    "revenue_streams": [
                        "license",
                        "usage_fees",
                        "secondary_sales"
                    ],
                    "token_economics": {
                        "initial_value": 10.0,  # Example value
                        "token_type": asset_type,
                        "yield_mechanism": "auto-compound"
                    }
                }
            }
            
            # Save metadata to file
            metadata_path = os.path.join(NFT_DIR, f"{asset_id}.json")
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            # Add to storefront
            try:
                with open(STOREFRONT_FILE, 'r') as f:
                    storefront = json.load(f)
                
                storefront_entry = {
                    "id": asset_id,
                    "name": name,
                    "asset_type": asset_type,
                    "creator": creator,
                    "created_at": metadata["created_at"],
                    "metadata_path": metadata_path
                }
                
                storefront["assets"].append(storefront_entry)
                storefront["updated_at"] = datetime.utcnow().isoformat()
                
                with open(STOREFRONT_FILE, 'w') as f:
                    json.dump(storefront, f, indent=2)
            except Exception as e:
                logger.error(f"Error updating storefront: {e}")
            
            logger.info(f"Created NFT metadata for {name} ({asset_id})")
            
            return {
                "id": asset_id,
                "name": name,
                "asset_type": asset_type,
                "metadata_path": metadata_path,
                "status": "created"
            }
            
        except Exception as e:
            logger.error(f"Error creating NFT metadata: {e}")
            return {"error": str(e)}
    
    def mint_agent_nft(self, agent_name, agent_type, description, capabilities=None):
        """Mint an agent as an NFT with monetization features"""
        try:
            # Create extended attributes for agent NFT
            attributes = {
                "agent_type": agent_type,
                "capabilities": capabilities or ["general_assistance"],
                "agent_version": "1.0",
                "intelligence_level": "adaptive",
                "compatibility": ["ScrollChain", "External APIs", "Autonomous Execution"]
            }
            
            # Create NFT metadata
            nft_result = self.create_nft_metadata(
                name=f"{agent_name} Agent",
                asset_type="agent_token",
                description=description,
                creator="ScrollChain",
                attributes=attributes
            )
            
            if "error" in nft_result:
                return nft_result
            
            # Register a transaction
            self.register_transaction(
                transaction_type="mint",
                amount=0,  # No immediate financial transaction
                description=f"Minted agent NFT: {agent_name}",
                metadata={
                    "agent_name": agent_name,
                    "nft_id": nft_result["id"]
                }
            )
            
            return {
                "agent_name": agent_name,
                "nft_id": nft_result["id"],
                "status": "minted",
                "metadata_path": nft_result["metadata_path"]
            }
            
        except Exception as e:
            logger.error(f"Error minting agent NFT: {e}")
            return {"error": str(e)}
    
    def register_transaction(self, transaction_type, amount, description="", metadata=None):
        """Register a monetized transaction in the system"""
        try:
            # Create transaction record
            transaction = {
                "id": str(uuid.uuid4()),
                "type": transaction_type,
                "amount": amount,
                "description": description,
                "metadata": metadata or {},
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Load transaction log
            try:
                with open(TRANSACTION_LOG, 'r') as f:
                    transaction_log = json.load(f)
            except Exception:
                transaction_log = {"transactions": [], "created_at": datetime.utcnow().isoformat()}
            
            # Add transaction and save
            transaction_log["transactions"].append(transaction)
            transaction_log["updated_at"] = datetime.utcnow().isoformat()
            
            with open(TRANSACTION_LOG, 'w') as f:
                json.dump(transaction_log, f, indent=2)
            
            logger.info(f"Registered transaction: {transaction_type} for {amount}")
            
            return {
                "transaction_id": transaction["id"],
                "type": transaction_type,
                "amount": amount,
                "status": "registered"
            }
            
        except Exception as e:
            logger.error(f"Error registering transaction: {e}")
            return {"error": str(e)}
    
    def calculate_yield(self, principal, asset_type, time_period_days):
        """Calculate yield for a given asset type and time period"""
        try:
            # Get yield rate based on asset type
            token_type = self.config["token_types"].get(asset_type, {"yield_profile": "standard"})
            yield_profile = token_type["yield_profile"]
            
            # Get base yield rate
            if yield_profile == "premium":
                annual_rate = self.config["yield_rates"]["premium_rate"]
            elif yield_profile == "governance":
                annual_rate = self.config["yield_rates"]["base_rate"] + self.config["yield_rates"]["dao_governance_boost"]
            else:
                annual_rate = self.config["yield_rates"]["base_rate"]
            
            # Convert annual rate to daily
            daily_rate = annual_rate / 365.0
            
            # Calculate yield
            earned_yield = principal * (daily_rate / 100.0) * time_period_days
            
            return {
                "principal": principal,
                "asset_type": asset_type,
                "yield_profile": yield_profile,
                "annual_rate": annual_rate,
                "time_period_days": time_period_days,
                "earned_yield": earned_yield
            }
            
        except Exception as e:
            logger.error(f"Error calculating yield: {e}")
            return {"error": str(e)}
    
    def get_config(self):
        """Get the current monetization configuration"""
        return self.config
    
    def update_config(self, new_config):
        """Update the monetization configuration"""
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

# Create a singleton instance
monetization_service = MonetizationService()