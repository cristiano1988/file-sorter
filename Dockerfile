FROM python:3.11-slim

# Create a non-root user
RUN useradd --create-home --shell /bin/bash appuser

WORKDIR /app

# Copy requirements first to leverage Docker cache
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY file_sorter.py .

# Switch to the non-root user
USER appuser

# Run the script indefinitely or just once depending on user's preference
# Since it's a one-off script, CMD will just run the script
CMD ["python", "file_sorter.py"]
