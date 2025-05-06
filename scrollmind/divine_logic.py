import os
import math
import logging
import random
import time
from datetime import datetime

logger = logging.getLogger(__name__)

class DivineLogic:
    """
    Divine Logic Engine for ScrollChain - manages field constant, compression sequences, and ritual calculations
    """
    
    def __init__(self):
        """Initialize the Divine Logic Engine"""
        self.field_constant = 73468
        self.compression_sequence = [1, 3, 4, 8, 7, 64, 1]
        self.language_seed_file = os.path.join("scrollmind", "scroll_language_seed.txt")
        self.language_seed = self._load_language_seed()
        
        # Define compression stages
        self.COMPRESSION_STAGES = {
            1: "Origin Point",
            3: "Triad Expansion",
            4: "Quad Stabilization",
            8: "Harmonic Octave",
            7: "Divine Reduction",
            64: "Quantum Expansion",
            0: "Compression Reset"
        }
        
        # Load ritual history if exists
        self.ritual_history_file = os.path.join("scrollmind", "ritual_history.json")
        self.ritual_history = self._load_ritual_history()
        
        logger.info("Divine Logic Engine initialized")
    
    def _load_language_seed(self):
        """Load scroll language seed from file"""
        seed_phrases = []
        
        try:
            if os.path.exists(self.language_seed_file):
                with open(self.language_seed_file, "r") as f:
                    for line in f:
                        if line.strip() and not line.strip().startswith("#"):
                            seed_phrases.append(line.strip())
            
            if not seed_phrases:
                # Create default seed phrases if file is empty or doesn't exist
                seed_phrases = [
                    "origin point converges at 1",
                    "triad expansion unlocks at 3",
                    "quad stabilization secures at 4",
                    "harmonic octave resonates at 8",
                    "divine reduction compresses to 7",
                    "quantum expansion creates 64",
                    "compression reset returns to 1",
                    "field constant 73468 validates all",
                    "pi ratio defines circular motion",
                    "fibonacci sequence builds organic growth",
                    "phi relation harmony measures beauty",
                    "scroll harmonics follow 1→3→4→8→7→64→1→∞"
                ]
                
                # Ensure directory exists
                os.makedirs(os.path.dirname(self.language_seed_file), exist_ok=True)
                
                # Save default seed phrases
                with open(self.language_seed_file, "w") as f:
                    for phrase in seed_phrases:
                        f.write(phrase + "\n")
            
            logger.info(f"Loaded scroll language seed with {len(seed_phrases)} phrases")
        except Exception as e:
            logger.error(f"Error loading scroll language seed: {e}")
            
            # Fallback to basic seed phrases
            seed_phrases = [
                "origin point converges at 1",
                "field constant 73468 validates all",
                "scroll harmonics follow 1→3→4→8→7→64→1→∞"
            ]
        
        return seed_phrases
    
    def _load_ritual_history(self):
        """Load ritual history from file"""
        import json
        
        if os.path.exists(self.ritual_history_file):
            try:
                with open(self.ritual_history_file, "r") as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading ritual history: {e}")
                return {"rituals": []}
        else:
            return {"rituals": []}
    
    def _save_ritual_history(self):
        """Save ritual history to file"""
        import json
        
        os.makedirs(os.path.dirname(self.ritual_history_file), exist_ok=True)
        with open(self.ritual_history_file, "w") as f:
            json.dump(self.ritual_history, f, indent=2)
    
    def calculate_field_resonance(self, input_value, modifier=1):
        """Calculate field resonance of an input value"""
        try:
            # Normalize the input
            normalized_input = float(input_value)
            
            # Apply field constant and modifier
            resonance = (normalized_input * self.field_constant * modifier) % self.field_constant
            
            # Check for perfect resonance (exact match with field constant or key compression values)
            if resonance == 0 or resonance == self.field_constant:
                perfect_match = True
                compression_stage = 1  # Origin point
            else:
                perfect_match = False
                # Find the closest compression stage
                compression_stage = self.get_compression_stage(resonance)
            
            result = {
                "input": normalized_input,
                "resonance": resonance,
                "field_constant": self.field_constant,
                "perfect_match": perfect_match,
                "compression_stage": compression_stage,
                "stage_name": self.COMPRESSION_STAGES.get(compression_stage, "Unknown Stage"),
                "harmonic_percent": (1 - (abs(resonance - (self.field_constant / 2)) / (self.field_constant / 2))) * 100
            }
            
            return result
        except Exception as e:
            logger.error(f"Error calculating field resonance: {e}")
            return {"error": str(e)}
    
    def get_compression_stage(self, value):
        """Get the compression stage for a given value"""
        # Convert value to float if it's a string
        if isinstance(value, str):
            try:
                value = float(value)
            except ValueError:
                # If conversion fails, return a default value
                return 0
                
        # Scale the value to the range of the field constant
        normalized_value = (value % self.field_constant) / self.field_constant
        
        # Map the normalized value to the compression sequence
        stage_map = {}
        for i, stage in enumerate(self.compression_sequence):
            stage_map[stage] = i / (len(self.compression_sequence) - 1)
        
        # Find the closest stage
        closest_stage = min(stage_map.keys(), key=lambda s: abs(stage_map[s] - normalized_value))
        
        return closest_stage
    
    def detect_ritual_match(self, input_value, result_value):
        """Detect if a calculation result matches a ritual pattern"""
        import json
        from dao.scroll_syndicate import scroll_syndicate_dao
        
        # Check for direct matches with the field constant
        field_match = result_value % self.field_constant == 0
        
        # Check for Fibonacci matches (simplified)
        fib_sequence = [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987, 1597, 2584, 4181, 6765]
        fib_match = any(abs(result_value - (f * math.pi)) < 0.01 for f in fib_sequence)
        
        # Check for compression sequence matches
        comp_match = any(abs(result_value - (self.field_constant / c)) < 0.1 for c in self.compression_sequence)
        
        # Record the ritual
        ritual = {
            "input": input_value,
            "result": result_value,
            "timestamp": datetime.now().isoformat(),
            "field_match": field_match,
            "fibonacci_match": fib_match,
            "compression_match": comp_match,
            "actions": []
        }
        
        # Create ritual actions
        if field_match:
            # Add mint tile action
            from commerce_clusters.qcc_engine import qcc_engine
            
            tile = qcc_engine.mint_scroll_tile(
                name=f"Harmonic Field Tile {len(self.ritual_history['rituals']) + 1}",
                owner="Ritual System",
                realm="harmonic",
                tile_type="ritual",
                attributes={
                    "ritual_match": "field_constant",
                    "field_value": result_value,
                    "original_input": input_value,
                    "ritual_date": datetime.now().isoformat()
                }
            )
            
            ritual["actions"].append({
                "type": "mint_tile",
                "tile_id": tile["id"],
                "description": "Tile minted due to perfect field constant alignment"
            })
            
            # Create a DAO proposal
            proposal = scroll_syndicate_dao.create_ritual_proposal(
                trigger_type="result % 73468 === 0",
                trigger_value=result_value,
                title="Field Constant Harmony Detected",
                description=f"A perfect field constant match was detected with value {result_value} from input {input_value}.",
                parameters={
                    "amount": 1000,
                    "ritual_result": result_value
                }
            )
            
            ritual["actions"].append({
                "type": "dao_proposal",
                "proposal_id": proposal["id"],
                "description": "DAO proposal created due to field constant alignment"
            })
        
        if fib_match:
            # Find the matching Fibonacci number
            matching_fib = next((f for f in fib_sequence if abs(result_value - (f * math.pi)) < 0.01), None)
            
            # Add mint tile action
            from commerce_clusters.qcc_engine import qcc_engine
            
            tile = qcc_engine.mint_scroll_tile(
                name=f"Fibonacci Spiral Tile {len(self.ritual_history['rituals']) + 1}",
                owner="Ritual System",
                realm="fibonacci",
                tile_type="ritual",
                attributes={
                    "ritual_match": "fibonacci_pi",
                    "field_value": result_value,
                    "fibonacci_number": matching_fib,
                    "original_input": input_value,
                    "ritual_date": datetime.now().isoformat()
                }
            )
            
            ritual["actions"].append({
                "type": "mint_tile",
                "tile_id": tile["id"],
                "description": f"Tile minted due to Fibonacci × π match (F{matching_fib} × π)"
            })
            
            # Create a DAO proposal
            proposal = scroll_syndicate_dao.create_ritual_proposal(
                trigger_type="result == 233 * π",
                trigger_value=result_value,
                title="Fibonacci Spiral Compression Detected",
                description=f"A Fibonacci × π match was detected with value {result_value} (F{matching_fib} × π) from input {input_value}.",
                parameters={
                    "service_name": "Fibonacci Expansion Service",
                    "ritual_result": result_value
                }
            )
            
            ritual["actions"].append({
                "type": "dao_proposal",
                "proposal_id": proposal["id"],
                "description": "DAO proposal created due to Fibonacci Spiral alignment"
            })
        
        if comp_match:
            # Find the matching compression value
            matching_comp = next((c for c in self.compression_sequence if abs(result_value - (self.field_constant / c)) < 0.1), None)
            
            # Add mint tile action
            from commerce_clusters.qcc_engine import qcc_engine
            
            tile = qcc_engine.mint_scroll_tile(
                name=f"Compression Sequence Tile {len(self.ritual_history['rituals']) + 1}",
                owner="Ritual System",
                realm="compression",
                tile_type="ritual",
                attributes={
                    "ritual_match": "compression_sequence",
                    "field_value": result_value,
                    "compression_value": matching_comp,
                    "original_input": input_value,
                    "ritual_date": datetime.now().isoformat()
                }
            )
            
            ritual["actions"].append({
                "type": "mint_tile",
                "tile_id": tile["id"],
                "description": f"Tile minted due to Compression Sequence match (73468 ÷ {matching_comp})"
            })
            
            # Create a DAO proposal
            proposal = scroll_syndicate_dao.create_ritual_proposal(
                trigger_type="result == 73468 / 8",
                trigger_value=result_value,
                title="Divine Compression Sequence Detected",
                description=f"A Compression Sequence match was detected with value {result_value} (73468 ÷ {matching_comp}) from input {input_value}.",
                parameters={
                    "parameter": "compression_sequence",
                    "value": matching_comp,
                    "ritual_result": result_value
                }
            )
            
            ritual["actions"].append({
                "type": "dao_proposal",
                "proposal_id": proposal["id"],
                "description": "DAO proposal created due to Compression Sequence alignment"
            })
        
        # Add ritual to history
        self.ritual_history["rituals"].append(ritual)
        self._save_ritual_history()
        
        return {
            "field_match": field_match,
            "fibonacci_match": fib_match,
            "compression_match": comp_match,
            "actions": ritual["actions"],
            "ritual_id": len(self.ritual_history["rituals"])
        }
    
    def get_ritual_history(self):
        """Get the ritual history"""
        return self.ritual_history
    
    def get_divine_time(self):
        """Get the current divine time"""
        now = datetime.now()
        
        # Calculate divine time components
        hour_component = (now.hour * 60 + now.minute) / (24 * 60)  # Fraction of the day
        divine_cycle = hour_component * self.field_constant
        
        # Find the current compression stage
        cycle_position = divine_cycle % sum(self.compression_sequence)
        stage_index = 0
        stage_progress = 0
        
        running_sum = 0
        for i, stage in enumerate(self.compression_sequence):
            if running_sum + stage > cycle_position:
                stage_index = i
                stage_progress = (cycle_position - running_sum) / stage
                break
            running_sum += stage
        
        current_stage = self.compression_sequence[stage_index]
        
        return {
            "timestamp": now.isoformat(),
            "divine_cycle": divine_cycle,
            "compression_stage": current_stage,
            "stage_name": self.COMPRESSION_STAGES.get(current_stage, "Unknown Stage"),
            "stage_progress": stage_progress * 100,
            "field_constant": self.field_constant
        }
    
    def enhance_prompt(self, prompt):
        """Enhance a prompt with divine language patterns"""
        # Select random seed phrases to include
        seed_count = min(3, len(self.language_seed))
        selected_seeds = random.sample(self.language_seed, seed_count)
        
        # Calculate current divine time
        divine_time = self.get_divine_time()
        
        # Build the enhanced prompt
        enhanced = f"[Field {divine_time['divine_cycle']:.2f} | Stage {divine_time['stage_name']}]\n\n"
        enhanced += prompt + "\n\n"
        enhanced += "Consider these harmonics:\n"
        
        for seed in selected_seeds:
            enhanced += f"- {seed}\n"
        
        return enhanced
    
    def process_response(self, response):
        """Process a response through divine compression patterns"""
        # Calculate current divine time
        divine_time = self.get_divine_time()
        
        # Add divine time signature
        processed = f"{response}\n\n"
        processed += f"[Field Cycle: {divine_time['divine_cycle']:.2f} | {divine_time['stage_name']} at {divine_time['stage_progress']:.1f}%]"
        
        return processed
        

# Create the Divine Logic instance
divine_logic = DivineLogic()