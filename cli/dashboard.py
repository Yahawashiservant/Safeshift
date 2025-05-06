#!/usr/bin/env python3
"""
ScrollChain Terminal CLI Dashboard
Provides a command-line interface for monitoring and managing the ScrollChain ecosystem.
"""

import os
import json
import argparse
import sys
import time
from datetime import datetime
import requests
from tabulate import tabulate
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("scrollchain-cli")

# Constants
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
VAULTS_DIR = os.path.join(BASE_DIR, "vaults")
LOGS_DIR = os.path.join(BASE_DIR, "logs")
CONFIG_FILE = os.path.join(DATA_DIR, "cli_config.json")
API_URL = "http://localhost:5000/api"

# ANSI color codes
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

# Make sure directories exist
def ensure_directories():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(VAULTS_DIR, exist_ok=True)
    os.makedirs(LOGS_DIR, exist_ok=True)
    os.makedirs(os.path.join(VAULTS_DIR, "realm-nft"), exist_ok=True)
    os.makedirs(os.path.join(VAULTS_DIR, "reputation"), exist_ok=True)

# Load configuration
def load_config():
    if not os.path.exists(CONFIG_FILE):
        default_config = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "last_command": None,
            "api_url": API_URL,
            "active_realm": "core",
            "user_id": "admin",
            "theme": "default"
        }
        
        with open(CONFIG_FILE, 'w') as f:
            json.dump(default_config, f, indent=2)
        
        return default_config
    
    try:
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error loading config: {e}")
        return {
            "version": "1.0",
            "api_url": API_URL,
            "active_realm": "core"
        }

# Save configuration
def save_config(config):
    config["updated_at"] = datetime.utcnow().isoformat()
    
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)
    except Exception as e:
        logger.error(f"Error saving config: {e}")

# Print ScrollChain ASCII art banner
def print_banner():
    banner = f"""
{Colors.CYAN}
  ____                 _ _  ____ _           _       
 / ___|  ___ _ __ ___ | | |/ ___| |__   __ _(_)_ __  
 \\___ \\ / __| '__/ _ \\| | | |   | '_ \\ / _` | | '_ \\ 
  ___) | (__| | | (_) | | | |___| | | | (_| | | | | |
 |____/ \\___|_|  \\___/|_|_|\\____|_| |_|\\__,_|_|_| |_|
                                                     
 Command Center - Terminal Dashboard v1.0
 Layers 41-50 Activated
{Colors.RESET}"""
    
    print(banner)

# Get system state
def get_system_state():
    # Count vaults
    vault_count = 0
    realm_counts = {}
    
    for root, dirs, files in os.walk(VAULTS_DIR):
        for file in files:
            if file.endswith('.json'):
                vault_count += 1
                
                # Count by realm
                realm = os.path.basename(root)
                if realm.startswith('realm-'):
                    realm_counts[realm] = realm_counts.get(realm, 0) + 1
    
    # Count NFTs
    nft_count = 0
    nft_dir = os.path.join(VAULTS_DIR, "realm-nft")
    if os.path.exists(nft_dir):
        nft_count = len([f for f in os.listdir(nft_dir) if f.endswith('.json')])
    
    # Check agent status
    agents = []
    agent_state_file = os.path.join(DATA_DIR, "state.json")
    if os.path.exists(agent_state_file):
        try:
            with open(agent_state_file, 'r') as f:
                state = json.load(f)
            
            if "agents" in state:
                agents = state["agents"]
        except Exception as e:
            logger.error(f"Error loading agent state: {e}")
    
    # Try to get data from API
    api_status = "Unknown"
    try:
        response = requests.get(f"{API_URL}/agents", timeout=2)
        if response.status_code == 200:
            api_status = "Online"
    except Exception:
        api_status = "Offline"
    
    return {
        "vault_count": vault_count,
        "realm_counts": realm_counts,
        "nft_count": nft_count,
        "agents": agents,
        "api_status": api_status,
        "timestamp": datetime.utcnow().isoformat()
    }

# Display agents table
def display_agents(agents):
    agent_data = []
    
    for agent in agents:
        status_color = Colors.GREEN if agent["status"] == "active" else Colors.RED
        status = f"{status_color}{agent['status']}{Colors.RESET}"
        
        agent_data.append([
            agent["name"],
            status,
            agent.get("agent_type", "Unknown"),
            agent.get("last_run", "Never")
        ])
    
    print(f"\n{Colors.BOLD}{Colors.CYAN}Active Agents:{Colors.RESET}")
    print(tabulate(agent_data, headers=["Name", "Status", "Type", "Last Run"], tablefmt="grid"))

# Display vault statistics
def display_vault_stats(realm_counts, vault_count, nft_count):
    realm_data = []
    
    for realm, count in realm_counts.items():
        realm_data.append([realm, count])
    
    print(f"\n{Colors.BOLD}{Colors.CYAN}Vault Statistics:{Colors.RESET}")
    print(tabulate(realm_data, headers=["Realm", "Count"], tablefmt="grid"))
    print(f"\n{Colors.BOLD}Total Vaults:{Colors.RESET} {vault_count}")
    print(f"{Colors.BOLD}Total NFTs:{Colors.RESET} {nft_count}")

# Display layers information
def display_layers():
    print(f"\n{Colors.BOLD}{Colors.CYAN}ScrollChain Layers:{Colors.RESET}")
    layers = [
        ["41", "Self-Healing Autonomic Network", "Active"],
        ["42", "Monetization DNA Embedding", "Active"],
        ["43", "Multi-Agent Economics Grid", "Active"],
        ["44", "Campaign Engine", "Active"],
        ["45", "Reputation-Backed Capital Grid", "Active"],
        ["46", "Agent Cloning Engine", "Ready"],
        ["47", "Memory DNA Recovery", "Ready"],
        ["48", "DAO Liquidity Wrapping", "Ready"],
        ["49", "Energy Index Token Valuation", "Ready"],
        ["50", "Quantum Liquidity Mesh", "Ready"],
    ]
    
    layer_data = []
    for layer in layers:
        status_color = Colors.GREEN if layer[2] == "Active" else Colors.YELLOW
        status = f"{status_color}{layer[2]}{Colors.RESET}"
        layer_data.append([layer[0], layer[1], status])
    
    print(tabulate(layer_data, headers=["ID", "Layer", "Status"], tablefmt="grid"))

# Display help information
def display_help():
    print(f"\n{Colors.BOLD}{Colors.CYAN}Available Commands:{Colors.RESET}")
    commands = [
        ["help", "Display this help information"],
        ["stat", "Display system statistics"],
        ["agents", "List all agents and their status"],
        ["nfts", "List all NFTs in the system"],
        ["realm <name>", "Set active realm"],
        ["deploy <name>", "Deploy a service or application"],
        ["mint <name>", "Mint a new NFT"],
        ["start", "Start agent processes"],
        ["stop", "Stop agent processes"],
        ["logs", "View recent system logs"],
        ["vault <id>", "View vault details"],
        ["exit", "Exit the dashboard"]
    ]
    
    print(tabulate(commands, headers=["Command", "Description"], tablefmt="grid"))

# Display main dashboard
def display_dashboard(state, config):
    os.system('cls' if os.name == 'nt' else 'clear')
    print_banner()
    
    # Display active realm
    print(f"{Colors.BOLD}Active Realm:{Colors.RESET} {config['active_realm']}")
    print(f"{Colors.BOLD}API Status:{Colors.RESET} {state['api_status']}")
    print(f"{Colors.BOLD}Last Update:{Colors.RESET} {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Display agents
    if state["agents"]:
        display_agents(state["agents"])
    
    # Display vault statistics
    display_vault_stats(state["realm_counts"], state["vault_count"], state["nft_count"])
    
    # Display layers
    display_layers()
    
    # Command prompt
    print(f"\n{Colors.BOLD}{Colors.CYAN}Enter command (or 'help' for commands):{Colors.RESET}")

# Execute command
def execute_command(command, state, config):
    parts = command.strip().split()
    cmd = parts[0].lower() if parts else ""
    args = parts[1:] if len(parts) > 1 else []
    
    # Update last command
    config["last_command"] = command
    save_config(config)
    
    if cmd == "help":
        display_help()
    
    elif cmd == "stat" or cmd == "stats":
        display_dashboard(state, config)
    
    elif cmd == "agents":
        display_agents(state["agents"])
    
    elif cmd == "nfts":
        display_nfts()
    
    elif cmd == "realm" and args:
        realm_name = args[0]
        config["active_realm"] = realm_name
        save_config(config)
        print(f"{Colors.GREEN}Active realm set to: {realm_name}{Colors.RESET}")
    
    elif cmd == "deploy" and args:
        name = args[0]
        deploy_type = args[1] if len(args) > 1 else "standard"
        deploy_service(name, deploy_type)
    
    elif cmd == "mint" and args:
        name = args[0]
        mint_nft(name, args[1:])
    
    elif cmd == "start":
        start_agents()
    
    elif cmd == "stop":
        stop_agents()
    
    elif cmd == "logs":
        view_logs()
    
    elif cmd == "vault" and args:
        vault_id = args[0]
        view_vault(vault_id)
    
    elif cmd == "exit" or cmd == "quit":
        print(f"{Colors.CYAN}Exiting ScrollChain CLI Dashboard...{Colors.RESET}")
        sys.exit(0)
    
    else:
        print(f"{Colors.RED}Unknown command: {command}{Colors.RESET}")
        print("Type 'help' for available commands")

# List NFTs
def display_nfts():
    print(f"\n{Colors.BOLD}{Colors.CYAN}ScrollChain NFTs:{Colors.RESET}")
    
    nft_dir = os.path.join(VAULTS_DIR, "realm-nft")
    if not os.path.exists(nft_dir):
        print(f"{Colors.RED}NFT directory not found{Colors.RESET}")
        return
    
    nft_files = [f for f in os.listdir(nft_dir) if f.endswith('.json')]
    
    if not nft_files:
        print(f"{Colors.YELLOW}No NFTs found{Colors.RESET}")
        return
    
    nft_data = []
    for nft_file in nft_files:
        try:
            with open(os.path.join(nft_dir, nft_file), 'r') as f:
                nft = json.load(f)
            
            nft_data.append([
                nft.get("id", "Unknown"),
                nft.get("name", "Unknown"),
                nft.get("realm", "Unknown"),
                nft.get("cid", "Unknown"),
                nft.get("created_at", "Unknown")
            ])
        except Exception as e:
            logger.error(f"Error loading NFT {nft_file}: {e}")
    
    print(tabulate(nft_data, headers=["ID", "Name", "Realm", "CID", "Created At"], tablefmt="grid"))

# Deploy service
def deploy_service(name, deploy_type):
    print(f"{Colors.CYAN}Deploying service: {name} (Type: {deploy_type}){Colors.RESET}")
    
    try:
        # Call the API to deploy the service
        response = requests.post(
            f"{API_URL}/command",
            json={
                "action": "deploy",
                "name": name,
                "type": deploy_type
            }
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"{Colors.GREEN}Deployment successful: {result.get('message', '')}{Colors.RESET}")
        else:
            print(f"{Colors.RED}Deployment failed: {response.text}{Colors.RESET}")
    
    except Exception as e:
        print(f"{Colors.RED}Error deploying service: {str(e)}{Colors.RESET}")

# Mint NFT
def mint_nft(name, args):
    print(f"{Colors.CYAN}Minting NFT: {name}{Colors.RESET}")
    
    # Parse args
    realm = args[0] if len(args) > 0 else "realm-core"
    purpose = args[1] if len(args) > 1 else "General purpose NFT"
    
    try:
        # Call the API to mint a new NFT
        response = requests.post(
            f"{API_URL}/grid/create_nfts",
            json={
                "name": name,
                "realm": realm,
                "purpose": purpose
            }
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"{Colors.GREEN}NFT minted successfully{Colors.RESET}")
        else:
            print(f"{Colors.RED}Minting failed: {response.text}{Colors.RESET}")
    
    except Exception as e:
        print(f"{Colors.RED}Error minting NFT: {str(e)}{Colors.RESET}")

# Start agents
def start_agents():
    print(f"{Colors.CYAN}Starting agent processes...{Colors.RESET}")
    
    try:
        # Call the API to start agents
        response = requests.post(
            f"{API_URL}/command",
            json={"action": "start_agents"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"{Colors.GREEN}Agents started: {result.get('message', '')}{Colors.RESET}")
        else:
            print(f"{Colors.RED}Starting agents failed: {response.text}{Colors.RESET}")
    
    except Exception as e:
        print(f"{Colors.RED}Error starting agents: {str(e)}{Colors.RESET}")

# Stop agents
def stop_agents():
    print(f"{Colors.CYAN}Stopping agent processes...{Colors.RESET}")
    
    try:
        # Call the API to stop agents
        response = requests.post(
            f"{API_URL}/command",
            json={"action": "stop_agents"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"{Colors.GREEN}Agents stopped: {result.get('message', '')}{Colors.RESET}")
        else:
            print(f"{Colors.RED}Stopping agents failed: {response.text}{Colors.RESET}")
    
    except Exception as e:
        print(f"{Colors.RED}Error stopping agents: {str(e)}{Colors.RESET}")

# View logs
def view_logs():
    print(f"\n{Colors.BOLD}{Colors.CYAN}Recent System Logs:{Colors.RESET}")
    
    try:
        # Call the API to get logs
        response = requests.get(f"{API_URL}/logs")
        
        if response.status_code == 200:
            logs = response.json()
            
            log_data = []
            for log in logs[:10]:  # Show last 10 logs
                log_data.append([
                    log.get("timestamp", "Unknown"),
                    log.get("agent", "System"),
                    log.get("action", "Unknown"),
                    log.get("message", "")
                ])
            
            print(tabulate(log_data, headers=["Timestamp", "Agent", "Action", "Message"], tablefmt="grid"))
        else:
            print(f"{Colors.RED}Failed to retrieve logs: {response.text}{Colors.RESET}")
    
    except Exception as e:
        print(f"{Colors.RED}Error retrieving logs: {str(e)}{Colors.RESET}")
        
        # Fallback to reading log files
        log_files = [f for f in os.listdir(LOGS_DIR) if f.endswith('.log') or f.endswith('.json')]
        if log_files:
            print(f"\n{Colors.YELLOW}Available log files:{Colors.RESET}")
            for idx, log_file in enumerate(log_files):
                print(f"{idx+1}. {log_file}")

# View vault details
def view_vault(vault_id):
    print(f"{Colors.CYAN}Viewing vault: {vault_id}{Colors.RESET}")
    
    # Search for vault file
    vault_file = None
    for root, dirs, files in os.walk(VAULTS_DIR):
        for file in files:
            if file.startswith(vault_id) and file.endswith('.json'):
                vault_file = os.path.join(root, file)
                break
        if vault_file:
            break
    
    if not vault_file:
        print(f"{Colors.RED}Vault not found: {vault_id}{Colors.RESET}")
        return
    
    try:
        with open(vault_file, 'r') as f:
            vault = json.load(f)
        
        print(f"\n{Colors.BOLD}{Colors.CYAN}Vault Details:{Colors.RESET}")
        print(f"{Colors.BOLD}ID:{Colors.RESET} {vault.get('id', 'Unknown')}")
        print(f"{Colors.BOLD}Name:{Colors.RESET} {vault.get('name', 'Unknown')}")
        print(f"{Colors.BOLD}Realm:{Colors.RESET} {vault.get('realm', 'Unknown')}")
        print(f"{Colors.BOLD}Created:{Colors.RESET} {vault.get('created_at', 'Unknown')}")
        
        if "attributes" in vault:
            print(f"\n{Colors.BOLD}{Colors.CYAN}Attributes:{Colors.RESET}")
            for key, value in vault["attributes"].items():
                print(f"{Colors.BOLD}{key}:{Colors.RESET} {value}")
        
        if "monetization_dna" in vault:
            print(f"\n{Colors.BOLD}{Colors.CYAN}Monetization DNA:{Colors.RESET}")
            dna = vault["monetization_dna"]
            
            if "royalty" in dna:
                print(f"\n{Colors.BOLD}Royalties:{Colors.RESET}")
                for key, value in dna["royalty"].items():
                    print(f"  {key}: {value}%")
            
            print(f"{Colors.BOLD}Yield Profile:{Colors.RESET} {dna.get('yield_profile', 'Unknown')}")
            
            if "revenue_streams" in dna:
                print(f"{Colors.BOLD}Revenue Streams:{Colors.RESET} {', '.join(dna['revenue_streams'])}")
    
    except Exception as e:
        print(f"{Colors.RED}Error loading vault: {str(e)}{Colors.RESET}")

# Main loop
def main_loop():
    ensure_directories()
    config = load_config()
    
    # Process command line arguments
    parser = argparse.ArgumentParser(description="ScrollChain Terminal CLI Dashboard")
    parser.add_argument("command", nargs="?", help="Command to execute")
    parser.add_argument("args", nargs="*", help="Command arguments")
    args = parser.parse_args()
    
    # Initial display
    state = get_system_state()
    display_dashboard(state, config)
    
    # If command provided via CLI, execute it
    if args.command:
        cmd = args.command
        if args.args:
            cmd += " " + " ".join(args.args)
        execute_command(cmd, state, config)
    
    # Interactive loop
    try:
        while True:
            command = input(f"{Colors.CYAN}scrollchain> {Colors.RESET}")
            if command.strip():
                execute_command(command, get_system_state(), config)
            
            print()  # Empty line for readability
    
    except KeyboardInterrupt:
        print(f"\n{Colors.CYAN}Exiting ScrollChain CLI Dashboard...{Colors.RESET}")
        sys.exit(0)

if __name__ == "__main__":
    main_loop()