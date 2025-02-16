from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from car_wash_processor import CarWashDataProcessor
import os
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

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
    logger.error(f"Upload folder error: {str(e)}")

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
        # Save uploaded file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], f'input_{timestamp}.xlsx')
        logger.info(f"Saving uploaded file to: {input_path}")
        file.save(input_path)

        # Process the file
        processor = CarWashDataProcessor()
        if not processor.read_excel(input_path):
            logger.error("Error reading Excel file")
            flash('Error reading the Excel file. Please ensure it is a valid Excel file.')
            return redirect(url_for('index'))

        if not processor.process_notes():
            logger.error("Error processing notes")
            flash('Error processing the data. Please check the file format.')
            return redirect(url_for('index'))

        # Save processed file
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], f'processed_{timestamp}.xlsx')
        logger.info(f"Saving processed file to: {output_path}")
        if not processor.save_processed_data(output_path):
            logger.error("Error saving processed data")
            flash('Error saving the processed data')
            return redirect(url_for('index'))

        # Send the processed file
        logger.info("Sending processed file back to user")
        response = send_file(
            output_path,
            as_attachment=True,
            download_name=f'processed_car_wash_data_{timestamp}.xlsx',
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

        # Add headers to prevent caching
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response

    except Exception as e:
        logger.error(f"Error processing file: {str(e)}")
        flash('Error processing file: Please try again')
        return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000, debug=True)