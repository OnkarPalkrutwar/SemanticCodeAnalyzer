# Semantic Code Analyzer - Main Entry Point

"""
🔬 Semantic Code Analyzer

A Python tool that reads large, messy codebases and explains what they're doing
like an experienced engineer would after weeks of study.

Features:
- GitHub repository download and analysis
- Multi-level code understanding (high, medium, low)
- 5 types of dependency graphs
- Pattern detection (design patterns & anti-patterns)
- Impact prediction for code changes
- AI-powered insights using nvidia/nemotron model

Usage:
    streamlit run main.py
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import and run the app
from frontend.app import main

if __name__ == "__main__":
    main()
