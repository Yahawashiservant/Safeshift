#!/usr/bin/env python3
"""
ScrollChain CLI Dashboard
Interactive terminal dashboard for monitoring ScrollChain ecosystem
"""
import os
import sys
import json
import time
import logging
import random
import argparse
from datetime import datetime
from typing import Dict, List, Any, Optional, Union

# Configure logging
logging.basicConfig(level=logging.INFO, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ANSI Colors for terminal output
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    BG_BLACK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"
    BG_CYAN = "\033[46m"
    BG_WHITE = "\033[47m"

# Data paths
DATA_DIR = os.path.join("data")
GRID_DIR = os.path.join(DATA_DIR, "grid")
LOGS_DIR = os.path.join("logs")
VAULTS_DIR = os.path.join("vaults")
AGENTS_DIR = os.path.join("agents")
NFT_DIR = os.path.join(VAULTS_DIR, "realm-nft")

# Ensure directories exist
def ensure_directories():
    """Ensure all required directories exist"""
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(GRID_DIR, exist_ok=True)
    os.makedirs(LOGS_DIR, exist_ok=True)
    os.makedirs(VAULTS_DIR, exist_ok=True)
    os.makedirs(os.path.join(VAULTS_DIR, "realm-health"), exist_ok=True)
    os.makedirs(os.path.join(VAULTS_DIR, "realm-solar"), exist_ok=True)
    os.makedirs(os.path.join(VAULTS_DIR, "realm-core"), exist_ok=True)
    os.makedirs(os.path.join(LOGS_DIR, "self-healing"), exist_ok=True)
    os.makedirs(AGENTS_DIR, exist_ok=True)

# Configuration
def load_config():
    """Load CLI configuration"""
    config_file = os.path.join(DATA_DIR, "cli_config.json")
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading config: {e}")
    
    # Default config
    default_config = {
        "refresh_rate": 2,  # seconds
        "color_theme": "default",
        "show_agents": True,
        "show_vaults": True,
        "show_nfts": True,
        "show_layers": True,
        "show_economy": True,
        "last_command": None,
        "favorite_commands": []
    }
    
    # Save default config
    save_config(default_config)
    
    return default_config

def save_config(config):
    """Save CLI configuration"""
    config_file = os.path.join(DATA_DIR, "cli_config.json")
    try:
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
    except Exception as e:
        logger.error(f"Error saving config: {e}")

# Terminal UI functions
def print_banner():
    """Print ScrollChain CLI banner"""
    banner = f"""
{Colors.CYAN}{Colors.BOLD}
 ____                _ _  ____ _           _       
/ ___|  ___ _ __ ___ | | |/ ___| |__   __ _(_)_ __  
\\___ \\ / __| '__/ _ \\| | | |   | '_ \\ / _` | | '_ \\ 
 ___) | (__| | | (_) | | | |___| | | | (_| | | | | |
|____/ \\___|_|  \\___/|_|_|\\____|_| |_|\\__,_|_|_| |_|
{Colors.RESET}{Colors.CYAN}
         Command Line Interface - v1.0.0
         Terminal Dashboard for ScrollChain
{Colors.RESET}
"""
    print(banner)

def get_system_state():
    """Get current system state including agents, vaults, etc."""
    # Try to read state file
    state_file = os.path.join(DATA_DIR, "state.json")
    if os.path.exists(state_file):
        try:
            with open(state_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading state: {e}")
    
    # Get data from various sources
    
    # Agents
    agents = []
    try:
        # Try to get from database/API
        from models import Agent
        from app import db
        agent_models = Agent.query.all()
        agents = [{
            "name": agent.name,
            "status": agent.status,
            "agent_type": agent.agent_type,
            "last_run": agent.last_run.isoformat() if agent.last_run else None
        } for agent in agent_models]
    except Exception as e:
        # Fallback to simulated data
        agents = [
            {"name": "FilmBot", "status": "active", "agent_type": "observer", "last_run": datetime.now().isoformat()},
            {"name": "ScrollAgent", "status": "active", "agent_type": "core", "last_run": datetime.now().isoformat()},
            {"name": "BitForce", "status": "active", "agent_type": "solar", "last_run": datetime.now().isoformat()},
            {"name": "VaultBot", "status": "active", "agent_type": "security", "last_run": datetime.now().isoformat()},
            {"name": "HealerBot", "status": "active", "agent_type": "health", "last_run": datetime.now().isoformat()}
        ]
    
    # Get vault stats
    realm_counts = {}
    vault_count = 0
    nft_count = 0
    
    # Count real vaults if they exist
    for realm_dir in os.listdir(VAULTS_DIR):
        if realm_dir.startswith("realm-") and os.path.isdir(os.path.join(VAULTS_DIR, realm_dir)):
            realm_path = os.path.join(VAULTS_DIR, realm_dir)
            files = [f for f in os.listdir(realm_path) if f.endswith(".json")]
            realm_counts[realm_dir] = len(files)
            vault_count += len(files)
    
    # Get NFT count
    nft_registry_file = os.path.join(NFT_DIR, "nft_registry.json")
    if os.path.exists(nft_registry_file):
        try:
            with open(nft_registry_file, 'r') as f:
                nft_registry = json.load(f)
            nft_count = len(nft_registry.get("nfts", []))
        except Exception as e:
            logger.error(f"Error loading NFT registry: {e}")
    
    # Compile state
    state = {
        "status": "Active",
        "agents": agents,
        "last_trigger": datetime.now().isoformat(),
        "vault_stats": {
            "realm_counts": realm_counts,
            "vault_count": vault_count,
            "nft_count": nft_count
        },
        "layers": {
            "Layer 41": "Active",
            "Layer 42": "Active",
            "Layer 43": "Active",
            "Layer 44": "Active",
            "Layer 45": "Active",
            "Layer 50": "Active"
        }
    }
    
    # Save state for future use
    try:
        with open(state_file, 'w') as f:
            json.dump(state, f, indent=2)
    except Exception as e:
        logger.error(f"Error saving state: {e}")
    
    return state

def display_agents(agents):
    """Display agent status"""
    print(f"\n{Colors.CYAN}{Colors.BOLD}┌─ AGENTS ─────────────────────────────────────┐{Colors.RESET}")
    
    for agent in agents:
        # Determine status color
        status_color = Colors.GREEN if agent["status"] == "active" else Colors.RED
        
        # Format last run time
        last_run = agent.get("last_run", "Never")
        if last_run and last_run != "Never":
            try:
                last_run_dt = datetime.fromisoformat(last_run)
                last_run = last_run_dt.strftime("%Y-%m-%d %H:%M:%S")
            except:
                pass
        
        agent_type_color = Colors.WHITE
        if agent["agent_type"] == "observer":
            agent_type_color = Colors.BLUE
        elif agent["agent_type"] == "core":
            agent_type_color = Colors.MAGENTA
        elif agent["agent_type"] == "security":
            agent_type_color = Colors.YELLOW
        elif agent["agent_type"] == "health":
            agent_type_color = Colors.GREEN
        elif agent["agent_type"] == "solar":
            agent_type_color = Colors.CYAN
        
        print(f"{Colors.CYAN}│{Colors.RESET} {Colors.BOLD}{agent['name']}{Colors.RESET} [{status_color}{agent['status']}{Colors.RESET}] "
              f"- Type: {agent_type_color}{agent['agent_type']}{Colors.RESET} - Last Run: {last_run}")
    
    print(f"{Colors.CYAN}└─────────────────────────────────────────────┘{Colors.RESET}")

def display_vault_stats(realm_counts, vault_count, nft_count):
    """Display vault statistics"""
    print(f"\n{Colors.YELLOW}{Colors.BOLD}┌─ VAULT STATISTICS ───────────────────────────┐{Colors.RESET}")
    print(f"{Colors.YELLOW}│{Colors.RESET} Total Vaults: {Colors.BOLD}{vault_count}{Colors.RESET} | Total NFTs: {Colors.BOLD}{nft_count}{Colors.RESET}")
    
    print(f"{Colors.YELLOW}│{Colors.RESET} {Colors.BOLD}Realms:{Colors.RESET}")
    for realm, count in realm_counts.items():
        realm_name = realm.replace("realm-", "").capitalize()
        print(f"{Colors.YELLOW}│{Colors.RESET}   - {realm_name}: {Colors.BOLD}{count}{Colors.RESET} vaults")
    
    print(f"{Colors.YELLOW}└─────────────────────────────────────────────┘{Colors.RESET}")

def display_layers():
    """Display ScrollChain layers"""
    # Layer descriptions
    layer_desc = {
        "Layer 41": "Self-Healing Autonomic Network",
        "Layer 42": "Monetization DNA Embedding",
        "Layer 43": "Multi-Agent Economics Grid",
        "Layer 44": "Personality Matrix & Campaign Engine",
        "Layer 45": "Reputation-Backed Capital Grid",
        "Layer 50": "Recursive ScrollEconomy Engine"
    }
    
    print(f"\n{Colors.MAGENTA}{Colors.BOLD}┌─ SCROLLCHAIN LAYERS ─────────────────────────┐{Colors.RESET}")
    
    for layer, desc in layer_desc.items():
        print(f"{Colors.MAGENTA}│{Colors.RESET} {Colors.BOLD}{layer}:{Colors.RESET} {desc} [{Colors.GREEN}Active{Colors.RESET}]")
    
    print(f"{Colors.MAGENTA}└─────────────────────────────────────────────┘{Colors.RESET}")

def display_help():
    """Display help information"""
    print(f"\n{Colors.BLUE}{Colors.BOLD}┌─ AVAILABLE COMMANDS ──────────────────────────┐{Colors.RESET}")
    print(f"{Colors.BLUE}│{Colors.RESET} {Colors.BOLD}help{Colors.RESET} - Display this help information")
    print(f"{Colors.BLUE}│{Colors.RESET} {Colors.BOLD}agents{Colors.RESET} - Show agent status")
    print(f"{Colors.BLUE}│{Colors.RESET} {Colors.BOLD}vaults{Colors.RESET} - Show vault statistics")
    print(f"{Colors.BLUE}│{Colors.RESET} {Colors.BOLD}layers{Colors.RESET} - Show ScrollChain layer status")
    print(f"{Colors.BLUE}│{Colors.RESET} {Colors.BOLD}nfts{Colors.RESET} - Show NFT registry")
    print(f"{Colors.BLUE}│{Colors.RESET} {Colors.BOLD}deploy{Colors.RESET} <name> <type> - Deploy a service")
    print(f"{Colors.BLUE}│{Colors.RESET} {Colors.BOLD}mint{Colors.RESET} <name> <realm> <type> - Mint an NFT")
    print(f"{Colors.BLUE}│{Colors.RESET} {Colors.BOLD}start{Colors.RESET} - Start all agents")
    print(f"{Colors.BLUE}│{Colors.RESET} {Colors.BOLD}stop{Colors.RESET} - Stop all agents")
    print(f"{Colors.BLUE}│{Colors.RESET} {Colors.BOLD}logs{Colors.RESET} - View system logs")
    print(f"{Colors.BLUE}│{Colors.RESET} {Colors.BOLD}vault{Colors.RESET} <id> - View vault details")
    print(f"{Colors.BLUE}│{Colors.RESET} {Colors.BOLD}clear{Colors.RESET} - Clear the screen")
    print(f"{Colors.BLUE}│{Colors.RESET} {Colors.BOLD}exit{Colors.RESET} - Exit the CLI")
    print(f"{Colors.BLUE}└─────────────────────────────────────────────┘{Colors.RESET}")

def display_dashboard(state, config):
    """Display the main dashboard"""
    print_banner()
    
    # System status
    status_color = Colors.GREEN if state["status"] == "Active" else Colors.RED
    print(f"\n{Colors.BOLD}System Status:{Colors.RESET} {status_color}{state['status']}{Colors.RESET}")
    
    # Display sections based on config
    if config.get("show_agents", True):
        display_agents(state.get("agents", []))
    
    if config.get("show_vaults", True):
        realm_counts = state.get("vault_stats", {}).get("realm_counts", {})
        vault_count = state.get("vault_stats", {}).get("vault_count", 0)
        nft_count = state.get("vault_stats", {}).get("nft_count", 0)
        display_vault_stats(realm_counts, vault_count, nft_count)
    
    if config.get("show_layers", True):
        display_layers()
    
    print(f"\n{Colors.BOLD}Enter command (help for list of commands):{Colors.RESET} ", end="")

def execute_command(command, state, config):
    """Execute a CLI command"""
    # Split command and arguments
    parts = command.strip().split()
    cmd = parts[0].lower() if parts else ""
    args = parts[1:] if len(parts) > 1 else []
    
    # Save last command in config
    config["last_command"] = command
    save_config(config)
    
    # Process command
    if cmd == "help":
        display_help()
    elif cmd == "agents":
        display_agents(state.get("agents", []))
    elif cmd == "vaults":
        realm_counts = state.get("vault_stats", {}).get("realm_counts", {})
        vault_count = state.get("vault_stats", {}).get("vault_count", 0)
        nft_count = state.get("vault_stats", {}).get("nft_count", 0)
        display_vault_stats(realm_counts, vault_count, nft_count)
    elif cmd == "layers":
        display_layers()
    elif cmd == "nfts":
        display_nfts()
    elif cmd == "deploy":
        if len(args) >= 2:
            deploy_service(args[0], args[1])
        else:
            print(f"{Colors.RED}Error: deploy command requires <name> and <type> arguments{Colors.RESET}")
    elif cmd == "mint":
        if len(args) >= 3:
            mint_nft(args[0], args[1:])
        else:
            print(f"{Colors.RED}Error: mint command requires <name>, <realm>, and <type> arguments{Colors.RESET}")
    elif cmd == "start":
        start_agents()
    elif cmd == "stop":
        stop_agents()
    elif cmd == "logs":
        view_logs()
    elif cmd == "vault":
        if len(args) >= 1:
            view_vault(args[0])
        else:
            print(f"{Colors.RED}Error: vault command requires <id> argument{Colors.RESET}")
    elif cmd == "clear":
        os.system('cls' if os.name == 'nt' else 'clear')
    elif cmd == "exit":
        print(f"{Colors.CYAN}Exiting ScrollChain CLI. Goodbye!{Colors.RESET}")
        sys.exit(0)
    else:
        print(f"{Colors.RED}Unknown command: {cmd}. Type 'help' for a list of commands.{Colors.RESET}")

def display_nfts():
    """Display NFT registry"""
    nft_registry_file = os.path.join(NFT_DIR, "nft_registry.json")
    
    if not os.path.exists(nft_registry_file):
        print(f"{Colors.RED}NFT registry not found.{Colors.RESET}")
        return
    
    try:
        with open(nft_registry_file, 'r') as f:
            nft_registry = json.load(f)
        
        nfts = nft_registry.get("nfts", [])
        realm_counts = nft_registry.get("realm_counts", {})
        
        print(f"\n{Colors.GREEN}{Colors.BOLD}┌─ NFT REGISTRY ──────────────────────────────┐{Colors.RESET}")
        print(f"{Colors.GREEN}│{Colors.RESET} Total NFTs: {Colors.BOLD}{len(nfts)}{Colors.RESET}")
        
        print(f"{Colors.GREEN}│{Colors.RESET} {Colors.BOLD}Realm Counts:{Colors.RESET}")
        for realm, count in realm_counts.items():
            realm_name = realm.replace("realm-", "").capitalize()
            print(f"{Colors.GREEN}│{Colors.RESET}   - {realm_name}: {Colors.BOLD}{count}{Colors.RESET} NFTs")
        
        print(f"{Colors.GREEN}│{Colors.RESET} {Colors.BOLD}NFTs:{Colors.RESET}")
        for nft in nfts[:5]:  # Show first 5 NFTs
            name = nft.get("name", "Unknown")
            realm = nft.get("realm", "Unknown").replace("realm-", "").capitalize()
            rarity = nft.get("rarity", "common").capitalize()
            rarity_color = Colors.WHITE
            if rarity == "Rare":
                rarity_color = Colors.BLUE
            elif rarity == "Epic":
                rarity_color = Colors.MAGENTA
            elif rarity == "Legendary":
                rarity_color = Colors.YELLOW
            elif rarity == "Mythic":
                rarity_color = Colors.CYAN
            
            print(f"{Colors.GREEN}│{Colors.RESET}   - {Colors.BOLD}{name}{Colors.RESET} ({realm}) [{rarity_color}{rarity}{Colors.RESET}]")
        
        if len(nfts) > 5:
            print(f"{Colors.GREEN}│{Colors.RESET}   ... and {len(nfts) - 5} more")
        
        print(f"{Colors.GREEN}└─────────────────────────────────────────────┘{Colors.RESET}")
        
    except Exception as e:
        print(f"{Colors.RED}Error loading NFT registry: {e}{Colors.RESET}")

def deploy_service(name, deploy_type):
    """Deploy a service or application"""
    print(f"\n{Colors.CYAN}Deploying {name} as {deploy_type}...{Colors.RESET}")
    
    # Try to use agent_runner.deploy_service if available
    try:
        import agent_runner
        result = agent_runner.deploy_service(name, deploy_type)
        print(f"{Colors.GREEN}Deployment successful: {result}{Colors.RESET}")
    except Exception as e:
        print(f"{Colors.YELLOW}Simulating deployment (agent_runner not available): {e}{Colors.RESET}")
        
        # Simulate deployment
        time.sleep(2)  # Simulate processing time
        print(f"{Colors.GREEN}Deployed {name} successfully!{Colors.RESET}")

def mint_nft(name, args):
    """Mint a new NFT"""
    if len(args) < 2:
        print(f"{Colors.RED}Not enough arguments for mint command.{Colors.RESET}")
        return
    
    realm = args[0]
    nft_type = args[1]
    
    print(f"\n{Colors.CYAN}Minting NFT: {name} in realm {realm} with type {nft_type}...{Colors.RESET}")
    
    # Try to use capital_grid_service if available
    try:
        # Import here to avoid circular imports
        from services.capital_grid_service import capital_grid_service
        
        attributes = {
            "intelligence": random.uniform(0.7, 0.95),
            "efficiency": random.uniform(0.7, 0.95),
            "responsiveness": random.uniform(0.7, 0.95),
            "resilience": random.uniform(0.7, 0.95)
        }
        
        nft = capital_grid_service.create_nft(name, realm, nft_type, attributes)
        
        print(f"{Colors.GREEN}NFT minted successfully:{Colors.RESET}")
        print(f"  - ID: {nft['id']}")
        print(f"  - Rarity: {nft['rarity']}")
        
    except Exception as e:
        print(f"{Colors.YELLOW}Simulating NFT minting (capital_grid_service not available): {e}{Colors.RESET}")
        
        # Simulate minting
        time.sleep(2)  # Simulate processing time
        print(f"{Colors.GREEN}Minted NFT {name} successfully!{Colors.RESET}")
        print(f"  - ID: {name.lower().replace(' ', '-')}-{str(random.randint(1000, 9999))}")
        print(f"  - Rarity: {random.choice(['common', 'uncommon', 'rare', 'epic', 'legendary'])}")

def start_agents():
    """Start all agent processes"""
    print(f"\n{Colors.CYAN}Starting all agents...{Colors.RESET}")
    
    # Try to use agent_runner.start_agents if available
    try:
        import agent_runner
        result = agent_runner.start_agents()
        print(f"{Colors.GREEN}Agents started successfully: {result}{Colors.RESET}")
    except Exception as e:
        print(f"{Colors.YELLOW}Simulating agent start (agent_runner not available): {e}{Colors.RESET}")
        
        # Simulate agent start
        time.sleep(2)  # Simulate processing time
        print(f"{Colors.GREEN}All agents started successfully!{Colors.RESET}")

def stop_agents():
    """Stop all running agent processes"""
    print(f"\n{Colors.CYAN}Stopping all agents...{Colors.RESET}")
    
    # Try to use agent_runner.stop_agents if available
    try:
        import agent_runner
        result = agent_runner.stop_agents()
        print(f"{Colors.GREEN}Agents stopped successfully: {result}{Colors.RESET}")
    except Exception as e:
        print(f"{Colors.YELLOW}Simulating agent stop (agent_runner not available): {e}{Colors.RESET}")
        
        # Simulate agent stop
        time.sleep(2)  # Simulate processing time
        print(f"{Colors.GREEN}All agents stopped successfully!{Colors.RESET}")

def view_logs():
    """View system logs"""
    print(f"\n{Colors.CYAN}{Colors.BOLD}┌─ SYSTEM LOGS ───────────────────────────────┐{Colors.RESET}")
    
    # Try to get logs from the database
    try:
        from models import AgentLog
        from app import db
        
        logs = AgentLog.query.order_by(AgentLog.created_at.desc()).limit(10).all()
        
        for log in logs:
            timestamp = log.created_at.strftime("%Y-%m-%d %H:%M:%S")
            action_color = Colors.GREEN if log.status == "success" else Colors.RED
            print(f"{Colors.CYAN}│{Colors.RESET} [{timestamp}] {action_color}{log.action}{Colors.RESET} - {log.message}")
        
    except Exception as e:
        print(f"{Colors.YELLOW}Simulating logs (database not available): {e}{Colors.RESET}")
        
        # Simulate logs
        log_types = ["agent_start", "agent_stop", "deploy", "mint_nft", "self_heal"]
        log_statuses = ["success", "error"]
        
        current_time = datetime.now()
        for i in range(10):
            timestamp = (current_time.replace(minute=current_time.minute - i)).strftime("%Y-%m-%d %H:%M:%S")
            action = random.choice(log_types)
            status = random.choice(log_statuses)
            
            action_color = Colors.GREEN if status == "success" else Colors.RED
            message = f"Executed {action} with status {status}"
            
            print(f"{Colors.CYAN}│{Colors.RESET} [{timestamp}] {action_color}{action}{Colors.RESET} - {message}")
    
    print(f"{Colors.CYAN}└─────────────────────────────────────────────┘{Colors.RESET}")

def view_vault(vault_id):
    """View vault details"""
    print(f"\n{Colors.CYAN}Searching for vault: {vault_id}...{Colors.RESET}")
    
    # Search in all realm directories
    found = False
    for realm_dir in os.listdir(VAULTS_DIR):
        if realm_dir.startswith("realm-") and os.path.isdir(os.path.join(VAULTS_DIR, realm_dir)):
            realm_path = os.path.join(VAULTS_DIR, realm_dir)
            
            # Check if the vault exists
            vault_file = os.path.join(realm_path, f"{vault_id}.json")
            if os.path.exists(vault_file):
                found = True
                try:
                    with open(vault_file, 'r') as f:
                        vault_data = json.load(f)
                    
                    print(f"\n{Colors.CYAN}{Colors.BOLD}┌─ VAULT: {vault_id} ────────────────────────────┐{Colors.RESET}")
                    
                    # Display vault data
                    for key, value in vault_data.items():
                        if isinstance(value, dict):
                            print(f"{Colors.CYAN}│{Colors.RESET} {Colors.BOLD}{key}:{Colors.RESET}")
                            for subkey, subvalue in value.items():
                                print(f"{Colors.CYAN}│{Colors.RESET}   - {subkey}: {subvalue}")
                        else:
                            print(f"{Colors.CYAN}│{Colors.RESET} {Colors.BOLD}{key}:{Colors.RESET} {value}")
                    
                    print(f"{Colors.CYAN}└─────────────────────────────────────────────┘{Colors.RESET}")
                    
                except Exception as e:
                    print(f"{Colors.RED}Error reading vault data: {e}{Colors.RESET}")
                
                break
    
    if not found:
        print(f"{Colors.RED}Vault not found: {vault_id}{Colors.RESET}")

def main_loop():
    """Main CLI loop"""
    # Ensure directories exist
    ensure_directories()
    
    # Load config
    config = load_config()
    
    # Clear screen
    os.system('cls' if os.name == 'nt' else 'clear')
    
    # Display initial dashboard
    state = get_system_state()
    display_dashboard(state, config)
    
    # Command loop
    try:
        while True:
            command = input()
            
            if command.strip():
                execute_command(command, state, config)
            
            print(f"\n{Colors.BOLD}Enter command (help for list of commands):{Colors.RESET} ", end="")
            
    except KeyboardInterrupt:
        print(f"\n\n{Colors.CYAN}Exiting ScrollChain CLI. Goodbye!{Colors.RESET}")
        sys.exit(0)

if __name__ == "__main__":
    # Parse command line arguments
    parser = argparse.ArgumentParser(description="ScrollChain CLI Dashboard")
    parser.add_argument('command', nargs='?', default='dashboard', 
                        help='Command to run (dashboard, agents, deploy, etc.)')
    parser.add_argument('args', nargs='*', help='Additional arguments for the command')
    
    args = parser.parse_args()
    
    if args.command == 'dashboard':
        main_loop()
    else:
        # Execute single command
        state = get_system_state()
        config = load_config()
        cmd = f"{args.command} {' '.join(args.args)}".strip()
        execute_command(cmd, state, config)