"""
ScrollChain Temporal DAO Simulation Engine (Layer 45)
Simulates time-based token, yield, and prophecy scenarios for DAO governance
"""

import os
import json
import logging
import uuid
import random
from datetime import datetime, timedelta
from services.economic_grid_service import economic_grid_service

logger = logging.getLogger(__name__)

# Ensure directories exist
LOGS_DIR = os.path.join("logs", "temporal-dao")
os.makedirs(LOGS_DIR, exist_ok=True)

# Simulation log file
SIMULATIONS_LOG = os.path.join(LOGS_DIR, "simulations.json")

class TemporalDAOService:
    """Layer 45: Temporal DAO Simulation Engine Service"""
    
    def __init__(self):
        self.simulations = []
        self.token_types = [
            "ScrollToken", "VaultCoin", "ProphecyToken", "YieldToken", 
            "AgentToken", "GovernanceToken", "RealmToken"
        ]
        self.market_scenarios = [
            "bull_market", "bear_market", "stable_market", 
            "high_volatility", "low_volatility", "recovery"
        ]
        self.dao_actions = [
            "token_issuance", "token_buyback", "increase_yield_rate", 
            "decrease_yield_rate", "add_liquidity", "remove_liquidity", 
            "agent_investment", "dao_vote", "treasury_allocation"
        ]
        
        # Initialize log file if it doesn't exist
        if not os.path.exists(SIMULATIONS_LOG):
            self._write_log({
                "simulations": [],
                "created_at": datetime.utcnow().isoformat()
            })
    
    def _write_log(self, log_data):
        """Write data to the simulations log file"""
        try:
            with open(SIMULATIONS_LOG, 'w') as f:
                json.dump(log_data, f, indent=2)
        except Exception as e:
            logger.exception(f"Error writing to simulations log: {e}")
    
    def _load_log(self):
        """Load the simulations log data"""
        try:
            if os.path.exists(SIMULATIONS_LOG):
                with open(SIMULATIONS_LOG, 'r') as f:
                    log_data = json.load(f)
                    self.simulations = log_data.get("simulations", [])
            return self.simulations
        except Exception as e:
            logger.exception(f"Error loading simulations log: {e}")
            return []
    
    def simulate_token_growth(self, token_type, initial_supply, days, market_scenario=None, actions=None):
        """Simulate token growth over time under specific market conditions and DAO actions"""
        try:
            # Generate random market scenario if none provided
            if not market_scenario:
                market_scenario = random.choice(self.market_scenarios)
            
            # Define growth rates based on market scenario
            growth_rates = {
                "bull_market": {"base": 0.02, "volatility": 0.01},  # 2% daily growth, 1% volatility
                "bear_market": {"base": -0.01, "volatility": 0.005},  # 1% daily decline, 0.5% volatility
                "stable_market": {"base": 0.003, "volatility": 0.002},  # 0.3% daily growth, 0.2% volatility
                "high_volatility": {"base": 0.005, "volatility": 0.03},  # 0.5% daily growth, 3% volatility
                "low_volatility": {"base": 0.001, "volatility": 0.001},  # 0.1% daily growth, 0.1% volatility
                "recovery": {"base": 0.015, "volatility": 0.008}  # 1.5% daily growth, 0.8% volatility
            }
            
            # Get growth parameters for the selected scenario
            growth_params = growth_rates.get(market_scenario, {"base": 0.001, "volatility": 0.001})
            
            # Initialize simulation data
            simulation_id = str(uuid.uuid4())
            start_date = datetime.utcnow()
            token_supply = initial_supply
            token_price = 1.0  # Starting price
            daily_data = []
            dao_treasury = initial_supply * 0.1  # 10% of initial supply in treasury
            
            # Run simulation for each day
            for day in range(days):
                current_date = start_date + timedelta(days=day)
                
                # Calculate base growth for the day
                daily_growth = growth_params["base"]
                
                # Add random volatility
                volatility_factor = random.uniform(
                    -growth_params["volatility"], 
                    growth_params["volatility"]
                )
                daily_growth += volatility_factor
                
                # Apply DAO actions if provided
                dao_action_effects = {}
                if actions:
                    # Select action for this day if probability hits
                    if random.random() < 0.3:  # 30% chance of action each day
                        action = random.choice(actions)
                        action_effect = self._apply_dao_action(
                            action=action,
                            token_supply=token_supply,
                            token_price=token_price,
                            treasury=dao_treasury,
                            day=day
                        )
                        
                        # Update simulation variables based on action
                        token_supply = action_effect.get("new_supply", token_supply)
                        token_price = action_effect.get("new_price", token_price)
                        dao_treasury = action_effect.get("new_treasury", dao_treasury)
                        
                        # Record action effect
                        dao_action_effects = {
                            "action": action,
                            "effect": action_effect.get("description", "Unknown effect"),
                            "supply_change": action_effect.get("supply_change", 0),
                            "price_change": action_effect.get("price_change", 0),
                            "treasury_change": action_effect.get("treasury_change", 0)
                        }
                
                # Update token price
                token_price = token_price * (1 + daily_growth)
                
                # Calculate market cap
                market_cap = token_supply * token_price
                
                # Record daily data
                day_data = {
                    "day": day,
                    "date": current_date.isoformat(),
                    "token_supply": token_supply,
                    "token_price": token_price,
                    "market_cap": market_cap,
                    "treasury": dao_treasury,
                    "daily_growth": daily_growth,
                    "dao_actions": dao_action_effects if dao_action_effects else None
                }
                
                daily_data.append(day_data)
            
            # Calculate final results
            initial_price = 1.0
            final_price = daily_data[-1]["token_price"]
            price_change = ((final_price - initial_price) / initial_price) * 100
            
            # Create simulation summary
            simulation = {
                "id": simulation_id,
                "token_type": token_type,
                "market_scenario": market_scenario,
                "initial_supply": initial_supply,
                "final_supply": daily_data[-1]["token_supply"],
                "initial_price": initial_price,
                "final_price": final_price,
                "price_change_percent": price_change,
                "days": days,
                "actions_used": actions or [],
                "created_at": datetime.utcnow().isoformat(),
                "summary": {
                    "final_market_cap": daily_data[-1]["market_cap"],
                    "final_treasury": daily_data[-1]["treasury"],
                    "average_daily_growth": sum(d["daily_growth"] for d in daily_data) / len(daily_data)
                },
                "daily_data": daily_data
            }
            
            # Save simulation to log
            self._load_log()
            self.simulations.append(simulation)
            self._write_log({"simulations": self.simulations, "updated_at": datetime.utcnow().isoformat()})
            
            logger.info(f"Completed temporal simulation for {token_type} over {days} days in {market_scenario} scenario")
            
            return {
                "id": simulation_id,
                "token_type": token_type,
                "days": days,
                "market_scenario": market_scenario,
                "initial_price": initial_price,
                "final_price": final_price,
                "price_change_percent": price_change,
                "status": "completed"
            }
            
        except Exception as e:
            logger.exception(f"Error in token growth simulation: {e}")
            return {"error": str(e)}
    
    def _apply_dao_action(self, action, token_supply, token_price, treasury, day):
        """Apply a DAO action and calculate its effects on token metrics"""
        result = {
            "new_supply": token_supply,
            "new_price": token_price,
            "new_treasury": treasury,
            "supply_change": 0,
            "price_change": 0,
            "treasury_change": 0,
            "description": f"DAO action: {action}"
        }
        
        if action == "token_issuance":
            # Issue new tokens (5% of current supply)
            issuance_amount = token_supply * 0.05
            result["new_supply"] = token_supply + issuance_amount
            result["supply_change"] = issuance_amount
            
            # Temporary price pressure from dilution
            price_effect = -0.03  # 3% negative pressure
            result["new_price"] = token_price * (1 + price_effect)
            result["price_change"] = token_price * price_effect
            
            # Add tokens to treasury
            result["new_treasury"] = treasury + issuance_amount
            result["treasury_change"] = issuance_amount
            result["description"] = f"Issued {issuance_amount:.2f} new tokens, diluting price by {price_effect*100:.1f}%"
            
        elif action == "token_buyback":
            # Calculate buyback amount (2% of treasury)
            buyback_amount = treasury * 0.02
            if buyback_amount > 0:
                # Remove tokens from supply
                tokens_burned = buyback_amount / token_price
                result["new_supply"] = max(token_supply - tokens_burned, token_supply * 0.95)
                result["supply_change"] = -tokens_burned
                
                # Temporary price boost from buyback
                price_effect = 0.02  # 2% positive pressure
                result["new_price"] = token_price * (1 + price_effect)
                result["price_change"] = token_price * price_effect
                
                # Reduce treasury
                result["new_treasury"] = treasury - buyback_amount
                result["treasury_change"] = -buyback_amount
                result["description"] = f"Buyback of {tokens_burned:.2f} tokens for {buyback_amount:.2f}, boosting price by {price_effect*100:.1f}%"
            
        elif action == "increase_yield_rate":
            # Increase yield rate, leading to more demand
            price_effect = 0.01  # 1% positive pressure
            result["new_price"] = token_price * (1 + price_effect)
            result["price_change"] = token_price * price_effect
            result["description"] = f"Increased yield rate, boosting price by {price_effect*100:.1f}%"
            
        elif action == "decrease_yield_rate":
            # Decrease yield rate, leading to less demand
            price_effect = -0.01  # 1% negative pressure
            result["new_price"] = token_price * (1 + price_effect)
            result["price_change"] = token_price * price_effect
            result["description"] = f"Decreased yield rate, reducing price by {-price_effect*100:.1f}%"
            
        elif action == "add_liquidity":
            # Add liquidity from treasury (5% of treasury)
            liquidity_amount = treasury * 0.05
            price_effect = 0.005  # 0.5% positive pressure from increased liquidity
            result["new_price"] = token_price * (1 + price_effect)
            result["price_change"] = token_price * price_effect
            
            # Reduce treasury
            result["new_treasury"] = treasury - liquidity_amount
            result["treasury_change"] = -liquidity_amount
            result["description"] = f"Added {liquidity_amount:.2f} liquidity, stabilizing price (+{price_effect*100:.1f}%)"
            
        elif action == "remove_liquidity":
            # Remove liquidity, adding to treasury
            liquidity_amount = token_supply * token_price * 0.01  # 1% of market cap
            price_effect = -0.007  # 0.7% negative pressure from reduced liquidity
            result["new_price"] = token_price * (1 + price_effect)
            result["price_change"] = token_price * price_effect
            
            # Add to treasury
            result["new_treasury"] = treasury + liquidity_amount
            result["treasury_change"] = liquidity_amount
            result["description"] = f"Removed {liquidity_amount:.2f} liquidity to treasury, price impact: {price_effect*100:.1f}%"
            
        elif action == "agent_investment":
            # Invest treasury in agent development
            investment_amount = treasury * 0.1  # 10% of treasury
            future_benefit = investment_amount * 1.2  # 20% ROI
            
            # No immediate price effect, but reduce treasury
            result["new_treasury"] = treasury - investment_amount
            result["treasury_change"] = -investment_amount
            
            # Long-term benefit (will be realized 10 days later)
            if day >= 10:
                result["new_treasury"] += future_benefit
                result["treasury_change"] = future_benefit - investment_amount
                result["description"] = f"Agent investment of {investment_amount:.2f} yielded {future_benefit:.2f} return"
            else:
                result["description"] = f"Invested {investment_amount:.2f} in agent development (pending return)"
            
        elif action == "dao_vote":
            # Simulates a governance vote, minor positive sentiment
            price_effect = 0.003  # 0.3% positive price effect from governance activity
            result["new_price"] = token_price * (1 + price_effect)
            result["price_change"] = token_price * price_effect
            result["description"] = f"Governance vote completed, minor price boost: {price_effect*100:.1f}%"
            
        elif action == "treasury_allocation":
            # Allocate treasury funds strategically
            # No immediate effect on token supply or price
            result["description"] = "Treasury funds reallocated strategically (no immediate market effect)"
        
        return result
    
    def simulate_yield_path(self, initial_principal, days, activity_type=None, compounding=True):
        """Simulate yield generation path over time with different market conditions"""
        try:
            # Select random activity type if none provided
            if not activity_type:
                activity_type = random.choice(list(economic_grid_service.yield_dynamics["base_rates"].keys()))
            
            simulation_id = str(uuid.uuid4())
            start_date = datetime.utcnow()
            principal = initial_principal
            daily_data = []
            
            # Market condition transitions (probability of changing state)
            market_transitions = {
                "low_demand": {"low_demand": 0.7, "medium_demand": 0.3, "high_demand": 0.0},
                "medium_demand": {"low_demand": 0.1, "medium_demand": 0.7, "high_demand": 0.2},
                "high_demand": {"low_demand": 0.0, "medium_demand": 0.3, "high_demand": 0.7}
            }
            
            risk_transitions = {
                "low_risk": {"low_risk": 0.8, "medium_risk": 0.2, "high_risk": 0.0},
                "medium_risk": {"low_risk": 0.1, "medium_risk": 0.7, "high_risk": 0.2},
                "high_risk": {"low_risk": 0.0, "medium_risk": 0.3, "high_risk": 0.7}
            }
            
            # Initialize with medium conditions
            current_demand = "medium_demand"
            current_risk = "medium_risk"
            liquidity = 0.7
            
            # Run simulation for each day
            for day in range(days):
                current_date = start_date + timedelta(days=day)
                
                # Potentially transition market conditions
                demand_transitions = market_transitions[current_demand]
                rand_val = random.random()
                
                if rand_val < demand_transitions["low_demand"]:
                    current_demand = "low_demand"
                elif rand_val < demand_transitions["low_demand"] + demand_transitions["medium_demand"]:
                    current_demand = "medium_demand"
                else:
                    current_demand = "high_demand"
                
                # Potentially transition risk conditions
                risk_transition = risk_transitions[current_risk]
                rand_val = random.random()
                
                if rand_val < risk_transition["low_risk"]:
                    current_risk = "low_risk"
                elif rand_val < risk_transition["low_risk"] + risk_transition["medium_risk"]:
                    current_risk = "medium_risk"
                else:
                    current_risk = "high_risk"
                
                # Small random change to liquidity
                liquidity_change = random.uniform(-0.05, 0.05)
                liquidity = max(0.1, min(1.0, liquidity + liquidity_change))
                
                # Calculate yield for the day
                market_conditions = {
                    "demand": current_demand,
                    "risk": current_risk,
                    "liquidity": liquidity
                }
                
                daily_yield = economic_grid_service.calculate_yield(
                    principal=principal,
                    activity_type=activity_type,
                    time_period_days=1,
                    market_conditions=market_conditions
                )
                
                # Handle potential errors
                if "error" in daily_yield:
                    logger.error(f"Error calculating yield on day {day}: {daily_yield['error']}")
                    continue
                
                # Record daily data
                day_data = {
                    "day": day,
                    "date": current_date.isoformat(),
                    "principal": principal,
                    "daily_yield": daily_yield["earned_yield"],
                    "annual_rate": daily_yield["annual_rate"],
                    "market_conditions": market_conditions
                }
                
                daily_data.append(day_data)
                
                # Compound yield if enabled
                if compounding:
                    principal += daily_yield["earned_yield"]
            
            # Calculate final results
            total_yield = sum(d["daily_yield"] for d in daily_data)
            final_principal = initial_principal + total_yield
            yield_percentage = (total_yield / initial_principal) * 100
            
            # Create simulation summary
            simulation = {
                "id": simulation_id,
                "activity_type": activity_type,
                "initial_principal": initial_principal,
                "final_principal": final_principal,
                "total_yield": total_yield,
                "yield_percentage": yield_percentage,
                "compounding": compounding,
                "days": days,
                "created_at": datetime.utcnow().isoformat(),
                "summary": {
                    "average_annual_rate": sum(d["annual_rate"] for d in daily_data) / len(daily_data),
                    "min_daily_yield": min(d["daily_yield"] for d in daily_data),
                    "max_daily_yield": max(d["daily_yield"] for d in daily_data)
                },
                "daily_data": daily_data
            }
            
            # Save simulation to log
            self._load_log()
            self.simulations.append(simulation)
            self._write_log({"simulations": self.simulations, "updated_at": datetime.utcnow().isoformat()})
            
            logger.info(f"Completed yield path simulation for {activity_type} over {days} days")
            
            return {
                "id": simulation_id,
                "activity_type": activity_type,
                "days": days,
                "initial_principal": initial_principal,
                "final_principal": final_principal,
                "total_yield": total_yield,
                "yield_percentage": yield_percentage,
                "status": "completed"
            }
            
        except Exception as e:
            logger.exception(f"Error in yield path simulation: {e}")
            return {"error": str(e)}
    
    def simulate_prophecy_scenario(self, prophecy_type, days, impact_probability=0.5, severity=None):
        """Simulate a prophecy-based scenario with potential future events that impact token economics"""
        try:
            # Define prophecy types and their characteristics
            prophecy_types = {
                "market_crash": {
                    "description": "A significant market downturn",
                    "price_impact": -0.4,  # 40% price drop
                    "volatility_impact": 2.0,  # Double volatility
                    "recovery_factor": 0.3  # 30% of lost value recovers each period after crash
                },
                "technological_breakthrough": {
                    "description": "A major technological advancement",
                    "price_impact": 0.6,  # 60% price increase
                    "volatility_impact": 1.5,  # 50% more volatility
                    "adoption_factor": 0.1  # 10% additional growth per period
                },
                "regulatory_change": {
                    "description": "Significant regulatory framework changes",
                    "price_impact": -0.2,  # 20% price drop
                    "recovery_factor": 0.2,  # 20% of lost value recovers each period
                    "certainty_factor": 0.05  # 5% increased stability per period
                },
                "partnership_announcement": {
                    "description": "Major partnership or integration",
                    "price_impact": 0.3,  # 30% price increase
                    "adoption_factor": 0.05,  # 5% additional growth per period
                    "duration": 10  # Effect lasts for 10 periods
                }
            }
            
            # Validate prophecy type
            if prophecy_type not in prophecy_types:
                return {"error": f"Invalid prophecy type: {prophecy_type}"}
            
            # Get prophecy characteristics
            prophecy = prophecy_types[prophecy_type]
            
            # Override severity if provided
            if severity is not None:
                prophecy["price_impact"] = prophecy["price_impact"] * severity
            
            simulation_id = str(uuid.uuid4())
            start_date = datetime.utcnow()
            token_price = 1.0  # Starting price
            daily_data = []
            event_triggered = False
            event_day = None
            
            # Determine when the prophecy event will occur (if it does)
            if random.random() < impact_probability:
                event_triggered = True
                # Event occurs somewhere between 25% and 75% of the simulation period
                event_day = random.randint(int(days * 0.25), int(days * 0.75))
            
            # Base market behavior (before any event)
            base_daily_growth = 0.002  # 0.2% daily growth
            base_volatility = 0.01  # 1% volatility
            
            # Run simulation for each day
            for day in range(days):
                current_date = start_date + timedelta(days=day)
                
                # Check if prophecy event occurs today
                prophecy_effect = None
                
                if event_triggered and day == event_day:
                    # Event occurs - apply immediate impact
                    event_impact = prophecy["price_impact"]
                    token_price = token_price * (1 + event_impact)
                    
                    prophecy_effect = {
                        "type": prophecy_type,
                        "description": prophecy["description"],
                        "impact": event_impact,
                        "price_after": token_price
                    }
                    
                    logger.info(f"Prophecy event triggered on day {day}: {prophecy_type} with impact {event_impact}")
                
                # Calculate daily price movement
                daily_growth = base_daily_growth
                volatility = base_volatility
                
                # Apply prophecy aftermath effects if event has occurred
                if event_triggered and day > event_day:
                    days_since_event = day - event_day
                    
                    if prophecy_type == "market_crash":
                        # Recovery phase after crash
                        recovery_boost = prophecy["recovery_factor"] * (prophecy["price_impact"] * -1) * (0.9 ** days_since_event)
                        daily_growth += recovery_boost
                        volatility *= max(1, prophecy["volatility_impact"] * (0.9 ** days_since_event))
                    
                    elif prophecy_type == "technological_breakthrough":
                        # Continued adoption phase
                        adoption_boost = prophecy["adoption_factor"] * (0.95 ** days_since_event)
                        daily_growth += adoption_boost
                        volatility *= max(1, prophecy["volatility_impact"] * (0.9 ** days_since_event))
                    
                    elif prophecy_type == "regulatory_change":
                        # Adaptation and stability phase
                        recovery_boost = prophecy["recovery_factor"] * (prophecy["price_impact"] * -1) * (0.9 ** days_since_event)
                        stability_factor = prophecy["certainty_factor"] * min(10, days_since_event)
                        daily_growth += recovery_boost
                        volatility *= max(0.5, 1 - stability_factor)
                    
                    elif prophecy_type == "partnership_announcement":
                        # Diminishing effect over time
                        if days_since_event < prophecy["duration"]:
                            adoption_boost = prophecy["adoption_factor"] * (0.9 ** days_since_event)
                            daily_growth += adoption_boost
                
                # Add random volatility
                volatility_factor = random.uniform(-volatility, volatility)
                daily_growth += volatility_factor
                
                # Update token price
                token_price = max(0.01, token_price * (1 + daily_growth))
                
                # Record daily data
                days_since_event = None
                if event_triggered and event_day is not None and day > event_day:
                    days_since_event = day - event_day
                
                day_data = {
                    "day": day,
                    "date": current_date.isoformat(),
                    "token_price": token_price,
                    "daily_growth": daily_growth,
                    "prophecy_event": prophecy_effect,
                    "days_since_event": days_since_event
                }
                
                daily_data.append(day_data)
            
            # Calculate final results
            initial_price = 1.0
            final_price = daily_data[-1]["token_price"]
            price_change = ((final_price - initial_price) / initial_price) * 100
            
            # Create simulation summary
            simulation = {
                "id": simulation_id,
                "prophecy_type": prophecy_type,
                "prophecy_description": prophecy["description"],
                "event_triggered": event_triggered,
                "event_day": event_day,
                "initial_price": initial_price,
                "final_price": final_price,
                "price_change_percent": price_change,
                "days": days,
                "created_at": datetime.utcnow().isoformat(),
                "summary": {
                    "max_price": max(d["token_price"] for d in daily_data),
                    "min_price": min(d["token_price"] for d in daily_data),
                    "average_daily_growth": sum(d["daily_growth"] for d in daily_data) / len(daily_data)
                },
                "daily_data": daily_data
            }
            
            # Save simulation to log
            self._load_log()
            self.simulations.append(simulation)
            self._write_log({"simulations": self.simulations, "updated_at": datetime.utcnow().isoformat()})
            
            logger.info(f"Completed prophecy scenario simulation for {prophecy_type} over {days} days")
            
            return {
                "id": simulation_id,
                "prophecy_type": prophecy_type,
                "days": days,
                "event_triggered": event_triggered,
                "event_day": event_day,
                "initial_price": initial_price,
                "final_price": final_price,
                "price_change_percent": price_change,
                "status": "completed"
            }
            
        except Exception as e:
            logger.exception(f"Error in prophecy scenario simulation: {e}")
            return {"error": str(e)}
    
    def get_simulation(self, simulation_id):
        """Retrieve a specific simulation by ID"""
        try:
            self._load_log()
            
            for simulation in self.simulations:
                if simulation.get("id") == simulation_id:
                    return simulation
            
            return {"error": f"Simulation not found with ID: {simulation_id}"}
            
        except Exception as e:
            logger.exception(f"Error retrieving simulation: {e}")
            return {"error": str(e)}
    
    def list_simulations(self, limit=10):
        """List recent simulations with basic information"""
        try:
            self._load_log()
            
            # Sort by creation date (newest first)
            sorted_simulations = sorted(
                self.simulations, 
                key=lambda x: x.get("created_at", ""), 
                reverse=True
            )
            
            # Limit and format results
            results = []
            for sim in sorted_simulations[:limit]:
                results.append({
                    "id": sim.get("id"),
                    "type": next((k for k in ["token_type", "activity_type", "prophecy_type"] if k in sim), "unknown"),
                    "days": sim.get("days"),
                    "created_at": sim.get("created_at"),
                    "price_change_percent": sim.get("price_change_percent"),
                    "description": sim.get("prophecy_description", "Token simulation")
                })
            
            return {"simulations": results, "count": len(results), "total": len(self.simulations)}
            
        except Exception as e:
            logger.exception(f"Error listing simulations: {e}")
            return {"error": str(e)}

# Create a singleton instance
temporal_dao_service = TemporalDAOService()