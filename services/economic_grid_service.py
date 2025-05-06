"""
ScrollChain Multi-Agent Economics Grid (Layer 43)
Implements economic interactions between agents, yield computation, and marketplace functions
"""

import os
import json
import logging
import uuid
import random
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Ensure directories exist
ECONOMY_DIR = "economy"
MARKETPLACE_DIR = "marketplace"
LOGS_DIR = "logs"

os.makedirs(ECONOMY_DIR, exist_ok=True)
os.makedirs(MARKETPLACE_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

# Economy ledger file
LEDGER_FILE = os.path.join(ECONOMY_DIR, "ledger.json")
YIELD_DYNAMICS_FILE = os.path.join(ECONOMY_DIR, "yield-dynamics.json")
AGENTS_FILE = os.path.join(ECONOMY_DIR, "agents.json")

class EconomicGridService:
    """Layer 43: Multi-Agent Economics Grid Service"""
    
    def __init__(self):
        self.ledger = []
        self.yield_dynamics = {
            "base_rates": {
                "staking": 0.05,  # 5% base annual yield
                "liquidity_provision": 0.08,  # 8% base annual yield
                "content_creation": 0.03,  # 3% base annual yield
                "agent_deployment": 0.10  # 10% base annual yield
            },
            "multipliers": {
                "low_demand": 0.5,
                "medium_demand": 1.0,
                "high_demand": 1.5
            },
            "risk_factors": {
                "low_risk": 0.8,
                "medium_risk": 1.0,
                "high_risk": 1.2
            }
        }
        
        self.economic_agents = {
            "AlphaCloser": {
                "type": "sales",
                "earnings_rate": 0.07,
                "vertical": "all",
                "skills": ["negotiation", "customer_acquisition", "deal_closing"]
            },
            "VaultMintor": {
                "type": "defi",
                "earnings_rate": 0.05,
                "vertical": "finance",
                "skills": ["token_creation", "yield_farming", "liquidity_management"]
            },
            "ProphetLedger": {
                "type": "analytics",
                "earnings_rate": 0.03,
                "vertical": "all",
                "skills": ["market_prediction", "trend_analysis", "signal_detection"]
            },
            "PulseBroker": {
                "type": "health",
                "earnings_rate": 0.04,
                "vertical": "health",
                "skills": ["wellness_roi", "prevention_economics", "health_metrics"]
            },
            "SolarYielder": {
                "type": "energy",
                "earnings_rate": 0.06,
                "vertical": "solar",
                "skills": ["energy_roi", "installation_economics", "grid_monetization"]
            },
            "BuildWealth": {
                "type": "construction",
                "earnings_rate": 0.05,
                "vertical": "construction",
                "skills": ["project_roi", "material_economics", "labor_optimization"]
            }
        }
        
        # Initialize files if they don't exist
        self._initialize_files()
    
    def _initialize_files(self):
        """Initialize economic files if they don't exist"""
        # Initialize ledger
        if not os.path.exists(LEDGER_FILE):
            with open(LEDGER_FILE, 'w') as f:
                json.dump({
                    "transactions": [],
                    "created_at": datetime.utcnow().isoformat(),
                    "updated_at": datetime.utcnow().isoformat()
                }, f, indent=2)
        
        # Initialize yield dynamics
        if not os.path.exists(YIELD_DYNAMICS_FILE):
            with open(YIELD_DYNAMICS_FILE, 'w') as f:
                json.dump({
                    "yield_rates": self.yield_dynamics,
                    "market_conditions": {
                        "demand": "medium_demand",
                        "risk": "medium_risk",
                        "liquidity": 0.7
                    },
                    "last_updated": datetime.utcnow().isoformat()
                }, f, indent=2)
        
        # Initialize agents
        if not os.path.exists(AGENTS_FILE):
            with open(AGENTS_FILE, 'w') as f:
                json.dump({
                    "economic_agents": self.economic_agents,
                    "created_at": datetime.utcnow().isoformat()
                }, f, indent=2)
    
    def _load_ledger(self):
        """Load the economic ledger"""
        try:
            if os.path.exists(LEDGER_FILE):
                with open(LEDGER_FILE, 'r') as f:
                    data = json.load(f)
                    self.ledger = data.get("transactions", [])
            return self.ledger
        except Exception as e:
            logger.exception(f"Error loading ledger: {e}")
            return []
    
    def _save_ledger(self):
        """Save the current ledger"""
        try:
            with open(LEDGER_FILE, 'w') as f:
                json.dump({
                    "transactions": self.ledger,
                    "updated_at": datetime.utcnow().isoformat()
                }, f, indent=2)
        except Exception as e:
            logger.exception(f"Error saving ledger: {e}")
    
    def register_economic_event(self, event_type, amount, vertical, details=None, agent=None):
        """Register an economic event in the ledger"""
        try:
            # Load the current ledger
            self._load_ledger()
            
            # Create the economic event
            event_id = str(uuid.uuid4())
            event = {
                "id": event_id,
                "type": event_type,
                "amount": amount,
                "vertical": vertical,
                "timestamp": datetime.utcnow().isoformat(),
                "details": details or {},
                "status": "registered"
            }
            
            # Calculate yield and token distribution
            distribution = self._calculate_distribution(event_type, amount, vertical)
            event["distribution"] = distribution
            
            # Add agent attribution if provided
            if agent:
                event["agent"] = agent
            
            # Add to ledger
            self.ledger.append(event)
            self._save_ledger()
            
            logger.info(f"Registered economic event: {event_type} for {amount} in {vertical}")
            
            return {
                "id": event_id,
                "event_type": event_type,
                "amount": amount,
                "distribution": distribution,
                "status": "registered"
            }
            
        except Exception as e:
            logger.exception(f"Error registering economic event: {e}")
            return {"error": str(e)}
    
    def _calculate_distribution(self, event_type, amount, vertical):
        """Calculate the distribution of value across stakeholders"""
        distribution = {
            "creator": 0,
            "platform": 0,
            "dao": 0,
            "agents": {}
        }
        
        # Standard fee structure
        creator_share = 0.70
        platform_share = 0.20
        dao_share = 0.10
        
        # Adjust based on event type
        if event_type == "sale":
            creator_share = 0.75
            platform_share = 0.15
            dao_share = 0.10
        elif event_type == "agent_deployment":
            creator_share = 0.60
            platform_share = 0.25
            dao_share = 0.15
        elif event_type == "content_creation":
            creator_share = 0.80
            platform_share = 0.15
            dao_share = 0.05
        
        # Calculate main shares
        distribution["creator"] = amount * creator_share
        distribution["platform"] = amount * platform_share
        distribution["dao"] = amount * dao_share
        
        # Distribute among relevant economic agents
        agent_pool = distribution["platform"] * 0.25  # 25% of platform fee goes to agents
        distribution["platform"] -= agent_pool
        
        # Find agents relevant to this vertical
        relevant_agents = {
            name: agent for name, agent in self.economic_agents.items()
            if agent["vertical"] == vertical or agent["vertical"] == "all"
        }
        
        if relevant_agents:
            # Calculate share per agent
            agent_share = agent_pool / len(relevant_agents)
            
            for name, agent in relevant_agents.items():
                # Apply agent's earnings rate as a multiplier
                agent_earnings = agent_share * agent["earnings_rate"] * 20  # Scale factor
                distribution["agents"][name] = agent_earnings
        
        return distribution
    
    def calculate_yield(self, principal, activity_type, time_period_days, market_conditions=None):
        """Calculate yield for a given activity and time period"""
        try:
            # Load current yield dynamics
            if os.path.exists(YIELD_DYNAMICS_FILE):
                with open(YIELD_DYNAMICS_FILE, 'r') as f:
                    yield_data = json.load(f)
                    yield_rates = yield_data.get("yield_rates", self.yield_dynamics)
                    current_conditions = yield_data.get("market_conditions", {
                        "demand": "medium_demand",
                        "risk": "medium_risk",
                        "liquidity": 0.7
                    })
            else:
                yield_rates = self.yield_dynamics
                current_conditions = {
                    "demand": "medium_demand",
                    "risk": "medium_risk",
                    "liquidity": 0.7
                }
            
            # Use provided market conditions or current ones
            conditions = market_conditions or current_conditions
            
            # Get base rate for activity type
            base_rate = yield_rates["base_rates"].get(activity_type, 0.03)
            
            # Apply multipliers
            demand_multiplier = yield_rates["multipliers"].get(conditions["demand"], 1.0)
            risk_multiplier = yield_rates["risk_factors"].get(conditions["risk"], 1.0)
            
            # Calculate effective annual rate
            effective_annual_rate = base_rate * demand_multiplier * risk_multiplier
            
            # Convert to daily rate and calculate yield
            daily_rate = effective_annual_rate / 365
            earned_yield = principal * daily_rate * time_period_days
            
            return {
                "principal": principal,
                "activity_type": activity_type,
                "annual_rate": effective_annual_rate,
                "daily_rate": daily_rate,
                "days": time_period_days,
                "earned_yield": earned_yield,
                "total_value": principal + earned_yield,
                "market_conditions": conditions
            }
            
        except Exception as e:
            logger.exception(f"Error calculating yield: {e}")
            return {"error": str(e)}
    
    def create_bundle(self, name, items, discount_percentage=10, description=None):
        """Create a bundle of items with a discount"""
        try:
            bundle_id = str(uuid.uuid4())
            
            # Calculate total price and discounted price
            total_price = sum(item.get("price", 0) for item in items)
            discount_amount = (total_price * discount_percentage) / 100
            discounted_price = total_price - discount_amount
            
            # Create bundle object
            bundle = {
                "id": bundle_id,
                "name": name,
                "description": description or f"Bundle of {len(items)} items",
                "items": items,
                "total_price": total_price,
                "discount_percentage": discount_percentage,
                "discount_amount": discount_amount,
                "price": discounted_price,
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Save bundle to marketplace
            bundle_file = os.path.join(MARKETPLACE_DIR, f"bundle-{bundle_id}.json")
            
            with open(bundle_file, 'w') as f:
                json.dump(bundle, f, indent=2)
            
            logger.info(f"Created bundle {name} with ID {bundle_id}")
            
            return {
                "id": bundle_id,
                "name": name,
                "items_count": len(items),
                "price": discounted_price,
                "savings": discount_amount,
                "status": "created"
            }
            
        except Exception as e:
            logger.exception(f"Error creating bundle: {e}")
            return {"error": str(e)}
    
    def update_market_conditions(self, demand=None, risk=None, liquidity=None):
        """Update market conditions for yield calculation"""
        try:
            # Load current yield dynamics
            if os.path.exists(YIELD_DYNAMICS_FILE):
                with open(YIELD_DYNAMICS_FILE, 'r') as f:
                    yield_data = json.load(f)
                    current_conditions = yield_data.get("market_conditions", {
                        "demand": "medium_demand",
                        "risk": "medium_risk",
                        "liquidity": 0.7
                    })
            else:
                current_conditions = {
                    "demand": "medium_demand",
                    "risk": "medium_risk",
                    "liquidity": 0.7
                }
            
            # Update provided conditions
            if demand:
                current_conditions["demand"] = demand
            
            if risk:
                current_conditions["risk"] = risk
            
            if liquidity is not None:
                current_conditions["liquidity"] = liquidity
            
            # Save updated conditions
            if os.path.exists(YIELD_DYNAMICS_FILE):
                with open(YIELD_DYNAMICS_FILE, 'r') as f:
                    yield_data = json.load(f)
            else:
                yield_data = {
                    "yield_rates": self.yield_dynamics,
                    "market_conditions": current_conditions
                }
            
            yield_data["market_conditions"] = current_conditions
            yield_data["last_updated"] = datetime.utcnow().isoformat()
            
            with open(YIELD_DYNAMICS_FILE, 'w') as f:
                json.dump(yield_data, f, indent=2)
            
            logger.info(f"Updated market conditions: {current_conditions}")
            
            return {
                "market_conditions": current_conditions,
                "status": "updated"
            }
            
        except Exception as e:
            logger.exception(f"Error updating market conditions: {e}")
            return {"error": str(e)}
    
    def simulate_marketplace_activity(self, days=30, scale=1.0):
        """Simulate marketplace activity over a time period"""
        try:
            start_date = datetime.utcnow()
            activity_log = []
            
            verticals = ["solar", "health", "finance", "construction", "content", "general"]
            event_types = ["sale", "agent_deployment", "content_creation", "staking", "liquidity_provision"]
            
            # Simulate daily activity
            for day in range(days):
                current_date = start_date + timedelta(days=day)
                daily_events = random.randint(3, 10)  # Random number of events per day
                
                for _ in range(daily_events):
                    # Generate random event
                    event_type = random.choice(event_types)
                    vertical = random.choice(verticals)
                    amount = round(random.uniform(10, 1000) * scale, 2)
                    
                    # Simulate timestamp within the day
                    hours = random.randint(0, 23)
                    minutes = random.randint(0, 59)
                    event_time = current_date.replace(hour=hours, minute=minutes)
                    
                    # Create event details
                    event = {
                        "type": event_type,
                        "vertical": vertical,
                        "amount": amount,
                        "timestamp": event_time.isoformat(),
                        "simulated": True
                    }
                    
                    # Register the event
                    result = self.register_economic_event(
                        event_type=event_type,
                        amount=amount,
                        vertical=vertical,
                        details={"simulated": True, "simulation_day": day},
                        agent=random.choice(list(self.economic_agents.keys())) if random.random() > 0.5 else None
                    )
                    
                    activity_log.append({
                        "day": day,
                        "date": event_time.isoformat(),
                        "event": event,
                        "result": result
                    })
            
            # Log the simulation
            simulation_file = os.path.join(LOGS_DIR, f"market-simulation-{start_date.strftime('%Y%m%d%H%M%S')}.json")
            
            with open(simulation_file, 'w') as f:
                json.dump({
                    "start_date": start_date.isoformat(),
                    "days": days,
                    "scale": scale,
                    "events_count": len(activity_log),
                    "activity_log": activity_log
                }, f, indent=2)
            
            logger.info(f"Simulated {len(activity_log)} marketplace events over {days} days")
            
            return {
                "simulation_file": simulation_file,
                "events_count": len(activity_log),
                "days": days,
                "status": "completed"
            }
            
        except Exception as e:
            logger.exception(f"Error simulating marketplace activity: {e}")
            return {"error": str(e)}

# Create a singleton instance
economic_grid_service = EconomicGridService()