import os

# Database configuration
POSTGRES_USER = os.environ.get('PGUSER', 'postgres')
POSTGRES_PASSWORD = os.environ.get('PGPASSWORD', 'postgres')
POSTGRES_HOST = os.environ.get('PGHOST', 'localhost')
POSTGRES_PORT = os.environ.get('PGPORT', '5432')
POSTGRES_DB = os.environ.get('PGDATABASE', 'scrollchain')

DATABASE_URL = os.environ.get('DATABASE_URL', 
                             f'postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}')

# Application configuration
DEBUG = True
SECRET_KEY = os.environ.get('SESSION_SECRET', 'scrollchain-secret-key')

# Agent configuration
DEFAULT_AGENTS = [
    {
        "name": "FilmBot",
        "agent_type": "content",
        "description": "Content generation and management agent"
    },
    {
        "name": "ScrollAgent",
        "agent_type": "network",
        "description": "Network monitoring and management agent"
    },
    {
        "name": "BitForce",
        "agent_type": "security",
        "description": "Security monitoring and enforcement agent"
    },
    {
        "name": "VaultBot",
        "agent_type": "storage",
        "description": "Data storage and vault management agent"
    }
]

# Default vault assets
DEFAULT_VAULT_ASSETS = [
    {
        "name": "Shape-I",
        "asset_type": "token",
        "value": 184.25,
        "stake": 2357,
        "yield_rate": 5.2
    },
    {
        "name": "Shape-II",
        "asset_type": "token",
        "value": 217.90,
        "stake": 139.3,
        "yield_rate": 4.8
    },
    {
        "name": "Shape-III",
        "asset_type": "token",
        "value": 150.63,
        "stake": 284.1,
        "yield_rate": 6.1
    },
    {
        "name": "Shape-IV",
        "asset_type": "token",
        "value": 198.45,
        "stake": 176.2,
        "yield_rate": 5.7
    }
]
