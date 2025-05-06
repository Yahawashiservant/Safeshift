"""
ScrollChain Terminal Dashboard (Layer 44)
CLI interface for monitoring ScrollChain system status and performing operations
"""

import os
import sys
import json
import argparse
import time
from datetime import datetime

# Ensure script can import from parent directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.self_healing_service import self_healing_service
from services.monetization_service import monetization_service
from services.economic_grid_service import economic_grid_service
from services.agent_personality_service import agent_personality_service
from services.perplexity_service import perplexity_service

class TerminalColors:
    """Terminal color codes for output formatting"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

class ScrollchainDashboard:
    """Terminal dashboard for ScrollChain system"""
    
    def __init__(self):
        self.running = False
    
    def print_header(self):
        """Print dashboard header"""
        header = f"""
{TerminalColors.CYAN}{TerminalColors.BOLD}
╔══════════════════════════════════════════════════════════════╗
║                SCROLLCHAIN TERMINAL DASHBOARD                ║
║                        Layers 41-44                          ║
╚══════════════════════════════════════════════════════════════╝
{TerminalColors.ENDC}"""
        print(header)
    
    def print_system_status(self):
        """Print the current system status"""
        # Get self-healing status
        sh_status = self_healing_service.get_status()
        sh_status_color = TerminalColors.GREEN if sh_status.get("system_health") == "healthy" else TerminalColors.YELLOW
        
        # Check if agents are available
        agents_result = agent_personality_service.list_agents()
        agents_count = agents_result.get("count", 0) if "error" not in agents_result else 0
        
        # Get system state
        try:
            if os.path.exists('data/state.json'):
                with open('data/state.json', 'r') as f:
                    state = json.load(f)
                state_status = state.get("status", "Unknown")
                state_color = TerminalColors.GREEN if state_status == "Active" else TerminalColors.YELLOW
            else:
                state_status = "Unknown"
                state_color = TerminalColors.RED
        except Exception:
            state_status = "Error"
            state_color = TerminalColors.RED
        
        # Format the status output
        status_output = f"""
{TerminalColors.BOLD}System Status:{TerminalColors.ENDC}
╔══════════════════════════════════════════════════════════════╗
║ Self-Healing System: {sh_status_color}{sh_status.get('running', False)}{TerminalColors.ENDC}
║ System Health: {sh_status_color}{sh_status.get('system_health', 'Unknown')}{TerminalColors.ENDC}
║ Anomalies Detected: {sh_status.get('anomalies_detected', 0)}
║ Healing Actions Applied: {sh_status.get('healing_actions_applied', 0)}
║ 
║ System State: {state_color}{state_status}{TerminalColors.ENDC}
║ Agents Available: {agents_count}
║ Last Check: {sh_status.get('last_check', 'Never')}
╚══════════════════════════════════════════════════════════════╝
"""
        print(status_output)
    
    def print_agent_status(self):
        """Print the status of all agents"""
        agents_result = agent_personality_service.list_agents()
        
        if "error" in agents_result:
            print(f"{TerminalColors.RED}Error retrieving agents: {agents_result['error']}{TerminalColors.ENDC}")
            return
        
        agents = agents_result.get("agents", [])
        
        agent_output = f"""
{TerminalColors.BOLD}Agent Status:{TerminalColors.ENDC}
╔══════════════════════════════════════════════════════════════╗
"""
        
        if not agents:
            agent_output += f"║ {TerminalColors.YELLOW}No agents available{TerminalColors.ENDC}"
        else:
            for agent in agents:
                agent_name = agent.get("name")
                agent_type = agent.get("type", "unknown")
                agent_traits = ", ".join(agent.get("traits", []))
                
                agent_output += f"║ {TerminalColors.CYAN}{agent_name}{TerminalColors.ENDC} ({agent_type})\n"
                agent_output += f"║ {TerminalColors.YELLOW}Traits:{TerminalColors.ENDC} {agent_traits}\n"
                agent_output += f"║ {'-' * 60}\n"
        
        agent_output += "╚══════════════════════════════════════════════════════════════╝"
        print(agent_output)
    
    def print_vault_assets(self):
        """Print vault assets information"""
        try:
            if os.path.exists('data/state.json'):
                with open('data/state.json', 'r') as f:
                    state = json.load(f)
                
                vault_assets = state.get("vault_assets", [])
                
                vault_output = f"""
{TerminalColors.BOLD}Vault Assets:{TerminalColors.ENDC}
╔══════════════════════════════════════════════════════════════╗
"""
                
                if not vault_assets:
                    vault_output += f"║ {TerminalColors.YELLOW}No vault assets available{TerminalColors.ENDC}"
                else:
                    for asset in vault_assets:
                        asset_name = asset.get("name", "Unknown")
                        asset_value = asset.get("value", 0)
                        asset_stake = asset.get("stake", 0)
                        asset_yield = asset.get("yield", 0)
                        
                        vault_output += f"║ {TerminalColors.GREEN}{asset_name}{TerminalColors.ENDC}\n"
                        vault_output += f"║ Value: {asset_value}, Stake: {asset_stake}k, Yield: {asset_yield}%\n"
                        vault_output += f"║ {'-' * 60}\n"
                
                vault_output += "╚══════════════════════════════════════════════════════════════╝"
                print(vault_output)
            else:
                print(f"{TerminalColors.YELLOW}No vault data available{TerminalColors.ENDC}")
        except Exception as e:
            print(f"{TerminalColors.RED}Error retrieving vault assets: {e}{TerminalColors.ENDC}")
    
    def print_economic_status(self):
        """Print economic status information"""
        try:
            # Check if yield dynamics file exists
            if os.path.exists('economy/yield-dynamics.json'):
                with open('economy/yield-dynamics.json', 'r') as f:
                    yield_data = json.load(f)
                
                market_conditions = yield_data.get("market_conditions", {})
                
                demand = market_conditions.get("demand", "Unknown")
                risk = market_conditions.get("risk", "Unknown")
                liquidity = market_conditions.get("liquidity", 0)
                
                # Color code the market conditions
                if demand == "high_demand":
                    demand_color = TerminalColors.GREEN
                elif demand == "medium_demand":
                    demand_color = TerminalColors.YELLOW
                else:
                    demand_color = TerminalColors.RED
                
                if risk == "low_risk":
                    risk_color = TerminalColors.GREEN
                elif risk == "medium_risk":
                    risk_color = TerminalColors.YELLOW
                else:
                    risk_color = TerminalColors.RED
                
                if liquidity >= 0.7:
                    liquidity_color = TerminalColors.GREEN
                elif liquidity >= 0.4:
                    liquidity_color = TerminalColors.YELLOW
                else:
                    liquidity_color = TerminalColors.RED
                
                eco_output = f"""
{TerminalColors.BOLD}Economic Status:{TerminalColors.ENDC}
╔══════════════════════════════════════════════════════════════╗
║ Market Demand: {demand_color}{demand}{TerminalColors.ENDC}
║ Market Risk: {risk_color}{risk}{TerminalColors.ENDC}
║ Market Liquidity: {liquidity_color}{liquidity}{TerminalColors.ENDC}
║ Last Updated: {yield_data.get("last_updated", "Unknown")}
╚══════════════════════════════════════════════════════════════╝
"""
                print(eco_output)
            else:
                print(f"{TerminalColors.YELLOW}No economic data available{TerminalColors.ENDC}")
        except Exception as e:
            print(f"{TerminalColors.RED}Error retrieving economic status: {e}{TerminalColors.ENDC}")
    
    def interactive_mode(self):
        """Run the dashboard in interactive mode"""
        self.running = True
        
        try:
            while self.running:
                self.print_header()
                self.print_system_status()
                
                print(f"\n{TerminalColors.BOLD}Available Commands:{TerminalColors.ENDC}")
                print("1. Show Agent Status")
                print("2. Show Vault Assets")
                print("3. Show Economic Status")
                print("4. Start Self-Healing")
                print("5. Stop Self-Healing")
                print("6. Create Agent")
                print("7. Simulate Market Activity")
                print("8. Exit")
                
                choice = input("\nEnter command (1-8): ")
                
                if choice == "1":
                    self.print_agent_status()
                elif choice == "2":
                    self.print_vault_assets()
                elif choice == "3":
                    self.print_economic_status()
                elif choice == "4":
                    result = self_healing_service.start_monitoring()
                    status = "started" if result else "failed to start"
                    print(f"{TerminalColors.GREEN}Self-healing monitoring {status}{TerminalColors.ENDC}")
                elif choice == "5":
                    result = self_healing_service.stop_monitoring()
                    status = "stopped" if result else "failed to stop"
                    print(f"{TerminalColors.YELLOW}Self-healing monitoring {status}{TerminalColors.ENDC}")
                elif choice == "6":
                    self._create_agent_prompt()
                elif choice == "7":
                    self._simulate_market_activity()
                elif choice == "8":
                    print(f"{TerminalColors.YELLOW}Exiting ScrollChain Dashboard...{TerminalColors.ENDC}")
                    self.running = False
                    break
                else:
                    print(f"{TerminalColors.RED}Invalid choice. Please try again.{TerminalColors.ENDC}")
                
                if self.running:
                    input("\nPress Enter to continue...")
                    os.system('clear' if os.name == 'posix' else 'cls')
        
        except KeyboardInterrupt:
            print(f"\n{TerminalColors.YELLOW}Dashboard terminated by user{TerminalColors.ENDC}")
            self.running = False
    
    def _create_agent_prompt(self):
        """Prompt user to create a new agent"""
        print(f"\n{TerminalColors.BOLD}Create New Agent:{TerminalColors.ENDC}")
        
        agent_name = input("Agent Name: ")
        if not agent_name:
            print(f"{TerminalColors.RED}Agent name cannot be empty{TerminalColors.ENDC}")
            return
        
        traits_input = input("Traits (comma-separated): ")
        traits = [t.strip() for t in traits_input.split(",") if t.strip()]
        
        specialties_input = input("Specialties (comma-separated): ")
        specialties = [s.strip() for s in specialties_input.split(",") if s.strip()]
        
        description = input("Description (optional): ")
        
        # Create the agent
        result = agent_personality_service.mint_agent(
            name=agent_name,
            traits=traits,
            description=description,
            specialties=specialties
        )
        
        if "error" in result:
            print(f"{TerminalColors.RED}Error creating agent: {result['error']}{TerminalColors.ENDC}")
        else:
            print(f"{TerminalColors.GREEN}Agent created successfully:{TerminalColors.ENDC}")
            print(f"ID: {result.get('id')}")
            print(f"Name: {result.get('name')}")
            print(f"Status: {result.get('status')}")
    
    def _simulate_market_activity(self):
        """Prompt user to simulate market activity"""
        print(f"\n{TerminalColors.BOLD}Simulate Market Activity:{TerminalColors.ENDC}")
        
        try:
            days_input = input("Number of days to simulate (default: 30): ")
            days = int(days_input) if days_input.strip() else 30
            
            scale_input = input("Scale factor (default: 1.0): ")
            scale = float(scale_input) if scale_input.strip() else 1.0
            
            print(f"{TerminalColors.YELLOW}Running simulation for {days} days with scale factor {scale}...{TerminalColors.ENDC}")
            
            result = economic_grid_service.simulate_marketplace_activity(days=days, scale=scale)
            
            if "error" in result:
                print(f"{TerminalColors.RED}Error simulating market activity: {result['error']}{TerminalColors.ENDC}")
            else:
                print(f"{TerminalColors.GREEN}Simulation completed successfully:{TerminalColors.ENDC}")
                print(f"Events generated: {result.get('events_count')}")
                print(f"Days simulated: {result.get('days')}")
                print(f"Simulation log: {result.get('simulation_file')}")
        except ValueError:
            print(f"{TerminalColors.RED}Invalid input. Please enter numeric values.{TerminalColors.ENDC}")
    
    def run(self, args):
        """Run the dashboard with provided arguments"""
        if args.interactive:
            self.interactive_mode()
        else:
            self.print_header()
            self.print_system_status()
            
            if args.agents:
                self.print_agent_status()
            
            if args.vaults:
                self.print_vault_assets()
            
            if args.economics:
                self.print_economic_status()

def main():
    """Main entry point for the dashboard"""
    parser = argparse.ArgumentParser(description="ScrollChain Terminal Dashboard")
    parser.add_argument("-i", "--interactive", action="store_true", help="Run in interactive mode")
    parser.add_argument("-a", "--agents", action="store_true", help="Display agent status")
    parser.add_argument("-v", "--vaults", action="store_true", help="Display vault assets")
    parser.add_argument("-e", "--economics", action="store_true", help="Display economic status")
    
    args = parser.parse_args()
    
    # If no arguments, default to interactive mode
    if not (args.interactive or args.agents or args.vaults or args.economics):
        args.interactive = True
    
    # Create dashboard and run
    dashboard = ScrollchainDashboard()
    dashboard.run(args)

if __name__ == "__main__":
    main()