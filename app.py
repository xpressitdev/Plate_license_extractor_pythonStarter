import traceback
from flask import Flask, render_template, request, send_file, flash, redirect, url_for, jsonify
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from car_wash_processor import CarWashDataProcessor
import os
from datetime import datetime
import logging
import threading
import socket

# Configure logging with more detail
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Global variable to track processing progress
processing_progress = {}

# Ensure upload folder exists with proper permissions
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
try:
    # Test write permissions
    test_file = os.path.join(app.config['UPLOAD_FOLDER'], 'test.txt')
    with open(test_file, 'w') as f:
        f.write('test')
    os.remove(test_file)
    logger.info(f"Upload folder {app.config['UPLOAD_FOLDER']} is writable")
except Exception as e:
    logger.error(f"Upload folder error: {str(e)}", exc_info=True)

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

def process_file_async(input_path, output_path, task_id):
    """Process the file asynchronously and update progress."""
    try:
        logger.info(f"Starting async processing for task {task_id}")
        processor = CarWashDataProcessor()

        if not processor.read_excel(input_path):
            logger.error(f"Failed to read Excel file for task {task_id}")
            processing_progress[task_id] = {'status': 'error', 'message': 'Error reading Excel file'}
            return

        def progress_callback(current, total):
            percentage = int((current / total) * 100)
            logger.info(f"Progress update for task {task_id}: {percentage}%")
            processing_progress[task_id] = {
                'status': 'processing',
                'progress': percentage,
                'current': current,
                'total': total
            }

        if not processor.process_notes(progress_callback):
            logger.error(f"Failed to process notes for task {task_id}")
            processing_progress[task_id] = {'status': 'error', 'message': 'Error processing notes'}
            return

        if not processor.save_processed_data(output_path):
            logger.error(f"Failed to save processed data for task {task_id}")
            processing_progress[task_id] = {'status': 'error', 'message': 'Error saving processed data'}
            return

        logger.info(f"Processing completed for task {task_id}")
        processing_progress[task_id] = {'status': 'completed', 'progress': 100}

    except Exception as e:
        logger.error(f"Error in async processing for task {task_id}: {str(e)}", exc_info=True)
        processing_progress[task_id] = {'status': 'error', 'message': str(e)}

@app.route('/progress/<task_id>')
@login_required
def get_progress(task_id):
    """Get the current progress of file processing."""
    progress = processing_progress.get(task_id, {'status': 'not_found'})
    logger.info(f"Progress request for task {task_id}: {progress}")
    return jsonify(progress)

@app.route('/upload', methods=['POST'])
@login_required
def upload_file():
    logger.info("File upload request received")
    logger.info(f"Request files: {list(request.files.keys())}")
    logger.info(f"Request content type: {request.content_type}")

    if 'file' not in request.files:
        logger.error("No file part in request")
        flash('No file part')
        return redirect(url_for('index'))

    file = request.files['file']
    logger.info(f"Received file: {file.filename}")
    logger.info(f"File content type: {file.content_type}")

    if file.filename == '':
        logger.error("No selected file")
        flash('No selected file')
        return redirect(url_for('index'))

    if not file.filename.endswith('.xlsx'):
        logger.error(f"Invalid file type: {file.filename}")
        flash('Only Excel files (.xlsx) are allowed')
        return redirect(url_for('index'))

    try:
        # Generate task ID and paths
        task_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], f'input_{task_id}.xlsx')
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], f'processed_{task_id}.xlsx')

        # Save uploaded file
        logger.info(f"Saving uploaded file to: {input_path}")
        file.save(input_path)

        # Initialize progress tracking
        processing_progress[task_id] = {'status': 'starting', 'progress': 0}

        # Start processing in background thread
        thread = threading.Thread(
            target=process_file_async,
            args=(input_path, output_path, task_id)
        )
        thread.start()

        # Return task ID for progress tracking
        return jsonify({'task_id': task_id, 'status': 'processing'})

    except Exception as e:
        logger.error(f"Error processing file: {str(e)}", exc_info=True)
        flash('Error processing file: Please try again')
        return redirect(url_for('index'))

@app.route('/download/<task_id>')
@login_required
def download_file(task_id):
    """Download the processed file."""
    try:
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], f'processed_{task_id}.xlsx')
        if not os.path.exists(output_path):
            flash('File not found')
            return redirect(url_for('index'))

        response = send_file(
            output_path,
            as_attachment=True,
            download_name=f'processed_car_wash_data_{task_id}.xlsx',
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

        # Add headers to prevent caching
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response

    except Exception as e:
        logger.error(f"Error downloading file: {str(e)}", exc_info=True)
        flash('Error downloading file')
        return redirect(url_for('index'))

def find_available_port(start_port, max_attempts=3):
    """Try to find an available port starting from start_port"""
    for port in range(start_port, start_port + max_attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('0.0.0.0', port))
                logger.info(f"Found available port: {port}")
                return port
            except socket.error as e:
                logger.warning(f"Port {port} is not available: {str(e)}")
    return None

if __name__ == '__main__':
    try:
        # Ensure upload folder exists
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

        # Get port from environment variable or use default
        preferred_port = int(os.environ.get('PORT', 3003))

        # Try to find an available port
        port = find_available_port(preferred_port)

        if port is None:
            logger.error("Could not find an available port. Please ensure no other processes are using ports in range.")
            raise RuntimeError("No available ports found")

        logger.info(f"Starting Flask application on port {port}...")
        app.run(
            host='0.0.0.0',  # Bind to all interfaces
            port=port,
            debug=True,
            use_reloader=False  # Disable reloader to avoid conflicts
        )
    except Exception as e:
        logger.error(f"Failed to start the application: {str(e)}", exc_info=True)
        traceback.print_exc()  # Print full traceback
        raise