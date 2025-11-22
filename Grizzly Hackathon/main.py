"""Main entry point for AI Agent Task Scheduler"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

if __name__ == '__main__':
	# Run CLI if called directly
	from src.cli import main
	main()

