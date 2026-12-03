import time
from src.logger import logger
from src.pipeline import run_pipeline
from src.config import DEVELOPMENT_MODE, RUN_INTERVAL_MINUTES, RUN_INTERVAL_SECONDS

def start_scheduler():
    logger.info("Scheduler started")
    
    if DEVELOPMENT_MODE:
        wait_time = RUN_INTERVAL_SECONDS
        logger.info(f"Running in DEVELOPMENT_MODE. Interval: {wait_time} seconds.")
    else:
        wait_time = RUN_INTERVAL_MINUTES * 60
        logger.info(f"Running in PRODUCTION_MODE. Interval: {RUN_INTERVAL_MINUTES} minutes.")

    while True:
        logger.info("Pipeline execution started")
        try:
            run_pipeline()
        except Exception as e:
            logger.error(f"Pipeline crashed with an unexpected error: {e}")
        
        logger.info("Pipeline execution completed")
        
        if DEVELOPMENT_MODE:
            logger.info(f"Waiting {RUN_INTERVAL_SECONDS} seconds until next run...")
        else:
            logger.info(f"Waiting {RUN_INTERVAL_MINUTES} minutes until next run...")
            
        time.sleep(wait_time)
