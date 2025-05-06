"""
ScrollChain Economy Engine (Layer 50)
Recursive Multi-Vertical Yield Simulation System

This module implements the core ScrollEconomy Engine for multi-vertical yield
simulation, asset tracking, and economic projection across the ScrollChain ecosystem.
"""
import os
import json
import logging
import random
import math
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Union

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ScrollEconomyEngine:
    """
    Layer 50: Recursive ScrollEconomy Engine
    Core simulation engine for multi-vertical yields, economic projections,
    and asset valuation within the ScrollChain ecosystem.
    """
    
    def __init__(self):
        """Initialize the ScrollEconomy Engine"""
        self.data_dir = os.path.join("data", "economy")
        self.config_file = os.path.join("economy", "simulator.config")
        self.yield_file = os.path.join("vaults", "yield.json")
        
        self.verticals = []
        self.assets = {}
        self.yield_rates = {}
        self.simulation_results = {}
        self.config = {}
        
        # Ensure directories exist
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(os.path.join("vaults"), exist_ok=True)
        
        # Load config and data
        self._load_config()
        self._load_verticals()
        self._load_assets()
        
        logger.info("ScrollEconomy Engine initialized")
    
    def _load_config(self):
        """Load engine configuration"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    self.config = json.load(f)
                    logger.info("Loaded economy engine configuration")
            except Exception as e:
                logger.error(f"Error loading config: {e}")
                self._create_default_config()
        else:
            logger.info("Config file not found, creating default")
            self._create_default_config()
    
    def _create_default_config(self):
        """Create default engine configuration"""
        self.config = {
            "version": "1.0",
            "simulation": {
                "default_days": 90,
                "iterations": 5,
                "confidence_interval": 0.95,
                "use_monte_carlo": True
            },
            "verticals": {
                "solar": {
                    "base_yield": 0.085,  # 8.5% annual
                    "volatility": 0.02,
                    "floor_yield": 0.04,
                    "ceiling_yield": 0.15,
                    "weight": 1.0
                },
                "health": {
                    "base_yield": 0.075,  # 7.5% annual
                    "volatility": 0.03,
                    "floor_yield": 0.03,
                    "ceiling_yield": 0.12,
                    "weight": 1.0
                },
                "construction": {
                    "base_yield": 0.09,  # 9% annual
                    "volatility": 0.04,
                    "floor_yield": 0.05,
                    "ceiling_yield": 0.14,
                    "weight": 1.0
                },
                "finance": {
                    "base_yield": 0.065,  # 6.5% annual
                    "volatility": 0.015,
                    "floor_yield": 0.03,
                    "ceiling_yield": 0.1,
                    "weight": 1.0
                },
                "education": {
                    "base_yield": 0.07,  # 7% annual
                    "volatility": 0.025,
                    "floor_yield": 0.035,
                    "ceiling_yield": 0.11,
                    "weight": 1.0
                }
            },
            "entropy": {
                "global_modifier": 1.0,
                "event_frequency": 0.05,  # 5% chance of entropy event per day
                "event_impact_range": [-0.3, 0.5]  # Impact range for entropy events
            },
            "dao": {
                "governance_efficiency": 0.85,  # DAO decision efficiency
                "proposal_success_rate": 0.7,  # DAO proposal success rate
                "treasury_allocation_efficiency": 0.8  # Treasury allocation efficiency
            },
            "nft": {
                "minting_rate": 0.02,  # 2% daily minting rate
                "value_appreciation": 0.05,  # 5% annual appreciation
                "license_value_multiplier": 1.2  # License value multiplier
            },
            "agents": {
                "efficiency_factor": 0.9,  # Agent efficiency factor
                "learning_rate": 0.005,  # Daily learning rate for agents
                "specialization_bonus": 0.1  # Bonus for specialized agents
            }
        }
        
        # Save config
        self._save_config()
    
    def _save_config(self):
        """Save engine configuration"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            logger.info("Saved economy engine configuration")
        except Exception as e:
            logger.error(f"Error saving config: {e}")
    
    def _load_verticals(self):
        """Load vertical data"""
        # Get verticals from config
        config_verticals = self.config.get("verticals", {})
        
        # Default verticals if none in config
        if not config_verticals:
            config_verticals = {
                "solar": {},
                "health": {},
                "construction": {},
                "finance": {},
                "education": {}
            }
        
        # Initialize verticals with base data
        self.verticals = []
        
        for name, config in config_verticals.items():
            vertical = {
                "name": name,
                "display_name": name.capitalize(),
                "description": f"{name.capitalize()} vertical in ScrollChain ecosystem",
                "base_yield": config.get("base_yield", 0.07),  # Default 7% annual
                "volatility": config.get("volatility", 0.02),
                "floor_yield": config.get("floor_yield", 0.03),
                "ceiling_yield": config.get("ceiling_yield", 0.12),
                "weight": config.get("weight", 1.0),
                "asset_count": 0,
                "total_value": 0.0
            }
            
            self.verticals.append(vertical)
        
        logger.info(f"Loaded {len(self.verticals)} verticals")
    
    def _load_assets(self):
        """Load asset data"""
        # Try to load from existing files
        assets_file = os.path.join(self.data_dir, "assets.json")
        
        if os.path.exists(assets_file):
            try:
                with open(assets_file, 'r') as f:
                    self.assets = json.load(f)
                logger.info(f"Loaded {len(self.assets)} assets")
            except Exception as e:
                logger.error(f"Error loading assets: {e}")
                self._create_sample_assets()
        else:
            logger.info("Assets file not found, creating sample assets")
            self._create_sample_assets()
    
    def _create_sample_assets(self):
        """Create sample assets for simulation"""
        self.assets = {}
        
        # Create assets for each vertical
        for vertical in self.verticals:
            vertical_name = vertical["name"]
            num_assets = random.randint(3, 10)
            
            for i in range(num_assets):
                asset_id = f"{vertical_name}-asset-{i+1}"
                asset_value = random.uniform(5000, 50000)
                
                asset = {
                    "id": asset_id,
                    "name": f"{vertical_name.capitalize()} Asset {i+1}",
                    "vertical": vertical_name,
                    "value": asset_value,
                    "created_at": (datetime.now() - timedelta(days=random.randint(10, 100))).isoformat(),
                    "yield_rate": vertical["base_yield"] * random.uniform(0.9, 1.1),
                    "is_nft": random.choice([True, False]),
                    "has_license": random.choice([True, False]) if random.random() > 0.5 else False,
                    "agent_managed": random.choice([True, False])
                }
                
                self.assets[asset_id] = asset
                
                # Update vertical stats
                vertical["asset_count"] = vertical.get("asset_count", 0) + 1
                vertical["total_value"] = vertical.get("total_value", 0) + asset_value
        
        # Save assets
        self._save_assets()
    
    def _save_assets(self):
        """Save asset data"""
        assets_file = os.path.join(self.data_dir, "assets.json")
        
        try:
            with open(assets_file, 'w') as f:
                json.dump(self.assets, f, indent=2)
            logger.info(f"Saved {len(self.assets)} assets")
        except Exception as e:
            logger.error(f"Error saving assets: {e}")
    
    def run_simulation(self, days=None, iterations=None, verticals=None):
        """
        Run the ScrollEconomy simulation
        
        Args:
            days: Number of days to simulate (default from config)
            iterations: Number of iterations for Monte Carlo (default from config)
            verticals: List of verticals to include (default: all)
            
        Returns:
            Dict with simulation results
        """
        # Get defaults from config if not provided
        if days is None:
            days = self.config.get("simulation", {}).get("default_days", 90)
        
        if iterations is None:
            iterations = self.config.get("simulation", {}).get("iterations", 5)
        
        # Filter verticals if provided
        if verticals:
            sim_verticals = [v for v in self.verticals if v["name"] in verticals]
        else:
            sim_verticals = self.verticals
        
        if not sim_verticals:
            logger.error("No verticals to simulate")
            return {"error": "No verticals to simulate"}
        
        logger.info(f"Starting simulation for {len(sim_verticals)} verticals over {days} days")
        
        # Simulation variables
        use_monte_carlo = self.config.get("simulation", {}).get("use_monte_carlo", True)
        
        # Initialize results
        self.simulation_results = {
            "started_at": datetime.now().isoformat(),
            "days": days,
            "iterations": iterations if use_monte_carlo else 1,
            "verticals": {},
            "summary": {
                "total_initial_value": 0,
                "total_final_value": 0,
                "total_yield": 0,
                "average_apr": 0,
                "simulation_date": datetime.now().isoformat()
            },
            "daily_data": {},
            "assets": {}
        }
        
        # Calculate total initial value
        total_initial_value = sum(v["total_value"] for v in sim_verticals)
        self.simulation_results["summary"]["total_initial_value"] = total_initial_value
        
        # Run simulation for each vertical
        for vertical in sim_verticals:
            vertical_name = vertical["name"]
            logger.info(f"Simulating {vertical_name} vertical")
            
            # Get vertical-specific assets
            vertical_assets = {k: v for k, v in self.assets.items() if v["vertical"] == vertical_name}
            
            # Initialize vertical results
            vertical_result = {
                "name": vertical_name,
                "display_name": vertical["display_name"],
                "initial_value": vertical["total_value"],
                "final_value": 0,
                "yield": 0,
                "apr": 0,
                "volatility": 0,
                "assets": len(vertical_assets),
                "daily_data": {}
            }
            
            # Initialize daily data
            for day in range(days + 1):
                if str(day) not in self.simulation_results["daily_data"]:
                    self.simulation_results["daily_data"][str(day)] = {
                        "day": day,
                        "total_value": 0,
                        "change": 0,
                        "entropy_events": []
                    }
                
                vertical_result["daily_data"][str(day)] = {
                    "day": day,
                    "value": 0,
                    "change": 0,
                    "events": []
                }
            
            # Initialize asset tracking
            for asset_id, asset in vertical_assets.items():
                self.simulation_results["assets"][asset_id] = {
                    "id": asset_id,
                    "name": asset["name"],
                    "vertical": vertical_name,
                    "initial_value": asset["value"],
                    "final_value": 0,
                    "yield": 0,
                    "apr": 0,
                    "daily_data": {}
                }
                
                # Initialize asset daily data
                for day in range(days + 1):
                    self.simulation_results["assets"][asset_id]["daily_data"][str(day)] = {
                        "day": day,
                        "value": 0,
                        "change": 0
                    }
            
            # Monte Carlo simulation
            if use_monte_carlo:
                # Run multiple iterations and average
                iteration_results = []
                
                for iteration in range(iterations):
                    logger.debug(f"Running iteration {iteration+1} for {vertical_name}")
                    iteration_result = self._simulate_vertical(vertical, vertical_assets, days)
                    iteration_results.append(iteration_result)
                
                # Average the results
                # Final values
                vertical_result["final_value"] = sum(r["final_value"] for r in iteration_results) / iterations
                vertical_result["yield"] = sum(r["yield"] for r in iteration_results) / iterations
                vertical_result["apr"] = sum(r["apr"] for r in iteration_results) / iterations
                
                # Calculate volatility from iterations
                if iterations > 1:
                    values = [r["final_value"] for r in iteration_results]
                    vertical_result["volatility"] = self._calculate_volatility(values)
                
                # Daily data (average across iterations)
                for day in range(days + 1):
                    day_str = str(day)
                    daily_values = [r["daily_data"][day_str]["value"] for r in iteration_results]
                    daily_changes = [r["daily_data"][day_str]["change"] for r in iteration_results]
                    
                    vertical_result["daily_data"][day_str]["value"] = sum(daily_values) / iterations
                    vertical_result["daily_data"][day_str]["change"] = sum(daily_changes) / iterations
                    
                    # Collect events from all iterations
                    events = []
                    for r in iteration_results:
                        events.extend(r["daily_data"][day_str].get("events", []))
                    
                    vertical_result["daily_data"][day_str]["events"] = events
                
                # Asset data (average across iterations)
                for asset_id in vertical_assets:
                    asset_results = [r["assets"][asset_id] for r in iteration_results]
                    
                    self.simulation_results["assets"][asset_id]["final_value"] = sum(r["final_value"] for r in asset_results) / iterations
                    self.simulation_results["assets"][asset_id]["yield"] = sum(r["yield"] for r in asset_results) / iterations
                    self.simulation_results["assets"][asset_id]["apr"] = sum(r["apr"] for r in asset_results) / iterations
                    
                    # Daily asset data
                    for day in range(days + 1):
                        day_str = str(day)
                        asset_daily_values = [r["daily_data"][day_str]["value"] for r in asset_results]
                        asset_daily_changes = [r["daily_data"][day_str]["change"] for r in asset_results]
                        
                        self.simulation_results["assets"][asset_id]["daily_data"][day_str]["value"] = sum(asset_daily_values) / iterations
                        self.simulation_results["assets"][asset_id]["daily_data"][day_str]["change"] = sum(asset_daily_changes) / iterations
            else:
                # Single simulation
                result = self._simulate_vertical(vertical, vertical_assets, days)
                
                # Copy results
                vertical_result["final_value"] = result["final_value"]
                vertical_result["yield"] = result["yield"]
                vertical_result["apr"] = result["apr"]
                vertical_result["daily_data"] = result["daily_data"]
                
                # Asset data
                for asset_id in vertical_assets:
                    self.simulation_results["assets"][asset_id]["final_value"] = result["assets"][asset_id]["final_value"]
                    self.simulation_results["assets"][asset_id]["yield"] = result["assets"][asset_id]["yield"]
                    self.simulation_results["assets"][asset_id]["apr"] = result["assets"][asset_id]["apr"]
                    self.simulation_results["assets"][asset_id]["daily_data"] = result["assets"][asset_id]["daily_data"]
            
            # Add vertical result to main results
            self.simulation_results["verticals"][vertical_name] = vertical_result
            
            # Update global daily data
            for day in range(days + 1):
                day_str = str(day)
                self.simulation_results["daily_data"][day_str]["total_value"] += vertical_result["daily_data"][day_str]["value"]
                
                # Add vertical events to global
                for event in vertical_result["daily_data"][day_str].get("events", []):
                    if event not in self.simulation_results["daily_data"][day_str]["entropy_events"]:
                        self.simulation_results["daily_data"][day_str]["entropy_events"].append(event)
        
        # Calculate changes in global daily data
        for day in range(1, days + 1):
            day_str = str(day)
            prev_day_str = str(day - 1)
            
            prev_value = self.simulation_results["daily_data"][prev_day_str]["total_value"]
            current_value = self.simulation_results["daily_data"][day_str]["total_value"]
            
            if prev_value > 0:
                change = (current_value - prev_value) / prev_value
                self.simulation_results["daily_data"][day_str]["change"] = change
        
        # Calculate summary values
        total_final_value = sum(v["final_value"] for v in self.simulation_results["verticals"].values())
        total_yield = total_final_value - total_initial_value
        
        # Calculate APR
        if total_initial_value > 0 and days > 0:
            # Convert days to years
            years = days / 365.0
            apr = ((total_final_value / total_initial_value) ** (1 / years)) - 1
        else:
            apr = 0
        
        self.simulation_results["summary"]["total_final_value"] = total_final_value
        self.simulation_results["summary"]["total_yield"] = total_yield
        self.simulation_results["summary"]["average_apr"] = apr
        
        # Save results
        self._save_simulation_results()
        
        return self.simulation_results
    
    def _simulate_vertical(self, vertical, vertical_assets, days):
        """
        Simulate a single vertical over the specified days
        
        Args:
            vertical: Vertical data
            vertical_assets: Assets for this vertical
            days: Number of days to simulate
            
        Returns:
            Dict with simulation results for this vertical
        """
        # Initialize result structure
        result = {
            "name": vertical["name"],
            "display_name": vertical["display_name"],
            "initial_value": vertical["total_value"],
            "final_value": 0,
            "yield": 0,
            "apr": 0,
            "daily_data": {},
            "assets": {}
        }
        
        # Initialize asset data
        for asset_id, asset in vertical_assets.items():
            result["assets"][asset_id] = {
                "id": asset_id,
                "name": asset["name"],
                "initial_value": asset["value"],
                "final_value": 0,
                "yield": 0,
                "apr": 0,
                "daily_data": {}
            }
        
        # Get simulation parameters
        base_yield = vertical["base_yield"]
        volatility = vertical["volatility"]
        floor_yield = vertical["floor_yield"]
        ceiling_yield = vertical["ceiling_yield"]
        
        # Get entropy parameters
        entropy_modifier = self.config.get("entropy", {}).get("global_modifier", 1.0)
        event_frequency = self.config.get("entropy", {}).get("event_frequency", 0.05)
        event_impact_range = self.config.get("entropy", {}).get("event_impact_range", [-0.3, 0.5])
        
        # Get agent parameters
        agent_efficiency = self.config.get("agents", {}).get("efficiency_factor", 0.9)
        learning_rate = self.config.get("agents", {}).get("learning_rate", 0.005)
        
        # Get DAO parameters
        dao_efficiency = self.config.get("dao", {}).get("governance_efficiency", 0.85)
        
        # Get NFT parameters
        nft_appreciation = self.config.get("nft", {}).get("value_appreciation", 0.05)
        license_multiplier = self.config.get("nft", {}).get("license_value_multiplier", 1.2)
        
        # Convert annual rates to daily
        daily_base_yield = (1 + base_yield) ** (1/365) - 1
        daily_nft_appreciation = (1 + nft_appreciation) ** (1/365) - 1
        
        # Initialize daily data for day 0 (initial state)
        result["daily_data"]["0"] = {
            "day": 0,
            "value": vertical["total_value"],
            "change": 0,
            "events": []
        }
        
        # Initialize asset values for day 0
        for asset_id, asset in vertical_assets.items():
            result["assets"][asset_id]["daily_data"]["0"] = {
                "day": 0,
                "value": asset["value"],
                "change": 0
            }
        
        # Run simulation for each day
        for day in range(1, days + 1):
            day_str = str(day)
            prev_day_str = str(day - 1)
            
            # Get previous day's value
            prev_value = result["daily_data"][prev_day_str]["value"]
            
            # Initialize daily data
            result["daily_data"][day_str] = {
                "day": day,
                "value": 0,
                "change": 0,
                "events": []
            }
            
            # Check for entropy events
            entropy_events = []
            if random.random() < event_frequency:
                # Generate entropy event
                event_impact = random.uniform(event_impact_range[0], event_impact_range[1]) * entropy_modifier
                event_type = "positive" if event_impact > 0 else "negative"
                
                event = {
                    "day": day,
                    "type": event_type,
                    "impact": event_impact,
                    "vertical": vertical["name"],
                    "description": self._generate_event_description(vertical["name"], event_type, event_impact)
                }
                
                entropy_events.append(event)
                result["daily_data"][day_str]["events"].append(event)
            
            # Calculate learning effect (agents get better over time)
            agent_learning = 1.0 + (learning_rate * day)
            
            # Calculate combined daily yield rate for assets
            daily_assets_value = 0
            
            for asset_id, asset in vertical_assets.items():
                # Get previous day's asset value
                prev_asset_value = result["assets"][asset_id]["daily_data"][prev_day_str]["value"]
                
                # Base daily yield for this asset
                asset_daily_yield = daily_base_yield
                
                # Adjust for asset-specific factors
                if asset.get("is_nft", False):
                    asset_daily_yield += daily_nft_appreciation
                
                if asset.get("has_license", False):
                    asset_daily_yield *= license_multiplier
                
                if asset.get("agent_managed", False):
                    asset_daily_yield *= agent_efficiency * agent_learning
                
                # Add volatility (random walk)
                asset_daily_yield += random.normalvariate(0, volatility / math.sqrt(365))
                
                # Apply entropy events
                for event in entropy_events:
                    asset_daily_yield += event["impact"] / 10  # Reduce impact for individual assets
                
                # Ensure yield is within bounds
                daily_floor = (1 + floor_yield) ** (1/365) - 1
                daily_ceiling = (1 + ceiling_yield) ** (1/365) - 1
                asset_daily_yield = max(daily_floor, min(daily_ceiling, asset_daily_yield))
                
                # Calculate new asset value
                new_asset_value = prev_asset_value * (1 + asset_daily_yield)
                
                # Calculate change
                asset_change = (new_asset_value - prev_asset_value) / prev_asset_value if prev_asset_value > 0 else 0
                
                # Save asset daily data
                result["assets"][asset_id]["daily_data"][day_str] = {
                    "day": day,
                    "value": new_asset_value,
                    "change": asset_change
                }
                
                # Add to daily total
                daily_assets_value += new_asset_value
            
            # Calculate daily change
            daily_change = (daily_assets_value - prev_value) / prev_value if prev_value > 0 else 0
            
            # Save daily data
            result["daily_data"][day_str]["value"] = daily_assets_value
            result["daily_data"][day_str]["change"] = daily_change
        
        # Calculate final values
        final_day_str = str(days)
        final_value = result["daily_data"][final_day_str]["value"]
        initial_value = result["daily_data"]["0"]["value"]
        
        result["final_value"] = final_value
        result["yield"] = final_value - initial_value
        
        # Calculate APR
        if initial_value > 0 and days > 0:
            # Convert days to years
            years = days / 365.0
            apr = ((final_value / initial_value) ** (1 / years)) - 1
        else:
            apr = 0
        
        result["apr"] = apr
        
        # Calculate final asset values
        for asset_id in vertical_assets:
            final_asset_value = result["assets"][asset_id]["daily_data"][final_day_str]["value"]
            initial_asset_value = result["assets"][asset_id]["daily_data"]["0"]["value"]
            
            result["assets"][asset_id]["final_value"] = final_asset_value
            result["assets"][asset_id]["yield"] = final_asset_value - initial_asset_value
            
            # Calculate asset APR
            if initial_asset_value > 0 and days > 0:
                years = days / 365.0
                asset_apr = ((final_asset_value / initial_asset_value) ** (1 / years)) - 1
            else:
                asset_apr = 0
            
            result["assets"][asset_id]["apr"] = asset_apr
        
        return result
    
    def _generate_event_description(self, vertical, event_type, impact):
        """Generate a description for an entropy event"""
        # Event description templates
        positive_events = [
            "Favorable regulatory changes in {vertical} sector",
            "Technological breakthrough in {vertical} technology",
            "Strategic partnership boosting {vertical} adoption",
            "Viral marketing success for {vertical} products",
            "Industry award recognition for {vertical} excellence",
            "Key competitor acquisition strengthening {vertical} position",
            "Government incentive program for {vertical} sector",
            "Successful DAO proposal for {vertical} optimization",
            "Celebrity endorsement of {vertical} products",
            "International expansion opportunity for {vertical} sector"
        ]
        
        negative_events = [
            "Regulatory challenges affecting {vertical} operations",
            "Supply chain disruption in {vertical} sector",
            "Competitive pressure on {vertical} market share",
            "Technical issue impacting {vertical} platform",
            "Public relations challenge in {vertical} sector",
            "Material cost increase affecting {vertical} production",
            "Staffing challenges in {vertical} operations",
            "Failed DAO proposal for {vertical} improvements",
            "Security incident affecting {vertical} systems",
            "Market correction affecting {vertical} valuation"
        ]
        
        # Select an event template based on type
        if event_type == "positive":
            templates = positive_events
            impact_str = f"+{impact:.1%}"
        else:
            templates = negative_events
            impact_str = f"{impact:.1%}"
        
        template = random.choice(templates)
        description = template.format(vertical=vertical.capitalize())
        
        return f"{description} [{impact_str}]"
    
    def _calculate_volatility(self, values):
        """Calculate volatility (standard deviation) of a set of values"""
        if len(values) <= 1:
            return 0
        
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / (len(values) - 1)
        return math.sqrt(variance)
    
    def _save_simulation_results(self):
        """Save simulation results"""
        results_file = os.path.join(self.data_dir, "simulation_results.json")
        
        try:
            with open(results_file, 'w') as f:
                json.dump(self.simulation_results, f, indent=2)
            logger.info("Saved simulation results")
            
            # Also save to vaults/yield.json for other services
            with open(self.yield_file, 'w') as f:
                json.dump({
                    "timestamp": datetime.now().isoformat(),
                    "summary": self.simulation_results["summary"],
                    "verticals": {k: {
                        "name": v["name"],
                        "display_name": v["display_name"],
                        "initial_value": v["initial_value"],
                        "final_value": v["final_value"],
                        "yield": v["yield"],
                        "apr": v["apr"]
                    } for k, v in self.simulation_results["verticals"].items()}
                }, f, indent=2)
            
        except Exception as e:
            logger.error(f"Error saving simulation results: {e}")
    
    def get_yield_rates(self):
        """Get current yield rates for all verticals"""
        yield_rates = {}
        
        for vertical in self.verticals:
            vertical_name = vertical["name"]
            
            # Get base yield and add some randomness
            base_yield = vertical["base_yield"]
            current_yield = base_yield * random.uniform(0.95, 1.05)
            
            # Ensure within bounds
            current_yield = max(vertical["floor_yield"], min(vertical["ceiling_yield"], current_yield))
            
            yield_rates[vertical_name] = {
                "name": vertical_name,
                "display_name": vertical["display_name"],
                "current_yield": current_yield,
                "annual_percentage": current_yield * 100,
                "floor_yield": vertical["floor_yield"] * 100,
                "ceiling_yield": vertical["ceiling_yield"] * 100,
                "last_updated": datetime.now().isoformat()
            }
        
        self.yield_rates = yield_rates
        return yield_rates
    
    def get_asset_metrics(self, vertical=None, is_nft=None):
        """
        Get metrics for assets with optional filters
        
        Args:
            vertical: Filter by vertical name
            is_nft: Filter by NFT status (True/False)
            
        Returns:
            Dict with asset metrics
        """
        # Filter assets
        filtered_assets = {}
        
        for asset_id, asset in self.assets.items():
            # Apply vertical filter
            if vertical and asset["vertical"] != vertical:
                continue
            
            # Apply NFT filter
            if is_nft is not None and asset.get("is_nft", False) != is_nft:
                continue
            
            filtered_assets[asset_id] = asset
        
        # Calculate metrics
        total_value = sum(asset["value"] for asset in filtered_assets.values())
        avg_yield = sum(asset.get("yield_rate", 0) for asset in filtered_assets.values()) / len(filtered_assets) if filtered_assets else 0
        nft_count = sum(1 for asset in filtered_assets.values() if asset.get("is_nft", False))
        
        # Group by vertical
        by_vertical = {}
        for asset in filtered_assets.values():
            v_name = asset["vertical"]
            if v_name not in by_vertical:
                by_vertical[v_name] = {
                    "count": 0,
                    "value": 0,
                    "nft_count": 0
                }
            
            by_vertical[v_name]["count"] += 1
            by_vertical[v_name]["value"] += asset["value"]
            
            if asset.get("is_nft", False):
                by_vertical[v_name]["nft_count"] += 1
        
        return {
            "total_assets": len(filtered_assets),
            "total_value": total_value,
            "average_yield": avg_yield * 100,  # Convert to percentage
            "nft_count": nft_count,
            "non_nft_count": len(filtered_assets) - nft_count,
            "by_vertical": by_vertical,
            "timestamp": datetime.now().isoformat()
        }

# Create a singleton instance
scrolleconomy_engine = ScrollEconomyEngine()