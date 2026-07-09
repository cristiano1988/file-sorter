# Dockerized File Sorter & Duplicate Remover

A robust, configurable Python script that clears clutter from your computer by:
1. **Finding and moving exact duplicates** based on true contents (using MD5 cryptographic hashing).
2. **Sorting the remaining unique files** into smart categories based on their extensions.

Everything is configured via a single `.env` file and is fully Dockerized for quick and clean execution without needing Python installed on your host system.

---

## 🚀 Getting Started

### 1. Configuration Setup
First, copy the `.env.example` file to `.env`:

```bash
cp .env.example .env
```

Open the `.env` file and adjust your settings:
- **`SOURCE_DIRS`**: Comma-separated paths of directories you want to scan. Leave empty to use the directory where the script runs.
- **`TARGET_DIR`**: The destination path where sorted files will be organized.
- **`DUPLICATES_DIR_NAME`**: Name of the folder inside the target where duplicates will be dumped.
- **`RECURSIVE`**: Walk deeply through subfolders (`true`) or only check the root folder (`false`).
- **`CAT_*` rules**: Define your categories using the format `CAT_FolderName=ext1,ext2`.

### 2. Running with Docker Compose (Recommended)

Since the script interacts with files, you need to map your physical folders (volumes) in the `docker-compose.yml` to match what is configured in your `.env`.

Open `docker-compose.yml` and adjust the volumes to pass your host paths:
```yaml
    volumes:
      - /path/to/my/local/sources:/app/source
      - /path/to/my/local/target:/app/target
```
*Note: Make sure your `.env` paths point to `/app/source` and `/app/target` (the internal container paths).*

To run the container, simply execute:
```bash
docker compose up --build
```
This will automatically execute the file sorter script. You can run this command whenever you want to reorganize your files.

---

## 💻 Running Directly with Python (Alternative)

If you prefer to run it without Docker:

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Configure your paths**: Edit `.env` ensuring the paths point to physical paths on your Windows/MacOS system.

3. **Run**:
```bash
python file_sorter.py
```

---

## ⚙️ How it Works

### 🔍 Smart Duplicate Detection
The script reads the exact content of files and creates an MD5 hash. If two files have the exact same hash, it's considered a duplicate regardless of their filenames. Duplicates are moved to a specific folder so you can review them before manual deletion.

### 📁 Extension-based Categories
Define as many categories as you want directly in the `.env` file, and completely control what goes where. If a file doesn't match any extensions defined in your `.env` rules, it gets gracefully swept into an "Other" folder.
