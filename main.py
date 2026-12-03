import sys
import os

# Add current directory to path to ensure imports work correctly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.scheduler import start_scheduler
from src.logger import logger

def main():
    try:
        start_scheduler()
    except KeyboardInterrupt:
        logger.info("Scheduler execution interrupted by user.")
    except Exception as e:
        logger.error(f"Scheduler crashed with an unexpected error: {e}")

if __name__ == "__main__":
    main()
