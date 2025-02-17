import traceback
from flask import Flask, render_template, request, send_file, flash, redirect, url_for, jsonify
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from car_wash_processor import CarWashDataProcessor
import os
from datetime import datetime
import logging
import threading
import sys
import socket
import time
import signal
import psutil

# Configure logging with more detail
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

# Fixed port configuration
PORT = 3004
HOST = '0.0.0.0'

def find_process_using_port(port):
    """Find and return the process ID using the specified port"""
    try:
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                for conn in proc.connections('inet'):
                    if conn.laddr.port == port:
                        return proc.pid, proc.name()
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
    except Exception as e:
        logger.error(f"Error checking processes: {str(e)}")
    return None, None

def ensure_port_available():
    """Ensure the port is available by checking and cleaning up if necessary"""
    max_attempts = 3
    for attempt in range(max_attempts):
        try:
            logger.info(f"Checking port {PORT} availability (attempt {attempt + 1}/{max_attempts})")

            # Check if port is in use
            pid, proc_name = find_process_using_port(PORT)
            if pid:
                logger.warning(f"Port {PORT} is in use by process {proc_name} (PID: {pid})")
                try:
                    # Try to terminate the process
                    os.kill(pid, signal.SIGTERM)
                    logger.info(f"Sent termination signal to process {pid}")
                    time.sleep(2)  # Give process time to terminate
                except ProcessLookupError:
                    logger.info(f"Process {pid} no longer exists")
                except PermissionError:
                    logger.warning(f"No permission to terminate process {pid}")
                except Exception as e:
                    logger.error(f"Error terminating process: {str(e)}")

            # Try to bind to the port
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind((HOST, PORT))
                logger.info(f"Successfully bound to port {PORT}")
                return True

        except OSError as e:
            logger.warning(f"Port {PORT} is not available on attempt {attempt + 1}: {e}")
            if attempt < max_attempts - 1:
                logger.info("Waiting before next attempt...")
                time.sleep(2)  # Wait 2 seconds before retrying
            continue

    logger.error(f"Port {PORT} is not available after {max_attempts} attempts")
    return False

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload folder exists with proper permissions
try:
    uploads_dir = os.path.abspath(app.config['UPLOAD_FOLDER'])
    os.makedirs(uploads_dir, exist_ok=True)
    # Test write permissions
    test_file = os.path.join(uploads_dir, '.test')
    with open(test_file, 'w') as f:
        f.write('test')
    os.remove(test_file)
    logger.info(f"Upload folder {uploads_dir} is ready and writable")
except Exception as e:
    logger.error(f"Failed to setup upload folder: {str(e)}", exc_info=True)
    sys.exit(1)

# Setup Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Simple user class for demo
class User(UserMixin):
    def __init__(self, id, username, password_hash):
        self.id = id
        self.username = username
        self.password_hash = password_hash

# Demo user (in production, this would come from a database)
users = {
    1: User(1, 'admin', generate_password_hash('admin'))
}

@login_manager.user_loader
def load_user(user_id):
    return users.get(int(user_id))

# Global variable to track processing progress
processing_progress = {}

def process_file_async(input_path, output_path, task_id):
    """Process the file asynchronously and update progress."""
    try:
        logger.info(f"Starting async processing for task {task_id}")
        logger.info(f"Input path: {input_path}, Output path: {output_path}")

        # Initialize processor
        processor = CarWashDataProcessor()
        logger.info("CarWashDataProcessor initialized")

        # Verify input file exists and is readable
        if not os.path.exists(input_path):
            error_msg = f"Input file not found: {input_path}"
            logger.error(error_msg)
            processing_progress[task_id] = {'status': 'error', 'message': error_msg}
            return

        # Try to read the Excel file
        logger.info(f"Reading Excel file: {input_path}")
        if not processor.read_excel(input_path):
            error_msg = "Failed to read Excel file. Please ensure it's a valid .xlsx file with an 'Item Notes' column."
            logger.error(error_msg)
            processing_progress[task_id] = {'status': 'error', 'message': error_msg}
            return

        def progress_callback(current, total):
            try:
                percentage = int((current / total) * 100)
                logger.info(f"Progress update for task {task_id}: {percentage}%")
                processing_progress[task_id] = {
                    'status': 'processing',
                    'progress': percentage,
                    'current': current,
                    'total': total
                }
            except Exception as e:
                logger.error(f"Error in progress callback: {str(e)}", exc_info=True)

        # Process the notes with progress updates
        logger.info("Starting to process notes...")
        if not processor.process_notes(progress_callback):
            error_msg = "Error processing notes. Please check if the file contains valid data in the 'Item Notes' column."
            logger.error(error_msg)
            processing_progress[task_id] = {'status': 'error', 'message': error_msg}
            return

        # Save the processed data
        logger.info(f"Saving processed data to {output_path}")
        if not processor.save_processed_data(output_path):
            error_msg = "Error saving processed data. Please check disk space and permissions."
            logger.error(error_msg)
            processing_progress[task_id] = {'status': 'error', 'message': error_msg}
            return

        logger.info(f"Processing completed successfully for task {task_id}")
        processing_progress[task_id] = {'status': 'completed', 'progress': 100}

    except Exception as e:
        error_msg = f"Error processing file: {str(e)}"
        logger.error(error_msg, exc_info=True)
        logger.error(traceback.format_exc())
        processing_progress[task_id] = {'status': 'error', 'message': error_msg}

# Routes
@app.route('/')
@login_required
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = next((u for u in users.values() if u.username == username), None)

        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('index'))

        flash('Invalid username or password')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/upload', methods=['POST'])
@login_required
def upload_file():
    """Handle file upload and processing."""
    logger.info("File upload request received")

    if 'file' not in request.files:
        logger.error("No file part in request")
        return jsonify({'status': 'error', 'message': 'No file uploaded'}), 400

    file = request.files['file']
    if not file or file.filename == '':
        logger.error("No selected file")
        return jsonify({'status': 'error', 'message': 'No file selected'}), 400

    if not file.filename.endswith('.xlsx'):
        logger.error(f"Invalid file type: {file.filename}")
        return jsonify({'status': 'error', 'message': 'Only Excel files (.xlsx) are allowed'}), 400

    try:
        task_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], f'input_{task_id}.xlsx')
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], f'processed_{task_id}.xlsx')

        logger.info(f"Saving uploaded file to: {input_path}")
        file.save(input_path)

        processing_progress[task_id] = {'status': 'starting', 'progress': 0}

        thread = threading.Thread(
            target=process_file_async,
            args=(input_path, output_path, task_id)
        )
        thread.start()

        return jsonify({'task_id': task_id, 'status': 'processing'})

    except Exception as e:
        logger.error(f"Error processing file: {str(e)}", exc_info=True)
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/progress/<task_id>')
@login_required
def get_progress(task_id):
    """Get the current progress of file processing."""
    progress = processing_progress.get(task_id, {'status': 'not_found'})
    logger.info(f"Progress request for task {task_id}: {progress}")
    return jsonify(progress)

@app.route('/download/<task_id>')
@login_required
def download_file(task_id):
    """Download the processed file."""
    try:
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], f'processed_{task_id}.xlsx')
        if not os.path.exists(output_path):
            flash('File not found')
            return redirect(url_for('index'))

        return send_file(
            output_path,
            as_attachment=True,
            download_name=f'processed_car_wash_data_{task_id}.xlsx',
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

    except Exception as e:
        logger.error(f"Error downloading file: {str(e)}", exc_info=True)
        flash('Error downloading file')
        return redirect(url_for('index'))

@app.route('/health')
def health_check():
    """Simple health check endpoint"""
    return 'OK', 200


def is_port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(('0.0.0.0', port))
            return False
        except OSError:
            return True

if __name__ == '__main__':
    try:
        logger.info(f"Starting Flask application on {HOST}:{PORT}...")

        if not ensure_port_available():
            logger.error(f"Could not start application: Port {PORT} is not available")
            sys.exit(1)

        logger.info("Port availability confirmed, starting Flask server...")
        app.run(
            host=HOST,
            port=PORT,
            debug=False  # Set to False for production
        )
    except Exception as e:
        logger.error(f"Failed to start the application: {str(e)}", exc_info=True)
        sys.exit(1)