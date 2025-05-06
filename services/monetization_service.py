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

# Ensure logs and vaults directories exist
LOGS_DIR = "logs"
VAULTS_DIR = "vaults"
MARKETPLACE_DIR = "marketplace"

os.makedirs(LOGS_DIR, exist_ok=True)
os.makedirs(VAULTS_DIR, exist_ok=True)
os.makedirs(MARKETPLACE_DIR, exist_ok=True)
os.makedirs(os.path.join(MARKETPLACE_DIR, "agents"), exist_ok=True)

# Monetization config file
MONETIZATION_CONFIG = os.path.join(VAULTS_DIR, "monetization.json")

class MonetizationService:
    """Layer 42: Monetization DNA Embedding Service"""
    
    def __init__(self):
        self.loaded = False
        self.config = {
            "fee_structure": {
                "transaction": 0.01,  # 1% transaction fee
                "deployment": 0.05,   # 5% deployment fee
                "agent_usage": 0.02,  # 2% agent usage fee
                "vault_storage": 0.03  # 3% vault storage fee
            },
            "yield_rates": {
                "staking": 0.08,  # 8% annual yield for staking
                "providing_liquidity": 0.12,  # 12% annual yield for providing liquidity
                "agent_deployment": 0.15  # 15% annual yield for deploying agents
            },
            "revenue_sharing": {
                "creator": 0.70,  # 70% to creator
                "platform": 0.20,  # 20% to platform
                "dao": 0.10  # 10% to DAO
            }
        }
        
        # Load or initialize monetization config
        self._load_config()
    
    def _load_config(self):
        """Load monetization configuration or create if not exists"""
        try:
            if os.path.exists(MONETIZATION_CONFIG):
                with open(MONETIZATION_CONFIG, 'r') as f:
                    self.config = json.load(f)
                logger.info("Loaded monetization configuration")
            else:
                # Initialize with default config and save
                self.config["created_at"] = datetime.utcnow().isoformat()
                self._save_config()
                logger.info("Initialized default monetization configuration")
            
            self.loaded = True
            
        except Exception as e:
            logger.exception(f"Error loading monetization config: {e}")
            self.loaded = False
    
    def _save_config(self):
        """Save current monetization configuration"""
        try:
            self.config["updated_at"] = datetime.utcnow().isoformat()
            
            with open(MONETIZATION_CONFIG, 'w') as f:
                json.dump(self.config, f, indent=2)
                
            logger.info("Saved monetization configuration")
            
        except Exception as e:
            logger.exception(f"Error saving monetization config: {e}")
    
    def create_nft_metadata(self, name, asset_type, description, creator, attributes=None):
        """Create NFT metadata with monetization DNA embedded"""
        try:
            nft_id = str(uuid.uuid4())
            
            # Create base NFT metadata
            metadata = {
                "id": nft_id,
                "name": name,
                "description": description,
                "asset_type": asset_type,
                "creator": creator,
                "created_at": datetime.utcnow().isoformat(),
                "attributes": attributes or {},
                
                # Monetization DNA (Layer 42)
                "monetization_dna": {
                    "royalty_percentage": self.config["fee_structure"]["transaction"],
                    "revenue_sharing": self.config["revenue_sharing"],
                    "yield_rate": self.config["yield_rates"].get(asset_type, 0.05),
                    "lineage_id": f"scrollchain-{str(uuid.uuid4())[:8]}",
                    "marketplace_ready": True
                }
            }
            
            # Save NFT metadata to appropriate location
            nft_path = os.path.join(MARKETPLACE_DIR, f"nft-{nft_id}.json")
            
            with open(nft_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            logger.info(f"Created NFT metadata for {name} with ID {nft_id}")
            
            return {"id": nft_id, "metadata_path": nft_path, "metadata": metadata}
            
        except Exception as e:
            logger.exception(f"Error creating NFT metadata: {e}")
            return {"error": str(e)}
    
    def mint_agent_nft(self, agent_name, agent_type, description, capabilities=None):
        """Mint an agent as an NFT with monetization features"""
        try:
            attributes = {
                "agent_type": agent_type,
                "capabilities": capabilities or ["task_execution", "monitoring"],
                "performance_tier": "standard",
                "compatible_verticals": ["all"]
            }
            
            # Create NFT metadata
            nft_result = self.create_nft_metadata(
                name=agent_name,
                asset_type="agent_deployment",
                description=description,
                creator="ScrollChain System",
                attributes=attributes
            )
            
            if "error" in nft_result:
                return nft_result
            
            # Create agent-specific JSON
            agent_data = {
                "id": nft_result["metadata"]["id"],
                "name": agent_name,
                "type": agent_type,
                "description": description,
                "capabilities": attributes["capabilities"],
                "monetization": {
                    "pricing": {
                        "one_time": 100,  # Example price
                        "subscription": 10  # Example monthly price
                    },
                    "yield_rate": nft_result["metadata"]["monetization_dna"]["yield_rate"],
                    "revenue_sharing": nft_result["metadata"]["monetization_dna"]["revenue_sharing"]
                },
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Save agent data
            agent_path = os.path.join(MARKETPLACE_DIR, "agents", f"{agent_name.lower().replace(' ', '-')}.json")
            
            with open(agent_path, 'w') as f:
                json.dump(agent_data, f, indent=2)
            
            logger.info(f"Minted agent NFT for {agent_name}")
            
            return {
                "id": nft_result["metadata"]["id"],
                "agent_name": agent_name,
                "nft_path": nft_result["metadata_path"],
                "agent_path": agent_path,
                "status": "minted"
            }
            
        except Exception as e:
            logger.exception(f"Error minting agent NFT: {e}")
            return {"error": str(e)}
    
    def register_transaction(self, transaction_type, amount, description="", metadata=None):
        """Register a monetized transaction in the system"""
        try:
            transaction_id = str(uuid.uuid4())
            
            # Calculate fees based on transaction type
            fee_percentage = self.config["fee_structure"].get(transaction_type, 0.01)
            fee_amount = amount * fee_percentage
            
            # Create transaction record
            transaction = {
                "id": transaction_id,
                "type": transaction_type,
                "amount": amount,
                "fee_percentage": fee_percentage,
                "fee_amount": fee_amount,
                "net_amount": amount - fee_amount,
                "description": description,
                "metadata": metadata or {},
                "timestamp": datetime.utcnow().isoformat(),
                "status": "processed"
            }
            
            # Apply revenue sharing
            revenue_sharing = {}
            for party, share in self.config["revenue_sharing"].items():
                revenue_sharing[party] = fee_amount * share
            
            transaction["revenue_sharing"] = revenue_sharing
            
            # Save transaction
            # TODO: In a real system, this would go to a database
            # For now we'll save to a JSON file
            transactions_file = os.path.join(LOGS_DIR, "transactions.json")
            
            if os.path.exists(transactions_file):
                with open(transactions_file, 'r') as f:
                    try:
                        transactions = json.load(f)
                    except json.JSONDecodeError:
                        transactions = {"transactions": []}
            else:
                transactions = {"transactions": []}
            
            transactions["transactions"].append(transaction)
            
            with open(transactions_file, 'w') as f:
                json.dump(transactions, f, indent=2)
            
            logger.info(f"Registered {transaction_type} transaction with ID {transaction_id}")
            
            return {
                "id": transaction_id,
                "amount": amount,
                "fee_amount": fee_amount,
                "status": "processed"
            }
            
        except Exception as e:
            logger.exception(f"Error registering transaction: {e}")
            return {"error": str(e)}
    
    def calculate_yield(self, principal, asset_type, time_period_days):
        """Calculate yield for a given asset type and time period"""
        try:
            # Get the yield rate for the asset type
            annual_rate = self.config["yield_rates"].get(asset_type, 0.05)
            
            # Calculate yield
            daily_rate = annual_rate / 365
            yield_amount = principal * daily_rate * time_period_days
            
            return {
                "principal": principal,
                "annual_rate": annual_rate,
                "daily_rate": daily_rate,
                "days": time_period_days,
                "yield_amount": yield_amount,
                "total_value": principal + yield_amount
            }
            
        except Exception as e:
            logger.exception(f"Error calculating yield: {e}")
            return {"error": str(e)}
    
    def get_config(self):
        """Get the current monetization configuration"""
        return self.config
    
    def update_config(self, new_config):
        """Update the monetization configuration"""
        try:
            # Merge the new config with the existing one
            for category, values in new_config.items():
                if category in self.config and isinstance(values, dict):
                    self.config[category].update(values)
                else:
                    self.config[category] = values
            
            self._save_config()
            
            return {"status": "updated", "config": self.config}
            
        except Exception as e:
            logger.exception(f"Error updating monetization config: {e}")
            return {"error": str(e)}

# Create a singleton instance
monetization_service = MonetizationService()