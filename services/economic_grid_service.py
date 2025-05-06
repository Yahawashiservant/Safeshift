"""
ScrollChain Multi-Agent Economics Grid (Layer 43)
Implements economic interactions between agents, yield computation, and marketplace functions
"""
import os
import json
import logging
import random
import uuid
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EconomicGridService:
    """Layer 43: Multi-Agent Economics Grid Service"""
    
    def __init__(self):
        """Initialize the economic grid service"""
        self.data_dir = os.path.join("data")
        self.logs_dir = os.path.join("logs", "econ")
        self.agent_states = {}
        self.market_conditions = {}
        self.economic_ledger = {}
        
        # Ensure directory structure exists
        self._ensure_directories()
        
        # Initialize economic data
        self._initialize_files()
        
        # Load ledger
        self._load_ledger()
        
        logger.info("Multi-Agent Economics Grid initialized.")
    
    def _ensure_directories(self):
        """Ensure required directories exist"""
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.logs_dir, exist_ok=True)
        os.makedirs(os.path.join("logs", "agents"), exist_ok=True)
    
    def _initialize_files(self):
        """Initialize economic files if they don't exist"""
        # Initialize economic ledger
        ledger_file = os.path.join(self.data_dir, "economic_ledger.json")
        if not os.path.exists(ledger_file):
            initial_ledger = {
                "version": "1.0",
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
                "transactions": [],
                "balance_sheet": {
                    "platform": 1000.0,
                    "dao_treasury": 500.0,
                    "reward_pool": 250.0
                },
                "vertical_stats": {
                    "realm-solar": {
                        "total_value": 0.0,
                        "transaction_count": 0,
                        "active_agents": 0
                    },
                    "realm-construction": {
                        "total_value": 0.0,
                        "transaction_count": 0,
                        "active_agents": 0
                    },
                    "realm-finance": {
                        "total_value": 0.0,
                        "transaction_count": 0,
                        "active_agents": 0
                    },
                    "realm-health": {
                        "total_value": 0.0,
                        "transaction_count": 0,
                        "active_agents": 0
                    },
                    "realm-mint": {
                        "total_value": 0.0,
                        "transaction_count": 0,
                        "active_agents": 0
                    },
                    "realm-core": {
                        "total_value": 0.0,
                        "transaction_count": 0,
                        "active_agents": 0
                    }
                }
            }
            with open(ledger_file, 'w') as f:
                json.dump(initial_ledger, f, indent=2)
            logger.info("Initialized economic ledger")
        
        # Initialize market conditions
        market_file = os.path.join(self.data_dir, "market_conditions.json")
        if not os.path.exists(market_file):
            initial_conditions = {
                "updated_at": datetime.utcnow().isoformat(),
                "global": {
                    "demand": 0.65,
                    "risk": 0.35,
                    "liquidity": 0.70,
                    "growth_rate": 0.05
                },
                "verticals": {
                    "realm-solar": {
                        "demand": 0.75,
                        "risk": 0.40,
                        "liquidity": 0.65,
                        "growth_rate": 0.08
                    },
                    "realm-construction": {
                        "demand": 0.60,
                        "risk": 0.45,
                        "liquidity": 0.55,
                        "growth_rate": 0.04
                    },
                    "realm-finance": {
                        "demand": 0.70,
                        "risk": 0.50,
                        "liquidity": 0.80,
                        "growth_rate": 0.06
                    },
                    "realm-health": {
                        "demand": 0.65,
                        "risk": 0.30,
                        "liquidity": 0.60,
                        "growth_rate": 0.05
                    },
                    "realm-mint": {
                        "demand": 0.80,
                        "risk": 0.40,
                        "liquidity": 0.75,
                        "growth_rate": 0.09
                    },
                    "realm-core": {
                        "demand": 0.60,
                        "risk": 0.25,
                        "liquidity": 0.85,
                        "growth_rate": 0.03
                    }
                }
            }
            with open(market_file, 'w') as f:
                json.dump(initial_conditions, f, indent=2)
            self.market_conditions = initial_conditions
            logger.info("Initialized market conditions")
        else:
            # Load market conditions
            try:
                with open(market_file, 'r') as f:
                    self.market_conditions = json.load(f)
            except Exception as e:
                logger.error(f"Error loading market conditions: {str(e)}")
                self.market_conditions = {}
        
        # Initialize agent status file
        agent_status_file = os.path.join("logs", "agents", "status.json")
        if not os.path.exists(agent_status_file):
            initial_status = {
                "updated_at": datetime.utcnow().isoformat(),
                "agents": {
                    "VaultBot": {
                        "status": "active",
                        "verticals": ["realm-core"],
                        "last_action": datetime.utcnow().isoformat(),
                        "transactions": 0
                    },
                    "BitForceBot": {
                        "status": "active",
                        "verticals": ["realm-solar", "realm-construction"],
                        "last_action": datetime.utcnow().isoformat(),
                        "transactions": 0
                    },
                    "ShapeBot": {
                        "status": "active",
                        "verticals": ["realm-mint"],
                        "last_action": datetime.utcnow().isoformat(),
                        "transactions": 0
                    },
                    "ScrollYieldAgent": {
                        "status": "active",
                        "verticals": ["realm-finance"],
                        "last_action": datetime.utcnow().isoformat(),
                        "transactions": 0
                    },
                    "TokenScribe": {
                        "status": "active",
                        "verticals": ["realm-core", "realm-mint"],
                        "last_action": datetime.utcnow().isoformat(),
                        "transactions": 0
                    },
                    "HealerBot": {
                        "status": "active",
                        "verticals": ["realm-health"],
                        "last_action": datetime.utcnow().isoformat(),
                        "transactions": 0
                    }
                }
            }
            with open(agent_status_file, 'w') as f:
                json.dump(initial_status, f, indent=2)
            self.agent_states = initial_status
            logger.info("Initialized agent status")
        else:
            # Load agent states
            try:
                with open(agent_status_file, 'r') as f:
                    self.agent_states = json.load(f)
            except Exception as e:
                logger.error(f"Error loading agent states: {str(e)}")
                self.agent_states = {}
    
    def _load_ledger(self):
        """Load the economic ledger"""
        ledger_file = os.path.join(self.data_dir, "economic_ledger.json")
        try:
            if os.path.exists(ledger_file):
                with open(ledger_file, 'r') as f:
                    self.economic_ledger = json.load(f)
                logger.info("Loaded economic ledger")
            else:
                logger.warning("Economic ledger file not found. Creating a new one.")
                self._initialize_files()
        except Exception as e:
            logger.error(f"Error loading economic ledger: {str(e)}")
            self._initialize_files()
    
    def _save_ledger(self):
        """Save the current ledger"""
        ledger_file = os.path.join(self.data_dir, "economic_ledger.json")
        try:
            self.economic_ledger["updated_at"] = datetime.utcnow().isoformat()
            with open(ledger_file, 'w') as f:
                json.dump(self.economic_ledger, f, indent=2)
            logger.debug("Economic ledger saved")
        except Exception as e:
            logger.error(f"Error saving economic ledger: {str(e)}")
    
    def _save_market_conditions(self):
        """Save current market conditions"""
        market_file = os.path.join(self.data_dir, "market_conditions.json")
        try:
            self.market_conditions["updated_at"] = datetime.utcnow().isoformat()
            with open(market_file, 'w') as f:
                json.dump(self.market_conditions, f, indent=2)
            logger.debug("Market conditions saved")
        except Exception as e:
            logger.error(f"Error saving market conditions: {str(e)}")
    
    def _save_agent_states(self):
        """Save current agent states"""
        agent_status_file = os.path.join("logs", "agents", "status.json")
        try:
            self.agent_states["updated_at"] = datetime.utcnow().isoformat()
            with open(agent_status_file, 'w') as f:
                json.dump(self.agent_states, f, indent=2)
            logger.debug("Agent states saved")
        except Exception as e:
            logger.error(f"Error saving agent states: {str(e)}")
    
    def _log_economic_event(self, event):
        """Log an economic event"""
        event_file = os.path.join(self.logs_dir, f"event-{int(datetime.utcnow().timestamp())}.json")
        try:
            with open(event_file, 'w') as f:
                json.dump(event, f, indent=2)
            logger.debug(f"Logged economic event: {event.get('event_type', 'unknown')}")
            
            # Also append to ticks.json
            ticks_file = os.path.join(self.logs_dir, "ticks.json")
            ticks = []
            if os.path.exists(ticks_file):
                try:
                    with open(ticks_file, 'r') as f:
                        ticks = json.load(f)
                except:
                    ticks = []
            
            ticks.append(event)
            
            # Keep only the last 1000 events
            if len(ticks) > 1000:
                ticks = ticks[-1000:]
            
            with open(ticks_file, 'w') as f:
                json.dump(ticks, f, indent=2)
            
        except Exception as e:
            logger.error(f"Error logging economic event: {str(e)}")
    
    def register_economic_event(self, event_type, amount, vertical, details=None, agent=None):
        """Register an economic event in the ledger"""
        now = datetime.utcnow()
        
        if details is None:
            details = {}
        
        # Create event object
        event = {
            "id": str(uuid.uuid4()),
            "event_type": event_type,
            "amount": amount,
            "vertical": vertical,
            "timestamp": now.isoformat(),
            "details": details,
            "agent": agent
        }
        
        # Calculate distribution of value
        distribution = self._calculate_distribution(event_type, amount, vertical)
        event["distribution"] = distribution
        
        # Update ledger
        self.economic_ledger["transactions"].append(event)
        
        # Update balance sheet
        for recipient, value in distribution.items():
            if recipient in self.economic_ledger["balance_sheet"]:
                self.economic_ledger["balance_sheet"][recipient] += value
            else:
                self.economic_ledger["balance_sheet"][recipient] = value
        
        # Update vertical stats
        if vertical in self.economic_ledger["vertical_stats"]:
            self.economic_ledger["vertical_stats"][vertical]["total_value"] += amount
            self.economic_ledger["vertical_stats"][vertical]["transaction_count"] += 1
        else:
            self.economic_ledger["vertical_stats"][vertical] = {
                "total_value": amount,
                "transaction_count": 1,
                "active_agents": 0
            }
        
        # Update agent stats if provided
        if agent and agent in self.agent_states.get("agents", {}):
            self.agent_states["agents"][agent]["last_action"] = now.isoformat()
            self.agent_states["agents"][agent]["transactions"] += 1
            
            # Make sure vertical is in agent's list
            if vertical not in self.agent_states["agents"][agent]["verticals"]:
                self.agent_states["agents"][agent]["verticals"].append(vertical)
            
            # Update active agent count for vertical
            if vertical in self.economic_ledger["vertical_stats"]:
                has_agent = False
                for a, a_data in self.agent_states.get("agents", {}).items():
                    if vertical in a_data.get("verticals", []) and a_data.get("status") == "active":
                        has_agent = True
                        break
                
                if has_agent:
                    self.economic_ledger["vertical_stats"][vertical]["active_agents"] = 1
            
            # Save agent states
            self._save_agent_states()
        
        # Save ledger
        self._save_ledger()
        
        # Log event
        self._log_economic_event(event)
        
        return event
    
    def _calculate_distribution(self, event_type, amount, vertical):
        """Calculate the distribution of value across stakeholders"""
        distribution = {}
        
        # Default distribution percentages
        platform_pct = 0.05  # 5% to platform
        dao_pct = 0.10  # 10% to DAO treasury
        agent_pct = 0.15  # 15% to agent rewards
        vertical_pct = 0.70  # 70% to vertical
        
        # Adjust based on event type
        if event_type == "sale":
            platform_pct = 0.10
            dao_pct = 0.05
        elif event_type == "yield":
            dao_pct = 0.20
            agent_pct = 0.20
            vertical_pct = 0.55
        elif event_type == "mint":
            platform_pct = 0.03
            dao_pct = 0.07
            agent_pct = 0.20
            vertical_pct = 0.70
        
        # Calculate distribution
        distribution["platform"] = amount * platform_pct
        distribution["dao_treasury"] = amount * dao_pct
        distribution["reward_pool"] = amount * agent_pct
        distribution[vertical] = amount * vertical_pct
        
        return distribution
    
    def calculate_yield(self, principal, activity_type, time_period_days, market_conditions=None):
        """Calculate yield for a given activity and time period"""
        # Get current market conditions if none provided
        if market_conditions is None:
            market_conditions = self.market_conditions.get("global", {})
        
        # Base annual yield rates by activity type
        base_rates = {
            "staking": 0.05,  # 5% APY
            "liquidity": 0.08,  # 8% APY
            "governance": 0.03,  # 3% APY
            "referral": 0.12,  # 12% APY
            "content": 0.07   # 7% APY
        }
        
        # Default to a 5% APY if activity type not found
        base_rate = base_rates.get(activity_type, 0.05)
        
        # Adjust rate based on market conditions
        demand_factor = market_conditions.get("demand", 0.5) * 2  # Convert 0-1 to 0-2
        risk_factor = 1 - market_conditions.get("risk", 0.5)      # Inverse of risk
        liquidity_factor = market_conditions.get("liquidity", 0.5) * 1.5  # Convert 0-1 to 0-1.5
        
        adjusted_rate = base_rate * demand_factor * risk_factor * liquidity_factor
        
        # Calculate yield for the time period
        daily_rate = adjusted_rate / 365
        yield_amount = principal * (1 + daily_rate) ** time_period_days - principal
        
        return {
            "principal": principal,
            "activity_type": activity_type,
            "time_period_days": time_period_days,
            "annual_rate": adjusted_rate,
            "daily_rate": daily_rate,
            "yield_amount": yield_amount,
            "total_value": principal + yield_amount,
            "market_factors": {
                "demand": market_conditions.get("demand", 0.5),
                "risk": market_conditions.get("risk", 0.5),
                "liquidity": market_conditions.get("liquidity", 0.5)
            }
        }
    
    def create_bundle(self, name, items, discount_percentage=10, description=None):
        """Create a bundle of items with a discount"""
        bundle_id = f"bundle-{uuid.uuid4().hex[:8]}"
        now = datetime.utcnow()
        
        # Calculate total price and discounted price
        total_price = sum(item.get("price", 0) for item in items)
        discount_factor = 1 - (discount_percentage / 100)
        discounted_price = total_price * discount_factor
        
        bundle = {
            "id": bundle_id,
            "name": name,
            "description": description if description else f"Bundle of {len(items)} items",
            "items": items,
            "total_price": total_price,
            "discount_percentage": discount_percentage,
            "discounted_price": discounted_price,
            "created_at": now.isoformat(),
            "status": "active"
        }
        
        # Save bundle to file
        bundle_file = os.path.join(self.data_dir, f"bundle-{bundle_id}.json")
        try:
            with open(bundle_file, 'w') as f:
                json.dump(bundle, f, indent=2)
            logger.info(f"Created bundle: {bundle_id}")
        except Exception as e:
            logger.error(f"Error saving bundle: {str(e)}")
        
        # Register economic event
        self.register_economic_event(
            event_type="bundle_creation",
            amount=discounted_price,
            vertical="realm-core",
            details={
                "bundle_id": bundle_id,
                "name": name,
                "item_count": len(items),
                "discount_percentage": discount_percentage
            },
            agent="MarketplaceBot"
        )
        
        return bundle
    
    def update_market_conditions(self, demand=None, risk=None, liquidity=None):
        """Update market conditions for yield calculation"""
        if not self.market_conditions:
            logger.error("Market conditions not initialized")
            return False
        
        global_conditions = self.market_conditions.get("global", {})
        
        # Update global conditions
        if demand is not None:
            global_conditions["demand"] = max(0, min(1, demand))  # Clamp to 0-1
        
        if risk is not None:
            global_conditions["risk"] = max(0, min(1, risk))  # Clamp to 0-1
        
        if liquidity is not None:
            global_conditions["liquidity"] = max(0, min(1, liquidity))  # Clamp to 0-1
        
        # Update global conditions
        self.market_conditions["global"] = global_conditions
        
        # Save updated conditions
        self._save_market_conditions()
        
        # Log event
        event = {
            "id": str(uuid.uuid4()),
            "event_type": "market_conditions_update",
            "timestamp": datetime.utcnow().isoformat(),
            "new_conditions": global_conditions
        }
        self._log_economic_event(event)
        
        return True
    
    def register_agent_transaction(self, agent_name, action_type, vertical, amount=0.0, target_agent=None, details=None):
        """Register a transaction between agents or with external entities"""
        if details is None:
            details = {}
        
        now = datetime.utcnow()
        tx_id = f"agenttx-{uuid.uuid4().hex[:8]}"
        
        # Create transaction record
        transaction = {
            "id": tx_id,
            "agent": agent_name,
            "action_type": action_type,
            "vertical": vertical,
            "amount": amount,
            "target_agent": target_agent,
            "timestamp": now.isoformat(),
            "details": details
        }
        
        # Update agent states if they exist
        agents = self.agent_states.get("agents", {})
        
        if agent_name in agents:
            agents[agent_name]["last_action"] = now.isoformat()
            agents[agent_name]["transactions"] += 1
            
            # Update verticals if needed
            if vertical not in agents[agent_name]["verticals"]:
                agents[agent_name]["verticals"].append(vertical)
        
        if target_agent and target_agent in agents:
            # Also mark the target agent as active
            agents[target_agent]["last_action"] = now.isoformat()
        
        # Save agent states
        self._save_agent_states()
        
        # Log transaction as economic event
        self.register_economic_event(
            event_type=f"agent_{action_type}",
            amount=amount,
            vertical=vertical,
            details={
                "agent": agent_name,
                "target_agent": target_agent,
                "tx_id": tx_id,
                **details
            },
            agent=agent_name
        )
        
        # Save transaction to agent log file
        tx_file = os.path.join("logs", "agents", f"{tx_id}.json")
        try:
            with open(tx_file, 'w') as f:
                json.dump(transaction, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving agent transaction: {str(e)}")
        
        return transaction
    
    def simulate_marketplace_activity(self, days=30, scale=1.0):
        """Simulate marketplace activity over a time period"""
        simulation_start = datetime.utcnow()
        current_date = simulation_start
        end_date = simulation_start + timedelta(days=days)
        
        results = {
            "start_date": simulation_start.isoformat(),
            "end_date": end_date.isoformat(),
            "simulation_days": days,
            "scale_factor": scale,
            "events": [],
            "summary": {
                "total_value": 0.0,
                "event_count": 0,
                "active_agents": 0,
                "active_verticals": set()
            }
        }
        
        # Get list of agents
        agents = list(self.agent_states.get("agents", {}).keys())
        
        # Get list of verticals
        verticals = [
            "realm-solar", 
            "realm-construction", 
            "realm-finance", 
            "realm-health", 
            "realm-mint", 
            "realm-core"
        ]
        
        # Event types
        event_types = ["sale", "yield", "mint", "bundle_creation", "transaction"]
        
        # Simulate each day
        while current_date < end_date:
            # Number of events this day (random)
            daily_events = int(random.randint(3, 8) * scale)
            
            for _ in range(daily_events):
                # Random event data
                event_type = random.choice(event_types)
                agent = random.choice(agents) if agents else "SystemBot"
                vertical = random.choice(verticals)
                
                # Random amount between 10 and 1000, adjusted by scale
                amount = random.uniform(10, 1000) * scale
                
                # Create event details
                details = {
                    "simulation": True,
                    "day": (current_date - simulation_start).days + 1
                }
                
                # Add additional details based on event type
                if event_type == "transaction":
                    target_agent = random.choice([a for a in agents if a != agent]) if len(agents) > 1 else None
                    details["target_agent"] = target_agent
                
                # Register the event
                event = self.register_economic_event(
                    event_type=event_type,
                    amount=amount,
                    vertical=vertical,
                    details=details,
                    agent=agent
                )
                
                # Add to results
                results["events"].append(event)
                results["summary"]["total_value"] += amount
                results["summary"]["event_count"] += 1
                results["summary"]["active_verticals"].add(vertical)
            
            # Move to next day
            current_date += timedelta(days=1)
        
        # Convert active verticals to list for JSON serialization
        results["summary"]["active_verticals"] = list(results["summary"]["active_verticals"])
        
        # Count active agents
        for agent, data in self.agent_states.get("agents", {}).items():
            if data.get("status") == "active":
                results["summary"]["active_agents"] += 1
        
        # Save simulation results
        sim_file = os.path.join(self.logs_dir, f"simulation-{int(simulation_start.timestamp())}.json")
        try:
            with open(sim_file, 'w') as f:
                json.dump(results, f, indent=2)
            logger.info(f"Saved marketplace simulation results: {sim_file}")
        except Exception as e:
            logger.error(f"Error saving simulation results: {str(e)}")
        
        return results
    
    def get_agent_stats(self, agent_name=None):
        """Get statistics for a specific agent or all agents"""
        if not self.agent_states:
            logger.error("Agent states not initialized")
            return {"error": "Agent states not initialized"}
        
        agents = self.agent_states.get("agents", {})
        
        if agent_name:
            # Return stats for specific agent
            if agent_name in agents:
                return {
                    "agent": agent_name,
                    "stats": agents[agent_name]
                }
            else:
                return {"error": f"Agent {agent_name} not found"}
        else:
            # Return stats for all agents
            return {
                "agents": agents,
                "total_agents": len(agents),
                "active_agents": sum(1 for a in agents.values() if a.get("status") == "active"),
                "updated_at": self.agent_states.get("updated_at", datetime.utcnow().isoformat())
            }
    
    def get_vertical_performance(self, vertical=None):
        """Get economic performance metrics for a specific vertical or all verticals"""
        if not self.economic_ledger:
            logger.error("Economic ledger not initialized")
            return {"error": "Economic ledger not initialized"}
        
        vertical_stats = self.economic_ledger.get("vertical_stats", {})
        
        if vertical:
            # Return stats for specific vertical
            if vertical in vertical_stats:
                # Get transaction details for this vertical
                transactions = [tx for tx in self.economic_ledger.get("transactions", []) 
                               if tx.get("vertical") == vertical]
                
                # Calculate total value, count by event type
                event_types = {}
                for tx in transactions:
                    event_type = tx.get("event_type", "unknown")
                    if event_type in event_types:
                        event_types[event_type]["count"] += 1
                        event_types[event_type]["value"] += tx.get("amount", 0)
                    else:
                        event_types[event_type] = {
                            "count": 1,
                            "value": tx.get("amount", 0)
                        }
                
                # Get active agents for this vertical
                active_agents = []
                for agent, data in self.agent_states.get("agents", {}).items():
                    if vertical in data.get("verticals", []) and data.get("status") == "active":
                        active_agents.append(agent)
                
                return {
                    "vertical": vertical,
                    "stats": vertical_stats[vertical],
                    "event_types": event_types,
                    "active_agents": active_agents,
                    "transaction_count": len(transactions),
                    "updated_at": self.economic_ledger.get("updated_at", datetime.utcnow().isoformat())
                }
            else:
                return {"error": f"Vertical {vertical} not found"}
        else:
            # Return stats for all verticals
            return {
                "verticals": vertical_stats,
                "total_value": sum(v.get("total_value", 0) for v in vertical_stats.values()),
                "total_transactions": sum(v.get("transaction_count", 0) for v in vertical_stats.values()),
                "updated_at": self.economic_ledger.get("updated_at", datetime.utcnow().isoformat())
            }
    
    def get_economic_summary(self):
        """Get a comprehensive summary of economic activity"""
        if not self.economic_ledger:
            logger.error("Economic ledger not initialized")
            return {"error": "Economic ledger not initialized"}
        
        # Get transactions from the past 30 days
        now = datetime.utcnow()
        thirty_days_ago = now - timedelta(days=30)
        
        recent_transactions = []
        for tx in self.economic_ledger.get("transactions", []):
            try:
                tx_time = datetime.fromisoformat(tx.get("timestamp", ""))
                if tx_time >= thirty_days_ago:
                    recent_transactions.append(tx)
            except:
                pass  # Skip transactions with invalid timestamps
        
        # Calculate summary statistics
        total_value = sum(tx.get("amount", 0) for tx in recent_transactions)
        
        # Group by event type
        event_types = {}
        for tx in recent_transactions:
            event_type = tx.get("event_type", "unknown")
            if event_type in event_types:
                event_types[event_type]["count"] += 1
                event_types[event_type]["value"] += tx.get("amount", 0)
            else:
                event_types[event_type] = {
                    "count": 1,
                    "value": tx.get("amount", 0)
                }
        
        # Group by vertical
        verticals = {}
        for tx in recent_transactions:
            vertical = tx.get("vertical", "unknown")
            if vertical in verticals:
                verticals[vertical]["count"] += 1
                verticals[vertical]["value"] += tx.get("amount", 0)
            else:
                verticals[vertical] = {
                    "count": 1,
                    "value": tx.get("amount", 0)
                }
        
        # Group by agent
        agents = {}
        for tx in recent_transactions:
            agent = tx.get("agent", "unknown")
            if agent in agents:
                agents[agent]["count"] += 1
                agents[agent]["value"] += tx.get("amount", 0)
            else:
                agents[agent] = {
                    "count": 1,
                    "value": tx.get("amount", 0)
                }
        
        # Get current balance sheet
        balance_sheet = self.economic_ledger.get("balance_sheet", {})
        
        return {
            "period": {
                "start": thirty_days_ago.isoformat(),
                "end": now.isoformat(),
                "days": 30
            },
            "transactions": {
                "total": len(recent_transactions),
                "value": total_value,
                "by_type": event_types
            },
            "verticals": verticals,
            "agents": agents,
            "balance_sheet": balance_sheet,
            "updated_at": datetime.utcnow().isoformat()
        }