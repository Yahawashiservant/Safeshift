# ScrollChain Infinity - Quickstart Guide

## Overview

This guide provides the essential steps to get your ScrollChain Infinity deployment up and running quickly. The ScrollChain system is a sophisticated agent management platform with shape-based staking, DAO governance, and ritual mechanics.

## Prerequisites

- Node.js 16+ or Python 3.9+
- PostgreSQL database
- API keys for AI services (optional but recommended)

## Quick Setup

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/scrollchain-infinity.git
cd scrollchain-infinity
```

### 2. Set Up Environment Variables

Copy the `.env.example` file to `.env` and fill in the required values:

```bash
cp .env.example .env
```

Key variables to set:
- `SCROLLCHAIN_SECRET`: Your ScrollChain Master Key
- `DATABASE_URL`: Your PostgreSQL connection string
- `PERPLEXITY_API_KEY`: For knowledge augmentation (optional)

### 3. Install Dependencies

For Node.js:
```bash
npm install
```

For Python:
```bash
pip install -r requirements.txt
```

### 4. Initialize the Database

```bash
# Node.js
npm run db:init

# Python
python init_db.py
```

### 5. Start the Server

```bash
# Node.js
npm run dev

# Python
python main.py
```

## Core Components

### ScrollGeo Engine

The shape-based staking system. Access it at:
- `/scrollgeo`: Main dashboard
- `/scrollgeo/map`: Visual map of staked shapes
- `/mint/scrollgeo`: Mint shapes as NFTs

### Shape Council

Elite governance body for shape NFT holders:
- `/council`: Shape Council dashboard

### Fintech Terminal

Financial dashboard for token and asset management:
- `/fintech-terminal`: Main dashboard

### DAO

Governance system for ScrollTile holders:
- `/dao/scroll-syndicate`: DAO dashboard

### Divine Field

Sacred computation system based on the field constant:
- `/field-73468`: Divine Compute Panel

## Next Steps

1. Mint your first ScrollTile with:
```bash
curl -X POST http://localhost:5000/api/commerce-clusters/mint-tile \
  -H "Content-Type: application/json" \
  -d '{"name":"My First Tile","owner":"Your Name","realm":"sovereign"}'
```

2. Stake your first shape with the newly created tile

3. Create a DAO proposal to establish governance

4. Access the Shape Council with your Master Key

## Deployment Options

### Vercel

1. Push your code to GitHub
2. Link your repo to Vercel
3. Set environment variables in Vercel dashboard
4. Deploy

### Railway

1. Link your repo to Railway
2. Configure PostgreSQL plugin
3. Set environment variables
4. Deploy

## Shape-Based Staking

The core mechanic of the system is shape-based staking:

1. Stake a shape (Torus, Spiral, Cube, or Flame)
2. Link it to a ScrollTile and a Bot
3. Receive vault share based on entropy
4. Mint your stake as an NFT
5. Join the Shape Council with all 4 shape types + Crown

## Support

For issues and questions, refer to:
- Documentation: `/docs`
- GitHub Issues: [GitHub Issues](https://github.com/yourusername/scrollchain-infinity/issues)
- Discord: [Join our community](https://discord.gg/scrollchain)

## Field Constant

The system is built around the field constant `73468` and the compression sequence `1→3→4→8→7→64→1→∞`. These values define all system mechanics and should not be modified unless you know what you're doing.