from flask import Flask
import logging
import sys

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

@app.route('/')
def index():
    logger.debug("Serving index page")
    return 'Hello! Car Wash Data Processor is running.'

@app.route('/health')
def health_check():
    """Simple health check endpoint"""
    logger.debug("Health check endpoint called")
    return 'OK', 200

if __name__ == '__main__':
    try:
        logger.info("Starting minimal Flask application...")
        app.run(host='0.0.0.0', port=5000)
    except Exception as e:
        logger.error(f"Failed to start the application: {str(e)}", exc_info=True)
        sys.exit(1)