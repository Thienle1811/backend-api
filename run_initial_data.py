#!/usr/bin/env python3
"""
Initial Data Seeder Runner
Run this from the project root directory
"""

import sys
from pathlib import Path

# Add the current directory to Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Import and run the initial data creation
from app.initial_data import create_initial_data

if __name__ == "__main__":
    # Configure logging
    import logging

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    # Run initial data creation
    create_initial_data()
