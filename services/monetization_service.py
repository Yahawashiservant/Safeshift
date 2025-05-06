"""
ScrollChain Monetization DNA Embedding (Layer 42)
Implements NFT revenue tracking, royalty structures, and monetization profiles
"""
import os
import json
import logging
import hashlib
import uuid
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MonetizationService:
    """Layer 42: Monetization DNA Embedding Service"""
    
    def __init__(self):
        """Initialize the monetization service"""
        self.vaults_dir = os.path.join("vaults")
        self.genomes_dir = os.path.join(self.vaults_dir, "genomes")
        self.minted_nfts = {}
        self.revenue_profiles = {}
        self.yield_tokens = {}
        
        # Ensure directory structure exists
        self._ensure_directories()
        
        # Load or initialize monetization data
        self._load_monetization_data()
        
        logger.info("Monetization DNA Embedding Service initialized.")
    
    def _ensure_directories(self):
        """Ensure required directories exist"""
        os.makedirs(self.vaults_dir, exist_ok=True)
        os.makedirs(self.genomes_dir, exist_ok=True)
        os.makedirs(os.path.join(self.vaults_dir, "revenue-dna"), exist_ok=True)
        os.makedirs(os.path.join(self.vaults_dir, "nfts"), exist_ok=True)
        os.makedirs(os.path.join(self.vaults_dir, "tokens"), exist_ok=True)
        os.makedirs(os.path.join(self.vaults_dir, "tokens", "generated"), exist_ok=True)
        
        # Ensure realm directories exist
        for realm in ["realm-solar", "realm-construction", "realm-finance", 
                     "realm-health", "realm-mint", "realm-core"]:
            os.makedirs(os.path.join(self.vaults_dir, realm), exist_ok=True)
            os.makedirs(os.path.join(self.vaults_dir, realm, "tokens"), exist_ok=True)
    
    def _load_monetization_data(self):
        """Load existing monetization data or initialize defaults"""
        meta_file = os.path.join(self.vaults_dir, "nfts", "meta.json")
        genome_index_file = os.path.join(self.genomes_dir, "genome_index.json")
        revenue_file = os.path.join(self.vaults_dir, "revenue-signatures.json")
        
        try:
            # Load NFT metadata
            if os.path.exists(meta_file):
                with open(meta_file, 'r') as f:
                    self.minted_nfts = json.load(f)
                logger.info(f"Loaded {len(self.minted_nfts)} NFT metadata records.")
            else:
                self._initialize_nft_metadata()
            
            # Load genome index
            if os.path.exists(genome_index_file):
                with open(genome_index_file, 'r') as f:
                    self.genome_index = json.load(f)
                logger.info(f"Loaded genome index with {len(self.genome_index.get('genomes', {}))} entries.")
            else:
                self._initialize_genome_index()
            
            # Load revenue signatures
            if os.path.exists(revenue_file):
                with open(revenue_file, 'r') as f:
                    self.revenue_profiles = json.load(f)
                logger.info(f"Loaded {len(self.revenue_profiles.get('profiles', {}))} revenue profiles.")
            else:
                self._initialize_revenue_signatures()
                
        except Exception as e:
            logger.error(f"Error loading monetization data: {str(e)}")
            self._initialize_nft_metadata()
            self._initialize_genome_index()
            self._initialize_revenue_signatures()
    
    def _initialize_nft_metadata(self):
        """Initialize default NFT metadata"""
        self.minted_nfts = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "nfts": {}
        }
        self._save_nft_metadata()
        logger.info("Initialized NFT metadata.")
    
    def _initialize_genome_index(self):
        """Initialize default genome index"""
        self.genome_index = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "genomes": {}
        }
        self._save_genome_index()
        logger.info("Initialized genome index.")
    
    def _initialize_revenue_signatures(self):
        """Initialize default revenue signatures"""
        self.revenue_profiles = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "profiles": {
                "default": {
                    "royalty_percentage": 5.0,
                    "platform_fee": 2.5,
                    "creator_share": 85.0,
                    "dao_share": 7.5,
                    "revenue_streams": ["sales", "licensing"],
                    "created_at": datetime.utcnow().isoformat()
                }
            }
        }
        self._save_revenue_signatures()
        logger.info("Initialized revenue signatures.")
    
    def _save_nft_metadata(self):
        """Save NFT metadata to file"""
        meta_file = os.path.join(self.vaults_dir, "nfts", "meta.json")
        try:
            with open(meta_file, 'w') as f:
                json.dump(self.minted_nfts, f, indent=2)
            logger.debug("NFT metadata saved.")
        except Exception as e:
            logger.error(f"Error saving NFT metadata: {str(e)}")
    
    def _save_genome_index(self):
        """Save genome index to file"""
        genome_index_file = os.path.join(self.genomes_dir, "genome_index.json")
        try:
            with open(genome_index_file, 'w') as f:
                json.dump(self.genome_index, f, indent=2)
            logger.debug("Genome index saved.")
        except Exception as e:
            logger.error(f"Error saving genome index: {str(e)}")
    
    def _save_revenue_signatures(self):
        """Save revenue signatures to file"""
        revenue_file = os.path.join(self.vaults_dir, "revenue-signatures.json")
        try:
            with open(revenue_file, 'w') as f:
                json.dump(self.revenue_profiles, f, indent=2)
            logger.debug("Revenue signatures saved.")
        except Exception as e:
            logger.error(f"Error saving revenue signatures: {str(e)}")
    
    def generate_monetization_dna(self, nft_type, creator_id, realm, attributes=None):
        """Generate monetization DNA for an NFT or component"""
        now = datetime.utcnow().isoformat()
        seed = f"{creator_id}:{nft_type}:{realm}:{now}:{uuid.uuid4()}"
        dna_hash = hashlib.sha256(seed.encode()).hexdigest()
        
        # Create default attributes if none provided
        if attributes is None:
            attributes = {}
        
        # Get revenue profile (default or specified)
        profile_name = attributes.get("revenue_profile", "default")
        revenue_profile = self.revenue_profiles.get("profiles", {}).get(profile_name, self.revenue_profiles.get("profiles", {}).get("default"))
        
        # Generate DNA structure
        dna = {
            "id": f"dna-{dna_hash[:12]}",
            "creator_id": creator_id,
            "nft_type": nft_type,
            "realm": realm,
            "created_at": now,
            "dna_hash": dna_hash,
            "royalty": {
                "creator_royalty": revenue_profile.get("royalty_percentage", 5.0),
                "platform_fee": revenue_profile.get("platform_fee", 2.5),
                "dao_treasury": revenue_profile.get("dao_share", 7.5)
            },
            "revenue_streams": revenue_profile.get("revenue_streams", ["sales", "licensing"]),
            "ownership_lineage": [
                {
                    "owner_id": creator_id,
                    "acquired_at": now,
                    "acquisition_type": "creation"
                }
            ],
            "usage_rights": attributes.get("usage_rights", "standard"),
            "transferable": attributes.get("transferable", True),
            "resellable": attributes.get("resellable", True),
            "pricing": {
                "initial_value": attributes.get("initial_value", 100.0),
                "currency": attributes.get("currency", "USD"),
                "pricing_model": attributes.get("pricing_model", "fixed")
            },
            "verification": {
                "verified": True,
                "verification_date": now,
                "verifier": "scrollchain_monetization_service"
            }
        }
        
        # Add yield properties if specified
        if "yield_rate" in attributes:
            dna["yield"] = {
                "rate": attributes.get("yield_rate", 0.0),
                "compounding": attributes.get("yield_compounding", False),
                "yield_frequency": attributes.get("yield_frequency", "monthly"),
                "yield_currency": attributes.get("yield_currency", "ScrollToken")
            }
        
        # Save DNA to genome store
        genome_file = os.path.join(self.genomes_dir, f"{dna['id']}.json")
        try:
            with open(genome_file, 'w') as f:
                json.dump(dna, f, indent=2)
                
            # Update genome index
            self.genome_index["genomes"][dna["id"]] = {
                "creator_id": creator_id,
                "nft_type": nft_type,
                "realm": realm,
                "created_at": now,
                "dna_hash": dna_hash[:16]
            }
            self.genome_index["updated_at"] = now
            self._save_genome_index()
            
            logger.info(f"Generated monetization DNA: {dna['id']}")
        except Exception as e:
            logger.error(f"Error saving monetization DNA: {str(e)}")
        
        return dna
    
    def mint_nft(self, name, nft_type, realm, creator_id, description=None, attributes=None, cid=None):
        """Mint a new NFT with monetization DNA"""
        now = datetime.utcnow().isoformat()
        
        # Generate NFT ID if not provided
        nft_id = attributes.get("id") if attributes and "id" in attributes else f"{nft_type.lower()}-{uuid.uuid4().hex[:8]}"
        
        # Generate monetization DNA
        dna = self.generate_monetization_dna(nft_type, creator_id, realm, attributes)
        
        # Create NFT metadata
        nft = {
            "id": nft_id,
            "name": name,
            "type": nft_type,
            "realm": realm,
            "description": description if description else f"{name} - {nft_type} NFT for {realm}",
            "creator_id": creator_id,
            "created_at": now,
            "dna_id": dna["id"],
            "attributes": attributes if attributes else {},
            "cid": cid if cid else f"Qm{hashlib.sha256((nft_id + now).encode()).hexdigest()[:44]}",
            "status": "active",
            "token_uri": f"ipfs://{cid if cid else f'Qm{hashlib.sha256((nft_id + now).encode()).hexdigest()[:44]}'}"
        }
        
        # Add to NFT registry
        self.minted_nfts["nfts"][nft_id] = nft
        self.minted_nfts["updated_at"] = now
        self._save_nft_metadata()
        
        # Save individual NFT file
        nft_file = os.path.join(self.vaults_dir, "nfts", f"{nft_id}.json")
        try:
            with open(nft_file, 'w') as f:
                json.dump(nft, f, indent=2)
            logger.info(f"Minted NFT: {nft_id}")
        except Exception as e:
            logger.error(f"Error saving NFT file: {str(e)}")
        
        # Create realm token reference
        realm_token_file = os.path.join(self.vaults_dir, realm, "tokens", f"{nft_id}.json")
        try:
            with open(realm_token_file, 'w') as f:
                # Create a simplified reference to the main NFT
                token_ref = {
                    "id": nft_id,
                    "name": name,
                    "type": nft_type,
                    "dna_id": dna["id"],
                    "nft_path": f"/vaults/nfts/{nft_id}.json",
                    "created_at": now
                }
                json.dump(token_ref, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving realm token reference: {str(e)}")
        
        return nft
    
    def create_revenue_profile(self, profile_name, royalty_percentage, platform_fee, dao_share, 
                              revenue_streams=None, description=None):
        """Create a new revenue profile for NFTs"""
        if revenue_streams is None:
            revenue_streams = ["sales", "licensing"]
        
        now = datetime.utcnow().isoformat()
        profile = {
            "royalty_percentage": royalty_percentage,
            "platform_fee": platform_fee,
            "creator_share": 100.0 - (royalty_percentage + platform_fee + dao_share),
            "dao_share": dao_share,
            "revenue_streams": revenue_streams,
            "description": description,
            "created_at": now
        }
        
        self.revenue_profiles["profiles"][profile_name] = profile
        self.revenue_profiles["updated_at"] = now
        self._save_revenue_signatures()
        
        logger.info(f"Created revenue profile: {profile_name}")
        return profile
    
    def generate_yield_token(self, nft_id, amount, yield_type="staking", memo=None):
        """Generate a yield token for an NFT"""
        now = datetime.utcnow().isoformat()
        token_id = f"yield-{uuid.uuid4().hex[:8]}"
        
        # Look up the NFT
        nft = self.minted_nfts.get("nfts", {}).get(nft_id)
        if not nft:
            logger.error(f"Cannot generate yield token: NFT {nft_id} not found")
            return None
        
        # Get the DNA
        dna_id = nft.get("dna_id")
        dna_file = os.path.join(self.genomes_dir, f"{dna_id}.json")
        try:
            with open(dna_file, 'r') as f:
                dna = json.load(f)
        except Exception as e:
            logger.error(f"Error loading DNA for NFT {nft_id}: {str(e)}")
            return None
        
        # Create yield token
        yield_token = {
            "id": token_id,
            "nft_id": nft_id,
            "amount": amount,
            "yield_type": yield_type,
            "generated_at": now,
            "source_dna": dna_id,
            "memo": memo,
            "status": "active",
            "distribution": {
                "creator": dna.get("royalty", {}).get("creator_royalty", 5.0) / 100 * amount,
                "platform": dna.get("royalty", {}).get("platform_fee", 2.5) / 100 * amount,
                "dao": dna.get("royalty", {}).get("dao_treasury", 7.5) / 100 * amount,
                "owner": (100 - (dna.get("royalty", {}).get("creator_royalty", 5.0) + 
                               dna.get("royalty", {}).get("platform_fee", 2.5) + 
                               dna.get("royalty", {}).get("dao_treasury", 7.5))) / 100 * amount
            }
        }
        
        # Save yield token
        yield_token_file = os.path.join(self.vaults_dir, "tokens", "generated", f"{token_id}.json")
        try:
            with open(yield_token_file, 'w') as f:
                json.dump(yield_token, f, indent=2)
            
            # Track in yield tokens registry
            if "yield_tokens" not in self.minted_nfts:
                self.minted_nfts["yield_tokens"] = {}
            
            self.minted_nfts["yield_tokens"][token_id] = {
                "nft_id": nft_id,
                "amount": amount,
                "generated_at": now
            }
            
            self.minted_nfts["updated_at"] = now
            self._save_nft_metadata()
            
            logger.info(f"Generated yield token {token_id} for NFT {nft_id}")
        except Exception as e:
            logger.error(f"Error saving yield token: {str(e)}")
            return None
        
        return yield_token
    
    def record_transaction(self, nft_id, transaction_type, amount, from_id=None, to_id=None, memo=None):
        """Record a transaction involving an NFT"""
        now = datetime.utcnow().isoformat()
        tx_id = f"tx-{uuid.uuid4().hex[:12]}"
        
        # Look up the NFT
        nft = self.minted_nfts.get("nfts", {}).get(nft_id)
        if not nft:
            logger.error(f"Cannot record transaction: NFT {nft_id} not found")
            return None
        
        # Get the DNA
        dna_id = nft.get("dna_id")
        dna_file = os.path.join(self.genomes_dir, f"{dna_id}.json")
        try:
            with open(dna_file, 'r') as f:
                dna = json.load(f)
        except Exception as e:
            logger.error(f"Error loading DNA for NFT {nft_id}: {str(e)}")
            return None
        
        # Create transaction record
        transaction = {
            "id": tx_id,
            "nft_id": nft_id,
            "transaction_type": transaction_type,
            "amount": amount,
            "from_id": from_id,
            "to_id": to_id,
            "timestamp": now,
            "memo": memo,
            "distribution": {}
        }
        
        # Calculate revenue distribution based on DNA
        if transaction_type in ["sale", "resale", "license", "royalty"]:
            creator_share = dna.get("royalty", {}).get("creator_royalty", 5.0) / 100 * amount
            platform_share = dna.get("royalty", {}).get("platform_fee", 2.5) / 100 * amount
            dao_share = dna.get("royalty", {}).get("dao_treasury", 7.5) / 100 * amount
            owner_share = amount - (creator_share + platform_share + dao_share)
            
            transaction["distribution"] = {
                "creator": creator_share,
                "platform": platform_share,
                "dao": dao_share,
                "owner": owner_share
            }
        
        # Update NFT transaction history
        if "transactions" not in nft:
            nft["transactions"] = []
        
        nft["transactions"].append(tx_id)
        self.minted_nfts["updated_at"] = now
        self._save_nft_metadata()
        
        # Save individual NFT file with updated transaction history
        nft_file = os.path.join(self.vaults_dir, "nfts", f"{nft_id}.json")
        try:
            # Make sure we grab latest version with any other changes
            if os.path.exists(nft_file):
                with open(nft_file, 'r') as f:
                    current_nft = json.load(f)
                
                if "transactions" not in current_nft:
                    current_nft["transactions"] = []
                
                current_nft["transactions"].append(tx_id)
                
                with open(nft_file, 'w') as f:
                    json.dump(current_nft, f, indent=2)
        except Exception as e:
            logger.error(f"Error updating NFT file: {str(e)}")
        
        # Save transaction record
        tx_file = os.path.join(self.vaults_dir, "tokens", f"{tx_id}.json")
        try:
            with open(tx_file, 'w') as f:
                json.dump(transaction, f, indent=2)
            logger.info(f"Recorded transaction {tx_id} for NFT {nft_id}")
        except Exception as e:
            logger.error(f"Error saving transaction: {str(e)}")
            return None
        
        # Update ownership lineage if this is a transfer
        if transaction_type in ["sale", "transfer", "gift"] and to_id:
            try:
                # Update the DNA file with new ownership
                dna["ownership_lineage"].append({
                    "owner_id": to_id,
                    "acquired_at": now,
                    "acquisition_type": transaction_type,
                    "transaction_id": tx_id
                })
                
                # Save updated DNA
                with open(dna_file, 'w') as f:
                    json.dump(dna, f, indent=2)
                logger.info(f"Updated ownership lineage for NFT {nft_id}")
            except Exception as e:
                logger.error(f"Error updating ownership lineage: {str(e)}")
        
        return transaction
    
    def get_nft_details(self, nft_id):
        """Get comprehensive details of an NFT including monetization DNA"""
        nft = self.minted_nfts.get("nfts", {}).get(nft_id)
        if not nft:
            logger.error(f"NFT {nft_id} not found")
            return None
        
        try:
            # Get the DNA
            dna_id = nft.get("dna_id")
            dna_file = os.path.join(self.genomes_dir, f"{dna_id}.json")
            with open(dna_file, 'r') as f:
                dna = json.load(f)
            
            # Combine NFT and DNA
            details = nft.copy()
            details["monetization_dna"] = dna
            
            # Get transaction history
            if "transactions" in nft:
                details["transaction_history"] = []
                for tx_id in nft["transactions"]:
                    tx_file = os.path.join(self.vaults_dir, "tokens", f"{tx_id}.json")
                    if os.path.exists(tx_file):
                        with open(tx_file, 'r') as f:
                            tx = json.load(f)
                        details["transaction_history"].append(tx)
            
            return details
        except Exception as e:
            logger.error(f"Error getting NFT details for {nft_id}: {str(e)}")
            return nft  # Return basic NFT info without DNA if there was an error
    
    def embed_monetization_hooks(self, component_type, component_id, realm, creator_id, attributes=None):
        """Embed monetization hooks in UI components, routes, or other assets"""
        now = datetime.utcnow().isoformat()
        
        # Generate a hook ID
        hook_id = f"hook-{component_type}-{uuid.uuid4().hex[:8]}"
        
        # Create monetization hook
        hook = {
            "id": hook_id,
            "component_type": component_type,
            "component_id": component_id,
            "realm": realm,
            "creator_id": creator_id,
            "created_at": now,
            "revenue_model": attributes.get("revenue_model", "free"),
            "pricing": {
                "base_price": attributes.get("base_price", 0.0),
                "currency": attributes.get("currency", "USD"),
                "billing_cycle": attributes.get("billing_cycle", "one-time")
            },
            "hooks": []
        }
        
        # Add specific hooks based on component type
        if component_type == "ui":
            hook["hooks"] = [
                {"event": "view", "action": "count", "revenue": 0.0},
                {"event": "interact", "action": "track", "revenue": 0.0}
            ]
            if attributes and "click_value" in attributes:
                hook["hooks"].append({
                    "event": "click", 
                    "action": "monetize", 
                    "revenue": attributes["click_value"]
                })
        elif component_type == "api":
            hook["hooks"] = [
                {"event": "call", "action": "count", "revenue": 0.0}
            ]
            if attributes and "api_call_value" in attributes:
                hook["hooks"].append({
                    "event": "call", 
                    "action": "monetize", 
                    "revenue": attributes["api_call_value"]
                })
        elif component_type == "data":
            hook["hooks"] = [
                {"event": "access", "action": "count", "revenue": 0.0},
                {"event": "download", "action": "track", "revenue": 0.0}
            ]
            if attributes and "data_access_value" in attributes:
                hook["hooks"].append({
                    "event": "access", 
                    "action": "monetize", 
                    "revenue": attributes["data_access_value"]
                })
        
        # Save hook to file
        hook_file = os.path.join(self.vaults_dir, "revenue-dna", f"{hook_id}.json")
        try:
            with open(hook_file, 'w') as f:
                json.dump(hook, f, indent=2)
            logger.info(f"Embedded monetization hook {hook_id} for {component_type} component {component_id}")
        except Exception as e:
            logger.error(f"Error saving monetization hook: {str(e)}")
            return None
        
        # Track in revenue profiles
        if "hooks" not in self.revenue_profiles:
            self.revenue_profiles["hooks"] = {}
        
        self.revenue_profiles["hooks"][hook_id] = {
            "component_type": component_type,
            "component_id": component_id,
            "realm": realm,
            "created_at": now
        }
        
        self.revenue_profiles["updated_at"] = now
        self._save_revenue_signatures()
        
        return hook
    
    def track_revenue_event(self, hook_id, event_type, user_id=None, metadata=None):
        """Track a revenue-generating event from a monetization hook"""
        now = datetime.utcnow().isoformat()
        event_id = f"event-{uuid.uuid4().hex[:12]}"
        
        # Load the hook
        hook_file = os.path.join(self.vaults_dir, "revenue-dna", f"{hook_id}.json")
        try:
            if not os.path.exists(hook_file):
                logger.error(f"Hook {hook_id} not found")
                return None
            
            with open(hook_file, 'r') as f:
                hook = json.load(f)
            
            # Find matching event hook
            event_hook = next((h for h in hook.get("hooks", []) if h.get("event") == event_type), None)
            if not event_hook:
                logger.warning(f"No matching event hook for {event_type} in hook {hook_id}")
                revenue = 0.0
            else:
                revenue = event_hook.get("revenue", 0.0)
            
            # Record event
            event = {
                "id": event_id,
                "hook_id": hook_id,
                "event_type": event_type,
                "timestamp": now,
                "user_id": user_id,
                "revenue": revenue,
                "metadata": metadata,
                "component_type": hook.get("component_type"),
                "component_id": hook.get("component_id"),
                "realm": hook.get("realm")
            }
            
            # Append event to hook's event log
            if "events" not in hook:
                hook["events"] = []
            
            hook["events"].append(event_id)
            
            # Save updated hook
            with open(hook_file, 'w') as f:
                json.dump(hook, f, indent=2)
            
            # Save individual event
            event_file = os.path.join(self.vaults_dir, "revenue-dna", f"{event_id}.json")
            with open(event_file, 'w') as f:
                json.dump(event, f, indent=2)
            
            logger.info(f"Tracked revenue event {event_id} for hook {hook_id}")
            return event
        
        except Exception as e:
            logger.error(f"Error tracking revenue event: {str(e)}")
            return None
    
    def get_revenue_stats(self, realm=None, creator_id=None, start_date=None, end_date=None):
        """Get revenue statistics for a realm, creator, or time period"""
        stats = {
            "period": {
                "start": start_date,
                "end": end_date
            },
            "filters": {
                "realm": realm,
                "creator_id": creator_id
            },
            "nft_revenue": {
                "sales": 0.0,
                "royalties": 0.0,
                "licensing": 0.0,
                "total": 0.0
            },
            "hook_revenue": {
                "ui": 0.0,
                "api": 0.0,
                "data": 0.0,
                "total": 0.0
            },
            "total_revenue": 0.0,
            "transaction_count": 0,
            "event_count": 0
        }
        
        # Collect NFT sales revenue
        for nft_id, nft in self.minted_nfts.get("nfts", {}).items():
            # Apply filters
            if realm and nft.get("realm") != realm:
                continue
            if creator_id and nft.get("creator_id") != creator_id:
                continue
            
            # Get transaction history
            if "transactions" in nft:
                for tx_id in nft["transactions"]:
                    tx_file = os.path.join(self.vaults_dir, "tokens", f"{tx_id}.json")
                    if os.path.exists(tx_file):
                        try:
                            with open(tx_file, 'r') as f:
                                tx = json.load(f)
                            
                            # Apply date filters
                            tx_date = tx.get("timestamp", "")
                            if start_date and tx_date < start_date:
                                continue
                            if end_date and tx_date > end_date:
                                continue
                            
                            # Accumulate revenue by type
                            tx_type = tx.get("transaction_type", "")
                            amount = tx.get("amount", 0.0)
                            
                            if tx_type == "sale":
                                stats["nft_revenue"]["sales"] += amount
                            elif tx_type == "royalty":
                                stats["nft_revenue"]["royalties"] += amount
                            elif tx_type == "license":
                                stats["nft_revenue"]["licensing"] += amount
                            
                            stats["transaction_count"] += 1
                        except Exception as e:
                            logger.error(f"Error processing transaction {tx_id}: {str(e)}")
        
        # Calculate NFT revenue total
        stats["nft_revenue"]["total"] = (stats["nft_revenue"]["sales"] + 
                                        stats["nft_revenue"]["royalties"] + 
                                        stats["nft_revenue"]["licensing"])
        
        # Collect hook revenue
        for hook_id in self.revenue_profiles.get("hooks", {}):
            hook_file = os.path.join(self.vaults_dir, "revenue-dna", f"{hook_id}.json")
            if os.path.exists(hook_file):
                try:
                    with open(hook_file, 'r') as f:
                        hook = json.load(f)
                    
                    # Apply filters
                    if realm and hook.get("realm") != realm:
                        continue
                    if creator_id and hook.get("creator_id") != creator_id:
                        continue
                    
                    # Calculate revenue from events
                    for event_id in hook.get("events", []):
                        event_file = os.path.join(self.vaults_dir, "revenue-dna", f"{event_id}.json")
                        if os.path.exists(event_file):
                            try:
                                with open(event_file, 'r') as f:
                                    event = json.load(f)
                                
                                # Apply date filters
                                event_date = event.get("timestamp", "")
                                if start_date and event_date < start_date:
                                    continue
                                if end_date and event_date > end_date:
                                    continue
                                
                                # Accumulate revenue by component type
                                component_type = hook.get("component_type", "")
                                revenue = event.get("revenue", 0.0)
                                
                                if component_type == "ui":
                                    stats["hook_revenue"]["ui"] += revenue
                                elif component_type == "api":
                                    stats["hook_revenue"]["api"] += revenue
                                elif component_type == "data":
                                    stats["hook_revenue"]["data"] += revenue
                                
                                stats["event_count"] += 1
                            except Exception as e:
                                logger.error(f"Error processing event {event_id}: {str(e)}")
                except Exception as e:
                    logger.error(f"Error processing hook {hook_id}: {str(e)}")
        
        # Calculate hook revenue total
        stats["hook_revenue"]["total"] = (stats["hook_revenue"]["ui"] + 
                                         stats["hook_revenue"]["api"] + 
                                         stats["hook_revenue"]["data"])
        
        # Calculate overall total
        stats["total_revenue"] = stats["nft_revenue"]["total"] + stats["hook_revenue"]["total"]
        
        return stats