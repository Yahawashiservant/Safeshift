# ScrollChain - AI-Powered Autonomous Agent Platform

## Overview

ScrollChain is a sophisticated multi-agent platform that combines autonomous AI agents, vault-based data management, DAO governance, and blockchain-inspired architectural patterns. The system operates as a self-healing, economically-aware infrastructure where intelligent bots manage various domains (content, security, storage, network) while maintaining a decentralized governance model.

The platform features a Flask-based backend with SQLAlchemy ORM, agent orchestration capabilities, and an extensible architecture designed for autonomous operations across multiple "realms" or verticals (health, finance, solar, construction, etc.).

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Framework
- **Flask Application**: Core web framework with SQLAlchemy ORM for database operations
- **Database**: PostgreSQL with connection pooling and health checks configured
- **Authentication**: Flask-Login integration for user session management
- **Deployment**: Configured for proxy-aware deployments (supports HTTPS via ProxyFix)

### Agent System Architecture
- **Agent Types**: Multiple specialized agents (FilmBot, ScrollAgent, BitForce, VaultBot, HealerBot) each with distinct personalities and capabilities
- **Agent Orchestration**: Process-based agent execution through subprocess management
- **Agent Memory**: JSON-based personality profiles and interaction histories stored per agent
- **State Management**: Centralized state.json file tracking agent status and execution history

### Data Models
- **User Model**: Authentication with username, email, password hash
- **Agent Model**: Tracks agent metadata, type, status, and execution history
- **AgentLog Model**: Audit trail for all agent actions and status changes
- **Deployment Model**: Configuration tracking for system deployments
- **VaultAsset Model** (referenced): Asset management and vault tracking

### Core Design Patterns
1. **Self-Healing Architecture**: Autonomous error detection and recovery mechanisms referenced throughout attached documentation
2. **Vault-Based Storage**: JSON-based vault system for persistent data storage across domains
3. **DAO Governance**: Decentralized decision-making infrastructure for agent coordination
4. **Monetization DNA**: Embedded economic logic in agents and assets for value tracking

### Configuration Management
- Environment-based configuration for database connectivity
- Support for multiple deployment environments (local, production)
- Default agent initialization patterns defined in config
- Secret management through environment variables

### Extensibility Features
- Blueprint-based module system (ScrollMind services)
- Plugin architecture for divine logic, GPT services, and commerce engines
- Modular agent system allowing new agent types to be added
- Realm-based vertical separation for different business domains

## External Dependencies

### Database
- **PostgreSQL**: Primary data store with configurable connection parameters
- **SQLAlchemy**: ORM layer with connection pooling and pre-ping health checks

### Python Packages
- **Flask**: Web framework and routing
- **Flask-SQLAlchemy**: Database ORM integration
- **Flask-Login**: User authentication and session management
- **Werkzeug**: WSGI utilities and proxy handling

### External Services (Referenced)
- **ScrollMind Services**: Divine logic engine, ScrollGPT service, ScrollExpanse engine
- **DAO Services**: Scroll Syndicate DAO integration
- **Commerce**: Quantum Commerce Cluster (QCC) engine
- **Deployment Platforms**: Vercel, Railway, Oracle Cloud, GitHub integration patterns

### Development Infrastructure
- **Logging**: Python logging framework for debugging and monitoring
- **Process Management**: Subprocess-based agent execution
- **JSON Storage**: File-based persistence for agent configurations and state