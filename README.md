# ParkPal - Real-Time Dog Park Status Tracker

A Flask web application that lets you track dog park occupancy in real-time. See if the park is empty or occupied, get information about dogs currently at the park, and plan your visit perfectly.

## Features

- **Real-time Status Tracking**: See if the dog park is empty or occupied at a glance
- **Dog Information**: Track individual dogs with their friendliness levels, breeds, and owner information
- **Dog Photos**: Upload and display photos of dogs for easy recognition
- **Historical Data**: View past park status updates and trends
- **Mobile-Friendly**: Responsive design that works on all devices
- **Auto-refresh**: Status updates automatically every 30 seconds
- **API Endpoints**: RESTful API for integration with other applications

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone or download the project**
   ```bash
   cd ParkPal
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database**
   ```bash
   flask init-db
   ```

5. **Migrate database for photo support (if upgrading)**
   ```bash
   flask migrate-photos
   ```

6. **Add sample data (optional)**
   ```bash
   flask add-sample-dogs
   ```

7. **Run the application**
   ```bash
   python app.py
   ```

8. **Open your browser**
   Navigate to `http://localhost:5000`

## Usage

### Main Dashboard
- **Current Status**: See if the park is empty (green) or occupied (red)
- **Dog Count**: Number of dogs currently at the park
- **Last Updated**: When the status was last changed
- **Active Dogs**: List of dogs currently at the park with their photos and information

### Adding Dogs
1. Click "Add Dog to Park" from the main menu
2. Fill in the dog's information:
   - **Name** (required)
   - **Breed** (optional)
   - **Owner Name** (optional)
   - **Size**: Small, Medium, or Large
   - **Friendliness**: Friendly, Shy, Aggressive, or Unknown
   - **Photo**: Upload a photo of your dog (optional)
3. Submit the form to add the dog to the park

### Photo Upload Features
- **Supported Formats**: PNG, JPG, JPEG, GIF, WEBP
- **File Size Limit**: 16MB maximum
- **Preview**: See a preview of your photo before uploading
- **Automatic Resizing**: Photos are automatically sized to fit the display
- **Secure Storage**: Photos are stored securely with unique filenames

### Updating Park Status
1. Click "Update Status" from the main menu
2. Choose whether the park is empty or occupied
3. Enter the number of dogs at the park
4. Add optional notes about conditions, weather, etc.
5. Submit to update the status

### Removing Dogs
- Click the "×" button on any active dog card to remove them from the park
- This marks the dog as inactive but keeps their information in the database

### Viewing History
- Click "History" to see past park status updates
- View statistics about park usage over time

### All Dogs
- Click "All Dogs" to see every dog that has been added to the system
- Includes both active and inactive dogs
- Shows statistics about dog types and friendliness levels
- Displays photos for all dogs that have them

## API Endpoints

### GET /api/status
Returns the current park status and active dogs in JSON format.

**Response:**
```json
{
  "park_status": {
    "id": 1,
    "is_occupied": true,
    "dog_count": 3,
    "last_updated": "2024-01-15T14:30:00",
    "notes": "Beautiful sunny day",
    "status_text": "Occupied",
    "status_class": "danger"
  },
  "active_dogs": [
    {
      "id": 1,
      "name": "Buddy",
      "breed": "Golden Retriever",
      "friendliness": "Friendly",
      "size": "Large",
      "owner_name": "John",
      "photo_filename": "buddy_20240115_143000.jpg",
      "photo_url": "/static/uploads/dogs/buddy_20240115_143000.jpg",
      "added_at": "2024-01-15T14:00:00",
      "is_active": true,
      "friendliness_class": "success"
    }
  ],
  "last_updated": "2024-01-15T14:30:00"
}
```

## Database Models

### ParkStatus
- `id`: Primary key
- `is_occupied`: Boolean indicating if park is occupied
- `dog_count`: Number of dogs at the park
- `last_updated`: Timestamp of status update
- `notes`: Optional notes about conditions

### Dog
- `id`: Primary key
- `name`: Dog's name
- `breed`: Dog's breed
- `friendliness`: Friendliness level (Friendly, Shy, Aggressive, Unknown)
- `size`: Dog size (Small, Medium, Large)
- `owner_name`: Owner's name
- `photo_filename`: Filename of uploaded photo (optional)
- `added_at`: When the dog was added
- `is_active`: Whether the dog is currently at the park

## CLI Commands

### Initialize Database
```bash
flask init-db
```
Creates the database tables and adds an initial park status.

### Migrate Photos
```bash
flask migrate-photos
```
Adds the photo_filename column to existing databases for photo support.

### Add Sample Dogs
```bash
flask add-sample-dogs
```
Adds sample dogs to the database for testing.

## Configuration

The app uses environment variables for configuration:

- `SECRET_KEY`: Flask secret key (defaults to development key)
- `DATABASE_URL`: Database connection string (defaults to SQLite)
- `UPLOAD_FOLDER`: Directory for storing uploaded photos (defaults to static/uploads/dogs)
- `MAX_CONTENT_LENGTH`: Maximum file upload size (defaults to 16MB)

## Features for Dog Owners

### Safety First
- **Friendliness Levels**: Know what to expect from other dogs
- **Size Information**: Understand the mix of dog sizes at the park
- **Real-time Updates**: See current conditions before heading out
- **Dog Photos**: Recognize dogs at the park from their photos

### Community Building
- **Owner Information**: Connect with other dog owners
- **Breed Information**: Learn about different breeds
- **Historical Data**: See patterns in park usage
- **Visual Recognition**: Identify dogs by their photos

### Planning Your Visit
- **Current Status**: Know if the park is busy or quiet
- **Dog Count**: Understand how crowded it might be
- **Last Updated**: Know how recent the information is
- **Dog Photos**: See which dogs are currently at the park

## File Storage

### Photo Storage
- Photos are stored in `static/uploads/dogs/`
- Filenames include timestamps to prevent conflicts
- Supported formats: PNG, JPG, JPEG, GIF, WEBP
- Maximum file size: 16MB
- Automatic image optimization for web display

### Security
- File type validation prevents malicious uploads
- Secure filename generation prevents path traversal
- File size limits prevent abuse
- Photos are served through Flask's static file handling

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For questions or issues, please open an issue on the GitHub repository.

---

**Happy dog park adventures! 🐕🐾** 