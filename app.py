from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import os
from werkzeug.utils import secure_filename
import pytz

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///parkpal.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# File upload configuration
app.config['UPLOAD_FOLDER'] = 'static/uploads/dogs'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# Create upload directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize extensions
db = SQLAlchemy(app)

# Get local timezone (you can change this to your specific timezone)
LOCAL_TIMEZONE = pytz.timezone('Asia/Jerusalem')  # Change to your timezone like 'America/New_York'

def get_current_time():
    """Get current time in local timezone"""
    return datetime.now(LOCAL_TIMEZONE)

def format_timestamp_for_js(dt):
    """Format datetime for JavaScript consumption with proper timezone"""
    if dt.tzinfo is None:
        # If no timezone info, assume it's in local timezone
        dt = LOCAL_TIMEZONE.localize(dt)
    # Format with timezone offset
    return dt.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + dt.strftime('%z')

# Helper function to check if file extension is allowed
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Helper function to save uploaded file
def save_dog_photo(file):
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Add timestamp to make filename unique
        timestamp = get_current_time().strftime('%Y%m%d_%H%M%S')
        name, ext = os.path.splitext(filename)
        filename = f"{name}_{timestamp}{ext}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        return filename
    return None

# Models
class ParkStatus(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    is_occupied = db.Column(db.Boolean, default=False)
    dog_count = db.Column(db.Integer, default=0)
    last_updated = db.Column(db.DateTime, default=get_current_time)
    notes = db.Column(db.Text)

    def to_dict(self):
        return {
            'id': self.id,
            'is_occupied': self.is_occupied,
            'dog_count': self.dog_count,
            'last_updated': format_timestamp_for_js(self.last_updated),
            'notes': self.notes,
            'status_text': 'Occupied' if self.is_occupied else 'Empty',
            'status_class': 'danger' if self.is_occupied else 'success'
        }

class Dog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    breed = db.Column(db.String(100))
    friendliness = db.Column(db.String(20), default='Unknown')  # Friendly, Shy, Aggressive, Unknown
    size = db.Column(db.String(20), default='Medium')  # Small, Medium, Large
    owner_name = db.Column(db.String(100))
    photo_filename = db.Column(db.String(255))  # New field for photo
    added_at = db.Column(db.DateTime, default=get_current_time)
    is_active = db.Column(db.Boolean, default=True)  # Currently at the park

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'breed': self.breed,
            'friendliness': self.friendliness,
            'size': self.size,
            'owner_name': self.owner_name,
            'photo_filename': self.photo_filename,
            'photo_url': self.get_photo_url(),
            'added_at': format_timestamp_for_js(self.added_at),
            'is_active': self.is_active,
            'friendliness_class': {
                'Friendly': 'success',
                'Shy': 'warning',
                'Aggressive': 'danger',
                'Unknown': 'secondary'
            }.get(self.friendliness, 'secondary')
        }
    
    def get_photo_url(self):
        if self.photo_filename:
            return url_for('static', filename=f'uploads/dogs/{self.photo_filename}')
        return None

# Helper function to update park status based on active dogs
def update_park_status():
    """Update park status based on current active dogs"""
    active_dogs = Dog.query.filter_by(is_active=True).count()
    is_occupied = active_dogs > 0
    
    # Create new status entry
    new_status = ParkStatus(
        is_occupied=is_occupied,
        dog_count=active_dogs,
        notes=f"Auto-updated: {active_dogs} dog{'s' if active_dogs != 1 else ''} at park"
    )
    db.session.add(new_status)
    db.session.commit()

# Routes
@app.route('/')
def index():
    """Home page showing current park status"""
    park_status = ParkStatus.query.order_by(ParkStatus.id.desc()).first()
    active_dogs = Dog.query.filter_by(is_active=True).all()
    
    return render_template('index.html', 
                         park_status=park_status,
                         active_dogs=active_dogs,
                         format_timestamp_for_js=format_timestamp_for_js)

@app.route('/update_status', methods=['GET', 'POST'])
def update_status():
    """Update park occupancy status"""
    if request.method == 'POST':
        is_occupied = request.form.get('is_occupied') == 'true'
        dog_count = int(request.form.get('dog_count', 0))
        notes = request.form.get('notes', '')

        if not is_occupied:
            all_dogs = Dog.query.order_by(Dog.added_at.desc()).all()
            for dog in all_dogs:
                # dog = Dog.query.get_or_404(dog_id)
                dog.is_active = False
            # db.session.commit()
        else:
            dog_count = ">1"
        # Create new status entry
        new_status = ParkStatus(
            is_occupied=is_occupied,
            dog_count=dog_count,
            notes=notes
        )
        db.session.add(new_status)
        db.session.commit()
        
        flash('Park status updated successfully!', 'success')
        return redirect(url_for('index'))
    
    return render_template('update_status.html')

@app.route('/add_dog', methods=['GET', 'POST'])
def add_dog():
    """Add a dog to the park"""
    if request.method == 'POST':
        name = request.form.get('name')
        breed = request.form.get('breed', '')
        friendliness = request.form.get('friendliness', 'Unknown')
        size = request.form.get('size', 'Medium')
        owner_name = request.form.get('owner_name', '')
        
        # Handle photo upload
        photo_filename = None
        if 'photo' in request.files:
            photo_file = request.files['photo']
            if photo_file.filename != '':
                photo_filename = save_dog_photo(photo_file)
                if not photo_filename:
                    flash('Invalid file type. Please upload a valid image (PNG, JPG, JPEG, GIF, WEBP).', 'error')
                    return render_template('add_dog.html')
        
        new_dog = Dog(
            name=name,
            breed=breed,
            friendliness=friendliness,
            size=size,
            owner_name=owner_name,
            photo_filename=photo_filename,
            is_active=True
        )
        db.session.add(new_dog)
        db.session.commit()
        
        # Update park status after adding dog
        update_park_status()
        
        flash(f'Added {name} to the park!', 'success')
        return redirect(url_for('index'))
    
    return render_template('add_dog.html')

@app.route('/remove_dog/<int:dog_id>', methods=['POST'])
def remove_dog(dog_id):
    """Remove a dog from the park"""
    dog = Dog.query.get_or_404(dog_id)
    dog.is_active = False
    db.session.commit()
    
    # Update park status after removing dog
    update_park_status()
    
    flash(f'Removed {dog.name} from the park.', 'info')
    return redirect(url_for('index'))

@app.route('/api/status')
def api_status():
    """API endpoint for current park status"""
    park_status = ParkStatus.query.order_by(ParkStatus.id.desc()).first()
    active_dogs = Dog.query.filter_by(is_active=True).all()
    
    return jsonify({
        'park_status': park_status.to_dict() if park_status else None,
        'active_dogs': [dog.to_dict() for dog in active_dogs],
        'last_updated': park_status.last_updated.isoformat() if park_status else None
    })

@app.route('/history')
def history():
    """Show park status history"""
    status_history = ParkStatus.query.order_by(ParkStatus.last_updated.desc()).limit(20).all()
    return render_template('history.html', status_history=status_history, format_timestamp_for_js=format_timestamp_for_js)

@app.route('/dogs')
def dogs():
    """Show all dogs (active and inactive)"""
    all_dogs = Dog.query.order_by(Dog.added_at.desc()).all()
    return render_template('dogs.html', dogs=all_dogs, format_timestamp_for_js=format_timestamp_for_js)

# CLI commands
@app.cli.command('init-db')
def init_db():
    """Initialize the database."""
    db.create_all()
    
    # Create initial park status
    initial_status = ParkStatus(is_occupied=False, dog_count=0, notes="Park opened")
    db.session.add(initial_status)
    db.session.commit()
    
    print('Initialized the database with initial park status.')

@app.cli.command('migrate-photos')
def migrate_photos():
    """Add photo_filename column to existing dogs."""
    # This will add the column if it doesn't exist
    with app.app_context():
        # Check if column exists
        inspector = db.inspect(db.engine)
        columns = [col['name'] for col in inspector.get_columns('dog')]
        
        if 'photo_filename' not in columns:
            # Add the column using text() for raw SQL
            from sqlalchemy import text
            with db.engine.connect() as conn:
                conn.execute(text('ALTER TABLE dog ADD COLUMN photo_filename VARCHAR(255)'))
                conn.commit()
            print('Added photo_filename column to dog table.')
        else:
            print('photo_filename column already exists.')
    
    print('Migration completed.')

@app.cli.command('add-sample-dogs')
def add_sample_dogs():
    """Add sample dogs for testing."""
    sample_dogs = [
        Dog(name='Buddy', breed='Golden Retriever', friendliness='Friendly', size='Large', owner_name='John'),
        Dog(name='Luna', breed='Husky', friendliness='Shy', size='Large', owner_name='Sarah'),
        Dog(name='Max', breed='Labrador', friendliness='Friendly', size='Large', owner_name='Mike'),
        Dog(name='Bella', breed='Poodle', friendliness='Friendly', size='Medium', owner_name='Lisa'),
    ]
    
    for dog in sample_dogs:
        db.session.add(dog)
    
    db.session.commit()
    
    # Update park status after adding sample dogs
    update_park_status()
    
    print('Added sample dogs to the database.')

if __name__ == '__main__':
    app.run(debug=True) 