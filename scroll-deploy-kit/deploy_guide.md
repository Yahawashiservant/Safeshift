# ScrollChain Infinity - Deployment Guide

## Overview

This guide provides detailed instructions for deploying your ScrollChain Infinity system to various platforms, including Vercel, Railway, and Replit. The ScrollChain system includes shape-based staking, DAO governance, and ritual mechanics built around the field constant 73468.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Vercel Deployment](#vercel-deployment)
3. [Railway Deployment](#railway-deployment)
4. [Replit Deployment](#replit-deployment)
5. [Database Setup](#database-setup)
6. [Environment Variables](#environment-variables)
7. [Post-Deployment Steps](#post-deployment-steps)
8. [Security Considerations](#security-considerations)
9. [Troubleshooting](#troubleshooting)

## Prerequisites

Before deploying, ensure you have:

- Your ScrollChain Master Key (SCX-MASTER-73468-YHY-2025)
- A PostgreSQL database instance
- GitHub account (for easy deployment)
- Optional: API keys for Mistral and Perplexity AI services

## Vercel Deployment

Vercel provides a seamless experience for deploying web applications with continuous integration from GitHub.

### Step 1: Create Your Vercel Account

1. Visit: https://vercel.com/signup
2. Sign up using GitHub, or email if preferred
3. Authorize Vercel to access your GitHub if you want continuous deployment

### Step 2: Prepare Your GitHub Repo

1. Push your ScrollChain Infinity build to GitHub:

```bash
git add .
git commit -m "Deploy ScrollChain Fintech + Geo"
git push origin main
```

2. Make sure your repo is public or properly connected to Vercel

### Step 3: Deploy From GitHub

1. In your Vercel dashboard, click "Add New Project"
2. Select the scrollchain-infinity repo
3. Set framework as Python or Node.js (depending on your implementation)

### Step 4: Configure Environment Variables

1. Add the following environment variables in Vercel's project settings:

```
SCROLLCHAIN_SECRET=SCX-MASTER-73468-YHY-2025
DATABASE_URL=postgresql://user:password@hostname:port/database
PERPLEXITY_API_KEY=your-api-key
MISTRAL_API_KEY=your-api-key
FIELD_CONSTANT=73468
SCROLL_COMPRESSION=1→3→4→8→7→64→1→∞
```

### Step 5: Deploy

1. Click "Deploy" and wait for the build to complete
2. Once deployed, your app will be available at `https://your-project-name.vercel.app`

## Railway Deployment

Railway offers full-stack infrastructure with built-in PostgreSQL support.

### Step 1: Create a Railway Account

1. Visit https://railway.app/
2. Sign up using GitHub

### Step 2: Create a New Project

1. Click "New Project"
2. Choose "Deploy from GitHub repo"
3. Select your ScrollChain repository

### Step 3: Add PostgreSQL

1. Click "New"
2. Select "Database" and then "PostgreSQL"
3. Wait for the database to be provisioned

### Step 4: Connect Database

1. Go to PostgreSQL service and get the connection string
2. In your main service, add environment variable `DATABASE_URL` with the connection string
3. Add all other required environment variables:

```
SCROLLCHAIN_SECRET=SCX-MASTER-73468-YHY-2025
PERPLEXITY_API_KEY=your-api-key
MISTRAL_API_KEY=your-api-key
FIELD_CONSTANT=73468
SCROLL_COMPRESSION=1→3→4→8→7→64→1→∞
```

### Step 5: Deploy

1. Railway will automatically deploy your application
2. Get your public URL from the "Settings" tab

## Replit Deployment

Replit is great for quick deployment and testing.

### Step 1: Create a New Repl

1. Visit https://replit.com/
2. Create a new Repl, choosing Python or Node.js template
3. Import from GitHub by connecting your repository

### Step 2: Configure Environment

1. Go to the "Secrets" tab in the left sidebar
2. Add all required environment variables:

```
SCROLLCHAIN_SECRET=SCX-MASTER-73468-YHY-2025
DATABASE_URL=postgresql://user:password@hostname:port/database
PERPLEXITY_API_KEY=your-api-key
MISTRAL_API_KEY=your-api-key
FIELD_CONSTANT=73468
SCROLL_COMPRESSION=1→3→4→8→7→64→1→∞
```

### Step 3: Run the Application

1. Click the "Run" button
2. Your application will be available at the provided Replit URL

## Database Setup

### PostgreSQL Setup

1. Create a new PostgreSQL database:

```sql
CREATE DATABASE scrollchain;
```

2. Initialize tables (if not using automatic migration):

```sql
-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(64) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Additional tables for ScrollGeo, DAO, etc.
```

3. Ensure your connection string is correctly formatted:

```
postgresql://username:password@hostname:port/database
```

## Environment Variables

| Variable | Description | Example Value |
|----------|-------------|---------------|
| SCROLLCHAIN_SECRET | Master key for admin access | SCX-MASTER-73468-YHY-2025 |
| DATABASE_URL | PostgreSQL connection string | postgresql://user:pass@host:5432/db |
| PERPLEXITY_API_KEY | API key for Perplexity AI | pk-xxxxxxxx... |
| MISTRAL_API_KEY | API key for Mistral AI | mistral-xxxxxxxx... |
| FIELD_CONSTANT | Core mathematical constant | 73468 |
| SCROLL_COMPRESSION | Compression sequence | 1→3→4→8→7→64→1→∞ |

## Post-Deployment Steps

1. Initialize the first ScrollTile:

```bash
curl -X POST https://your-domain.com/api/commerce-clusters/mint-tile \
  -H "Content-Type: application/json" \
  -d '{"name":"Genesis Tile","owner":"Admin","realm":"sovereign"}'
```

2. Create the Syndicate Tile:

```bash
curl -X POST https://your-domain.com/api/commerce-clusters/mint-syndicate-tile
```

3. Create your first shape stake:

```bash
curl -X POST https://your-domain.com/api/scrollgeo/stake \
  -H "Content-Type: application/json" \
  -d '{"tile_id":"SCX-TIL-001","bot_id":"BOT-001","shape_type":"torus"}'
```

4. Initialize the first DAO proposal:

```bash
curl -X POST https://your-domain.com/api/dao/scroll-syndicate/create-proposal \
  -H "Content-Type: application/json" \
  -d '{"proposal_type":"treasury_allocation","title":"Initialize Treasury","description":"Allocate initial funds to the DAO treasury","creator_tile":"SCX-TIL-001","parameters":{"amount":1000}}'
```

## Security Considerations

1. **Master Key**: Store your ScrollChain Master Key securely. It grants full administrative access to the system.

2. **Database Security**: Ensure your database uses strong passwords and is not publicly accessible.

3. **API Keys**: Use environment variables for all API keys and secrets.

4. **HTTPS**: Always use HTTPS in production environments to encrypt data in transit.

5. **Rate Limiting**: Consider implementing rate limiting for public API endpoints.

## Troubleshooting

### Common Issues

1. **Database Connection Errors**:
   - Verify your DATABASE_URL is correct
   - Check if the database is accessible from your deployment platform
   - Ensure proper credentials are being used

2. **Missing Environment Variables**:
   - Double-check all required environment variables are set
   - Verify no typos in variable names

3. **Deployment Failures**:
   - Check deployment logs for specific error messages
   - Ensure all dependencies are properly listed in requirements.txt or package.json

4. **Shape Staking Issues**:
   - Verify ScrollTiles exist before attempting to stake
   - Check for proper formatting of stake parameters

### Support

For additional help, contact:
- Support Email: support@scrollchain.io
- Discord: discord.gg/scrollchain

## Field Constant Reference

The core system is built around the field constant 73468 and the compression sequence 1→3→4→8→7→64→1→∞. These values define all system mechanics and should not be modified unless you know what you're doing.

---

This guide is part of the ScrollDeploy Kit © 2025 ScrollChain Infinity