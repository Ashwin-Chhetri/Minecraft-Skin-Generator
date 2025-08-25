"""
Step 3: UV Layout Planner v2 - Command Line Interface

CLI for generating coordinate-accurate paint plans from StyleSpec files.
Supports both LLM-powered and deterministic fallback modes.
"""

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Optional

from .planner import generate_paint_plan

def setup_logging(verbose: bool = False):
    """Configure logging for CLI usage."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[logging.StreamHandler(sys.stdout)]
    )

def load_style_spec(input_file: Path) -> dict:
    """Load StyleSpec from JSON file."""
    try:
        with open(input_file, 'r') as f:
            return json.load(f)
    except Exception as e:
        raise ValueError(f"Failed to load StyleSpec from {input_file}: {e}")

def save_paint_plan(paint_plan: dict, output_file: Path) -> None:
    """Save paint plan to JSON file."""
    try:
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w') as f:
            json.dump(paint_plan, f, indent=2)
        print(f"✅ Paint plan saved to: {output_file}")
    except Exception as e:
        raise ValueError(f"Failed to save paint plan to {output_file}: {e}")

def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Step 3: UV Layout Planner v2 - Generate coordinate-accurate paint plans",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate paint plan with LLM
  python -m steps.step3_uv_planner style_spec.json -o paint_plan.json
  
  # Use deterministic fallback mode
  python -m steps.step3_uv_planner style_spec.json -o paint_plan.json --no-llm
  
  # Set random seed for reproducibility
  python -m steps.step3_uv_planner style_spec.json -o paint_plan.json --seed 42
  
  # Auto-output based on input filename
  python -m steps.step3_uv_planner data/warrior_style_spec.json --auto-output
        """
    )
    
    # Required arguments
    parser.add_argument(
        "input_file",
        type=Path,
        help="Path to StyleSpec JSON file from Step 2"
    )
    
    # Output options
    output_group = parser.add_mutually_exclusive_group(required=True)
    output_group.add_argument(
        "-o", "--output",
        type=Path,
        help="Output path for paint plan JSON file"
    )
    output_group.add_argument(
        "--auto-output",
        action="store_true",
        help="Auto-generate output filename based on input file"
    )
    
    # Generation options
    parser.add_argument(
        "--no-llm",
        action="store_true",
        help="Use deterministic fallback mode instead of LLM"
    )
    parser.add_argument(
        "--seed",
        type=int,
        help="Random seed for reproducible results"
    )
    
    # Utility options
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Only validate input StyleSpec without generating paint plan"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.verbose)
    logger = logging.getLogger("step3-uv-planner-cli")
    
    try:
        # Validate input file
        if not args.input_file.exists():
            raise ValueError(f"Input file not found: {args.input_file}")
        
        # Load StyleSpec
        logger.info(f"Loading StyleSpec from: {args.input_file}")
        style_spec = load_style_spec(args.input_file)
        
        # Validate StyleSpec structure
        if not isinstance(style_spec, dict):
            raise ValueError("StyleSpec must be a JSON object")
        
        if args.validate_only:
            print("✅ StyleSpec validation passed")
            return 0
        
        # Determine output path
        if args.auto_output:
            output_file = args.input_file.parent / f"{args.input_file.stem}_paint_plan_v2.json"
        else:
            output_file = args.output
        
        # Generate paint plan
        use_llm = not args.no_llm
        logger.info(f"Generating paint plan with LLM={use_llm}, seed={args.seed}")
        
        paint_plan = generate_paint_plan(
            style_spec=style_spec,
            seed=args.seed,
            use_llm=use_llm
        )
        
        # Save result
        save_paint_plan(paint_plan, output_file)
        
        # Print summary
        assignments_count = len(paint_plan.get("assignments", []))
        seed_used = paint_plan.get("seed", args.seed or 0)
        
        print(f"✅ Paint plan generated successfully!")
        print(f"   📝 Assignments: {assignments_count}")
        print(f"   🎲 Seed: {seed_used}")
        print(f"   🤖 LLM used: {use_llm}")
        print(f"   📁 Output: {output_file}")
        
        return 0
        
    except Exception as e:
        logger.error(f"CLI execution failed: {e}")
        print(f"❌ Error: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
