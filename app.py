import psutil
import socket
import os
import time
from datetime import datetime
import logging
import sys
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import tempfile
import uuid
import atexit
from socket import getaddrinfo, AF_INET, SOCK_STREAM, SOL_SOCKET, SO_REUSEADDR
import platform

# Configure logging with more detailed format
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

PORT = 3005  # Changed from 3004 to avoid port conflicts
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds

def cleanup_port():
    """Cleanup function to ensure port is released"""
    try:
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                connections = proc.net_connections()
                for conn in connections:
                    if hasattr(conn, 'laddr') and hasattr(conn.laddr, 'port'):
                        if conn.laddr.port == PORT and proc.pid != os.getpid():
                            logger.info(f"Terminating process {proc.pid} using port {PORT}")
                            try:
                                # First try graceful termination
                                proc.terminate()
                                proc.wait(timeout=1)
                            except (psutil.TimeoutExpired, psutil.NoSuchProcess):
                                try:
                                    # If termination fails, force kill
                                    logger.warning(f"Force killing process {proc.pid}")
                                    proc.kill()
                                    time.sleep(1)  # Give the system time to release the port
                                except (psutil.NoSuchProcess, psutil.AccessDenied):
                                    continue
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.Error):
                continue
    except Exception as e:
        logger.error(f"Error during cleanup: {e}")

def find_port_process():
    """Find and log information about processes using our port"""
    try:
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                connections = proc.net_connections()
                for conn in connections:
                    if hasattr(conn, 'laddr') and hasattr(conn.laddr, 'port'):
                        if conn.laddr.port == PORT:
                            logger.info(f"Found process using port {PORT}: PID={proc.pid}, Name={proc.name()}")
                            return proc.pid
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.Error):
                continue
    except Exception as e:
        logger.error(f"Error finding port process: {e}")
    return None

def check_system_status():
    """Check system status and port availability with retries"""
    for attempt in range(MAX_RETRIES):
        try:
            # Log system information
            logger.info(f"CPU Usage: {psutil.cpu_percent()}%")
            logger.info(f"Memory Usage: {psutil.virtual_memory().percent}%")

            # Log network interfaces with more detail
            logger.info("Available network interfaces:")
            for interface, addrs in psutil.net_if_addrs().items():
                logger.info(f"  Interface: {interface}")
                for addr in addrs:
                    logger.info(f"    Family: {addr.family}, Address: {addr.address}, Netmask: {addr.netmask}, Broadcast: {addr.broadcast}")


            # First, find any process using our port
            pid = find_port_process()
            if pid:
                logger.warning(f"Found process {pid} using port {PORT}, attempting to terminate...")
                cleanup_port()
                time.sleep(RETRY_DELAY)

            # Try to bind to the port
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                try:
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                    s.bind(('0.0.0.0', PORT))
                    logger.info(f"Port {PORT} is available")
                    return True
                except socket.error as e:
                    if attempt < MAX_RETRIES - 1:
                        logger.warning(f"Port {PORT} is still in use after cleanup, retrying in {RETRY_DELAY} seconds... Error: {e}")
                        time.sleep(RETRY_DELAY)
                    else:
                        logger.error(f"Port {PORT} is still in use after {MAX_RETRIES} attempts. Error: {e}")
                        return False

        except Exception as e:
            logger.error(f"Error checking system status: {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
            else:
                return False
    return False

def check_network_connectivity():
    """Perform detailed network connectivity checks"""
    try:
        # Log system information
        logger.info(f"Platform: {platform.platform()}")
        logger.info(f"Python version: {platform.python_version()}")

        # Check all network interfaces
        logger.info("Network Interfaces:")
        for interface, addrs in psutil.net_if_addrs().items():
            logger.info(f"Interface: {interface}")
            for addr in addrs:
                logger.info(f"  Address: {addr.address}")
                logger.info(f"  Netmask: {addr.netmask}")
                logger.info(f"  Broadcast: {addr.broadcast}")

        # Try to get all possible addresses for localhost
        logger.info("Available address bindings:")
        try:
            addrinfo = getaddrinfo('0.0.0.0', PORT, AF_INET, SOCK_STREAM)
            for addr in addrinfo:
                logger.info(f"  {addr}")
        except Exception as e:
            logger.error(f"Error getting address info: {e}")

        # Check if port is already in use
        with socket.socket(AF_INET, SOCK_STREAM) as s:
            s.settimeout(1)
            try:
                s.bind(('0.0.0.0', PORT))
                logger.info(f"Port {PORT} is available")
                return True
            except socket.error as e:
                logger.error(f"Port {PORT} is not available: {e}")
                return False
    except Exception as e:
        logger.error(f"Network connectivity check failed: {e}")
        return False

def start_application():
    """Start the Flask application with enhanced error handling"""
    try:
        # Perform network checks
        if not check_network_connectivity():
            logger.error("Network connectivity check failed")
            return False

        # Force cleanup before starting
        cleanup_port()
        time.sleep(2)  # Wait for port to be fully released

        if check_system_status():
            # Configure Flask for production-like settings
            app.config['ENV'] = 'production'
            app.config['DEBUG'] = False

            # Start the Flask application
            app.run(
                host='0.0.0.0',
                port=PORT,
                debug=False,
                threaded=True,
                use_reloader=False
            )
            return True
        else:
            logger.error("System check failed")
            return False
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        return False

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['SECRET_KEY'] = 'your-secret-key'  # Added for flash messages

# Register cleanup function
atexit.register(cleanup_port)

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Store task progress
tasks = {}

@app.route('/')
def index():
    """Serve index page"""
    logger.debug("Serving index page")
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and start processing"""
    logger.info("Upload request received") #Added logging
    if 'file' not in request.files:
        logger.error("No file part in request") #Added logging
        return jsonify({'error': 'No file part'}), 400

    file = request.files['file']
    if file.filename == '':
        logger.error("No selected file") #Added logging
        return jsonify({'error': 'No selected file'}), 400

    if not file.filename.endswith('.xlsx'):
        logger.error("Invalid file type") #Added logging
        return jsonify({'error': 'Invalid file type. Please upload an Excel file (.xlsx)'}), 400

    try:
        # Generate a unique task ID and create a temporary file
        task_id = str(uuid.uuid4())
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Initialize processor and process the file
        from car_wash_processor import CarWashDataProcessor
        processor = CarWashDataProcessor()
        
        if processor.read_excel(filepath):
            processor.process_notes(lambda current, total: tasks.update({
                task_id: {
                    'status': 'processing',
                    'progress': min(int((current/total) * 100), 100),
                    'filepath': filepath,
                    'filename': filename
                }
            }))
            
            # Save processed file
            output_filepath = os.path.join(app.config['UPLOAD_FOLDER'], f'processed_{filename}')
            processor.save_processed_data(output_filepath)
            
            # Update task with processed file path
            tasks[task_id] = {
                'status': 'completed',
                'progress': 100,
                'filepath': output_filepath,
                'filename': filename
            }
        else:
            return jsonify({'error': 'Failed to process file'}), 500
            
        logger.info(f"File uploaded and processed successfully. Task ID: {task_id}")
        return jsonify({'task_id': task_id}), 200

    except Exception as e:
        logger.error(f"Error handling file upload: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/progress/<task_id>')
def get_progress(task_id):
    """Get the progress of a specific task"""
    logger.info(f"Progress request for task ID: {task_id}") #Added logging
    task = tasks.get(task_id)
    if not task:
        logger.error(f"Task not found: {task_id}") #Added logging
        return jsonify({'error': 'Task not found'}), 404

    # Simulate progress (in real app, this would be actual processing progress)
    if task['status'] == 'processing':
        current_progress = task.get('progress', 0)
        if current_progress < 100:
            task['progress'] = min(current_progress + 10, 100)
        if task['progress'] >= 100:
            task['status'] = 'completed'
            logger.info(f"Task {task_id} completed.") #Added logging

    return jsonify({
        'status': task['status'],
        'progress': task['progress']
    })

@app.route('/download/<task_id>')
def download_file(task_id):
    """Download the processed file"""
    logger.info(f"Download request for task ID: {task_id}") #Added logging
    task = tasks.get(task_id)
    if not task or task['status'] != 'completed':
        logger.error(f"File not ready for task ID: {task_id}") #Added logging
        return jsonify({'error': 'File not ready'}), 404

    try:
        return send_file(
            task['filepath'],
            as_attachment=True,
            download_name=f"processed_{task['filename']}"
        )
    except Exception as e:
        logger.error(f"Error sending file: {e}")
        return jsonify({'error': 'File not found'}), 404

@app.route('/health')
def health_check():
    """Health check endpoint"""
    try:
        # Get basic system info
        mem = psutil.virtual_memory()
        cpu = psutil.cpu_percent()

        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'system': {
                'memory_used': f"{mem.percent}%",
                'cpu_used': f"{cpu}%"
            }
        }), 200
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500

if __name__ == '__main__':
    try:
        logger.info("Starting Flask application...")
        if not start_application():
            logger.error("Failed to start application")
            sys.exit(1)
    except Exception as e:
        logger.error(f"Critical error: {e}")
        sys.exit(1)