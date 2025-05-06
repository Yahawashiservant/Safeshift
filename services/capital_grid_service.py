"""
Scrollchain Capital Grid Service (Layer 45)
Manages the reputation-based capital grid, vaults, NFTs, and DAO governance
"""
import os
import json
import uuid
import logging
import random
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Union

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CapitalGridService:
    """Service for Layer 45: Reputation-Backed Capital Grid"""
    
    def __init__(self):
        """Initialize the capital grid service"""
        self.data_dir = os.path.join("data", "grid")
        self.nft_dir = os.path.join("vaults", "realm-nft")
        self.entities = {}
        self.reputation_cache = {}
        self.nft_registry = None
        
        # Ensure directories exist
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.nft_dir, exist_ok=True)
        
        # Load entities and NFTs if they exist
        self._load_entities()
        self._load_nft_registry()
        
        logger.info("Capital Grid Service initialized")
    
    def _load_entities(self):
        """Load entities from data files"""
        entities_file = os.path.join(self.data_dir, "entities.json")
        
        if os.path.exists(entities_file):
            try:
                with open(entities_file, 'r') as f:
                    self.entities = json.load(f)
                logger.info(f"Loaded {len(self.entities)} entities")
            except Exception as e:
                logger.error(f"Error loading entities: {e}")
                self.entities = {}
    
    def _save_entities(self):
        """Save entities to data file"""
        entities_file = os.path.join(self.data_dir, "entities.json")
        
        try:
            with open(entities_file, 'w') as f:
                json.dump(self.entities, f, indent=2)
            logger.info(f"Saved {len(self.entities)} entities")
        except Exception as e:
            logger.error(f"Error saving entities: {e}")
    
    def _load_nft_registry(self):
        """Load NFT registry from file"""
        nft_registry_file = os.path.join(self.nft_dir, "nft_registry.json")
        
        if os.path.exists(nft_registry_file):
            try:
                with open(nft_registry_file, 'r') as f:
                    self.nft_registry = json.load(f)
                logger.info(f"Loaded NFT registry with {len(self.nft_registry.get('nfts', []))} NFTs")
            except Exception as e:
                logger.error(f"Error loading NFT registry: {e}")
                self.nft_registry = {"nfts": [], "realm_counts": {}, "version": "1.0"}
        else:
            logger.warning("NFT registry file not found. Creating empty registry.")
            self.nft_registry = {"nfts": [], "realm_counts": {}, "version": "1.0"}
            self._save_nft_registry()
    
    def _save_nft_registry(self):
        """Save NFT registry to file"""
        nft_registry_file = os.path.join(self.nft_dir, "nft_registry.json")
        
        if self.nft_registry:
            self.nft_registry["updated_at"] = datetime.utcnow().isoformat()
            
            try:
                with open(nft_registry_file, 'w') as f:
                    json.dump(self.nft_registry, f, indent=2)
                logger.info(f"Saved NFT registry with {len(self.nft_registry.get('nfts', []))} NFTs")
            except Exception as e:
                logger.error(f"Error saving NFT registry: {e}")
    
    def get_all_nfts(self):
        """Get all NFTs in the registry"""
        if not self.nft_registry:
            self._load_nft_registry()
        
        if not self.nft_registry:
            return {"error": "NFT registry not available"}
        
        return self.nft_registry
    
    def create_nft(self, name, realm, purpose, attributes=None, cid=None):
        """Create a new NFT and add to registry"""
        if not self.nft_registry:
            self._load_nft_registry()
        
        # Generate NFT ID
        nft_id = f"{name.lower().replace(' ', '-')}-{str(uuid.uuid4())[:8]}"
        
        # Ensure attributes is a dictionary
        if not attributes:
            attributes = {}
        
        # Create NFT object
        nft = {
            "id": nft_id,
            "name": name,
            "realm": realm,
            "type": purpose,
            "rarity": self._calculate_rarity(attributes),
            "creator": "VaultBrain-Core",
            "created_at": datetime.utcnow().isoformat(),
            "description": f"{name} - {purpose} NFT for {realm}",
            "attributes": attributes
        }
        
        # Add CID if provided
        if cid:
            nft["image_uri"] = f"ipfs://{cid}"
        
        # Add to registry
        if "nfts" not in self.nft_registry:
            self.nft_registry["nfts"] = []
            
        self.nft_registry["nfts"].append(nft)
        
        # Update realm counts
        if "realm_counts" not in self.nft_registry:
            self.nft_registry["realm_counts"] = {}
            
        realm_counts = self.nft_registry["realm_counts"]
        realm_counts[realm] = realm_counts.get(realm, 0) + 1
        
        # Save registry
        self._save_nft_registry()
        
        return nft
    
    def _calculate_rarity(self, attributes):
        """Calculate rarity based on attributes"""
        if not attributes:
            return "common"
        
        # Calculate average attribute value
        values = [v for v in attributes.values() if isinstance(v, (int, float))]
        if not values:
            return "common"
        
        avg_value = sum(values) / len(values)
        
        # Determine rarity based on average value
        if avg_value >= 0.95:
            return "mythic"
        elif avg_value >= 0.9:
            return "legendary"
        elif avg_value >= 0.85:
            return "epic"
        elif avg_value >= 0.8:
            return "rare"
        elif avg_value >= 0.7:
            return "uncommon"
        else:
            return "common"
    
    def create_preset_nfts(self):
        """Create preset NFTs for testing"""
        if not self.nft_registry:
            self._load_nft_registry()
        
        # Check if we already have NFTs
        if self.nft_registry and len(self.nft_registry.get("nfts", [])) > 0:
            return {"message": "NFT registry already populated", "count": len(self.nft_registry.get("nfts", []))}
        
        # Create HealerBot NFT
        healer_bot = self.create_nft(
            name="HealerBot Intelligence",
            realm="realm-health",
            purpose="agent",
            attributes={
                "intelligence": 0.91,
                "healing_factor": 0.87,
                "frequency_matching": 0.92,
                "diagnostic_depth": 0.89,
                "response_time": 0.85
            }
        )
        
        # Create BitForce NFT
        bit_force = self.create_nft(
            name="BitForce Lead Intelligence",
            realm="realm-solar",
            purpose="agent",
            attributes={
                "intelligence": 0.88,
                "conversion_optimization": 0.93,
                "lead_qualification": 0.90,
                "market_analysis": 0.85,
                "response_time": 0.89
            }
        )
        
        # Create VaultGuardian NFT
        vault_guardian = self.create_nft(
            name="VaultGuardian Protocol",
            realm="realm-core",
            purpose="security",
            attributes={
                "intelligence": 0.95,
                "encryption_level": 0.98,
                "breach_detection": 0.96,
                "recovery_protocol": 0.92,
                "response_time": 0.97
            }
        )
        
        return {
            "message": "Created preset NFTs",
            "nfts": [healer_bot, bit_force, vault_guardian]
        }
    
    def get_reputation(self, entity_id):
        """Get reputation for an entity"""
        # Check cache first
        if entity_id in self.reputation_cache:
            cache_time, reputation = self.reputation_cache[entity_id]
            # Use cache if less than 1 hour old
            if datetime.utcnow() - cache_time < timedelta(hours=1):
                return reputation
        
        # Check if entity exists
        if entity_id not in self.entities:
            # Create simulated reputation for demo
            reputation = {
                "entity_id": entity_id,
                "reputation_score": random.uniform(0.5, 0.95),
                "transaction_count": random.randint(10, 100),
                "verification_level": random.choice(["basic", "verified", "endorsed"]),
                "last_updated": datetime.utcnow().isoformat()
            }
        else:
            entity = self.entities[entity_id]
            reputation = entity.get("reputation", {})
            if not reputation:
                # Generate reputation if not exists
                reputation = {
                    "entity_id": entity_id,
                    "reputation_score": random.uniform(0.5, 0.95),
                    "transaction_count": random.randint(10, 100),
                    "verification_level": random.choice(["basic", "verified", "endorsed"]),
                    "last_updated": datetime.utcnow().isoformat()
                }
                entity["reputation"] = reputation
                self._save_entities()
        
        # Update cache
        self.reputation_cache[entity_id] = (datetime.utcnow(), reputation)
        
        return reputation
    
    def simulate_capital_flow(self, days=30, initial_capital=10000, entities=None):
        """Simulate capital flow in the grid"""
        try:
            # If no entities provided, use default set
            if not entities:
                entities = {
                    "entity-001": {"name": "Solar Producer", "reputation": 0.85, "nftTier": "gold"},
                    "entity-002": {"name": "Health Provider", "reputation": 0.92, "nftTier": "platinum"},
                    "entity-003": {"name": "Construction Firm", "reputation": 0.78, "nftTier": "silver"},
                    "entity-004": {"name": "DAO Treasury", "reputation": 0.95, "nftTier": "diamond"},
                    "entity-005": {"name": "Vault Custodian", "reputation": 0.88, "nftTier": "gold"}
                }
            
            # Convert to required format if needed
            entity_nodes = {}
            for entity_id, entity_data in entities.items():
                entity_nodes[entity_id] = {
                    "id": entity_id,
                    "name": entity_data.get("name", f"Entity {entity_id}"),
                    "reputation": entity_data.get("reputation", random.uniform(0.7, 0.95)),
                    "nftTier": entity_data.get("nftTier", "silver"),
                    "capital": entity_data.get("capital", initial_capital / len(entities))
                }
            
            # Initialize flows
            flows = []
            flow_id = 1
            
            # Simulate days
            for day in range(1, days + 1):
                # Each day, create random flows between entities
                num_flows = random.randint(1, 3)  # 1-3 flows per day
                
                for _ in range(num_flows):
                    # Select random source and target
                    source_id, target_id = random.sample(list(entity_nodes.keys()), 2)
                    source = entity_nodes[source_id]
                    target = entity_nodes[target_id]
                    
                    # Calculate flow amount based on reputation
                    reputation_factor = (source["reputation"] + target["reputation"]) / 2
                    flow_amount = random.uniform(100, 500) * reputation_factor
                    
                    # Ensure source has enough capital
                    if source["capital"] < flow_amount:
                        flow_amount = source["capital"] * 0.5  # Use half of available capital
                    
                    # Apply the flow if amount is significant
                    if flow_amount > 10:
                        # Determine if flow is approved based on reputation
                        flow_status = "completed"
                        if random.random() > reputation_factor:
                            flow_status = "rejected"
                        
                        # Create flow record
                        flow = {
                            "id": f"flow-{flow_id}",
                            "source": source_id,
                            "target": target_id,
                            "amount": flow_amount,
                            "type": random.choice(["investment", "payment", "yield", "royalty"]),
                            "status": flow_status,
                            "day": day
                        }
                        flows.append(flow)
                        flow_id += 1
                        
                        # Update capital if flow completed
                        if flow_status == "completed":
                            source["capital"] -= flow_amount
                            target["capital"] += flow_amount
                
                # Daily yield generation based on capital and reputation
                for entity_id, entity in entity_nodes.items():
                    yield_rate = entity["reputation"] * 0.01  # 0.7-0.95% daily yield
                    yield_amount = entity["capital"] * yield_rate
                    entity["capital"] += yield_amount
            
            # Calculate summary statistics
            total_initial_capital = initial_capital
            total_final_capital = sum(entity["capital"] for entity in entity_nodes.values())
            total_yield_earned = total_final_capital - total_initial_capital
            growth_percentage = (total_yield_earned / total_initial_capital) * 100
            completed_flows = sum(1 for flow in flows if flow["status"] == "completed")
            rejected_flows = sum(1 for flow in flows if flow["status"] == "rejected")
            
            # Create simulation result
            result = {
                "entities": entity_nodes,
                "flows": flows,
                "days": days,
                "summary": {
                    "total_initial_capital": total_initial_capital,
                    "total_final_capital": total_final_capital,
                    "total_yield_earned": total_yield_earned,
                    "growth_percentage": growth_percentage,
                    "total_flows": len(flows),
                    "completed_flows": completed_flows,
                    "rejected_flows": rejected_flows
                }
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error in capital flow simulation: {e}")
            return {"error": str(e)}

# Create a singleton instance
capital_grid_service = CapitalGridService()