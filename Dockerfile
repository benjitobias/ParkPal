# Use a slim Python base image for smaller size
FROM python:3.11-slim-buster

# Set the working directory inside the container
WORKDIR /app

# Copy the requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -v -r requirements.txt

# Copy the entire Flask application code into the container
COPY . .

RUN flask init-db

# Expose the port your Flask app listens on (default is 5000)
EXPOSE 5000

# Command to run the Flask application
# CMD ["python", "app.py"]
CMD ["flask", "run", "--host=0.0.0.0"]
