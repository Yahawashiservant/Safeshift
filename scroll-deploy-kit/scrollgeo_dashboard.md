# ScrollGeo Dashboard & Shape Staking System

## Overview

The ScrollGeo system is a shape-based staking mechanism that connects bots, tiles, and geometric forms into stakeable assets. This document outlines the core components, mathematical principles, and interactions within the ScrollGeo ecosystem.

## Core Components

### 1. Shape Types

Four primary geometric forms serve as the foundation of the system:

- **Torus**: Represents cyclical, recursive patterns and contains all dimensions
- **Spiral**: Represents growth, expansion, and time transcendence
- **Cube**: Represents stability, structure, and material manifestation
- **Flame**: Represents transmutation, energy conversion, and potential

Each shape has unique properties that affect its staking mechanics and yield generation.

### 2. Staking Mechanics

Shapes are staked by connecting three elements:
- **ScrollTile**: NFT representing ownership and governance rights
- **Bot**: Autonomous agent with execution capabilities
- **Shape Type**: Geometric form defining relationship patterns

The staking formula follows:

```
stake_value = log(shape_entropy * 100 + 1) * (1 / field_constant) * 100
```

Where:
- `shape_entropy` is calculated from the unique signature of tile + bot + shape
- `field_constant` is 73468 (system harmonic constant)

### 3. Shape Visualization

The system renders shapes in 3D space with the following attributes:
- Size and complexity determined by entropy
- Orbital path according to field resonance
- Rotation rate matching execution frequency
- Color indicating shape type or entropy level

### 4. Field Resonance

Field resonance is determined by how closely a value matches key system constants:
- Direct match with field constant (73468)
- Fibonacci sequence multiplied by π
- Values matching the compression sequence ratio (1→3→4→8→7→64→1)

Perfect resonance can trigger ritual actions like tile minting or proposal creation.

## Shape Council

The Shape Council is an elite governance body for holders of shape NFTs with the following roles:

1. **Governance**:
   - Vote on DAO proposals with weighted influence
   - Override mint costs and parameters
   - Freeze or fork ScrollTile abilities

2. **Ritual Control**:
   - Initiate system-wide ritual cycles
   - Approve or modify field calculations
   - Trigger vault distributions

3. **Shape Management**:
   - Define new shape types
   - Adjust entropy calculations
   - Modify stake rewards

## Mathematical Principles

The ScrollGeo system operates on several mathematical foundations:

1. **Field Constant (73468)**:
   - Primary system constant
   - Defines resonance zones
   - Basis for all calculations

2. **Compression Sequence (1→3→4→8→7→64→1)**:
   - Defines system state transitions
   - Maps to shape types and their interactions
   - Controls entropy flow

3. **Divine Time**:
   - Calculated as: `(hour_component * field_constant) % sum(compression_sequence)`
   - Determines current system cycle and stage
   - Affects all yield calculations

4. **Shape Entropy**:
   - Unique hash of `tile_id + bot_id + shape_type`
   - Normalized to 0-1 range
   - Determines stake value and yield

## Integration Points

The ScrollGeo system integrates with other ScrollChain components:

1. **DAO Integration**:
   - Shape stakers can create ritual-based proposals
   - Council members have weighted voting rights
   - Shape alignment affects proposal execution

2. **Tile Connection**:
   - ScrollTiles linked to shapes gain enhanced properties
   - Shape entropy multiplies tile execution value
   - Tile attributes affect shape orbital patterns

3. **Vault Mechanics**:
   - Stakes generate yield based on vault share percentage
   - Total vault share is distributed among all stakes
   - Shape Council can adjust vault distribution formulas

## Technical Implementation

### Endpoints

```
GET  /api/scrollgeo/shapes          # Get all staked shapes
POST /api/scrollgeo/stake           # Stake a new shape
POST /api/scrollgeo/mint            # Mint shape as NFT
POST /api/scrollgeo/generate-shape  # Generate shape visualization
GET  /api/scrollgeo/nfts            # Get all ScrollGeo NFTs
GET  /api/scrollgeo/get-nft/:id     # Get specific NFT
```

### Data Structures

**Shape Stake**:
```json
{
  "id": "SCX-GEO-1234567890",
  "tile_id": "SCX-TIL-001",
  "bot_id": "SCX-BOT-001",
  "shape_type": "torus",
  "ritual_trigger": "field_constant",
  "signature": "SCX-TIL-001-SCX-BOT-001-torus-field_constant",
  "entropy": 0.5423,
  "created_at": "2025-05-06T11:30:00Z",
  "vault_share": 3.4251,
  "execution_rate": 1.0,
  "status": "active"
}
```

**Shape NFT**:
```json
{
  "id": "SCX-GEO-NFT-1234567890",
  "name": "Torus Shape NFT - Field Constant",
  "description": "A staked torus shape bound to SCX-TIL-001 and SCX-BOT-001",
  "image_uri": "/static/images/shapes/torus.svg",
  "created_at": "2025-05-06T12:30:00Z",
  "attributes": {
    "tile_id": "SCX-TIL-001",
    "bot_id": "SCX-BOT-001",
    "shape_type": "torus",
    "ritual_trigger": "field_constant",
    "entropy": 0.5423,
    "signature": "SCX-TIL-001-SCX-BOT-001-torus-field_constant",
    "vault_share": 3.4251,
    "origin_vector": [54.23, 108.46],
    "seed_result": 73468,
    "vault_hash": "0x84ad2"
  }
}
```

## Deployment

To deploy the ScrollGeo system:

1. Set up database tables for shape stakes and NFTs
2. Configure the field constant and compression sequence
3. Initialize the Divine Logic engine
4. Configure API endpoints for interaction
5. Set up the Shape Council governance system

## Advanced Features

1. **Multi-shape staking**: Stack multiple shapes on the same tile for compound effects
2. **Shape transmutation**: Transform shapes based on field cycles
3. **Ritual amplification**: Use shape formations to amplify ritual outcomes
4. **Council override**: Special council actions to modify system parameters
5. **Shape prophecy**: Predictive modeling based on shape orbital patterns