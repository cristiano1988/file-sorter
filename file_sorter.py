import os
import shutil
import hashlib
from dotenv import load_dotenv

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False

# Load environment variables from .env file
load_dotenv()

def calculate_md5(file_path, chunk_size=8192):
    """Calculates the MD5 hash of a file's contents."""
    md5_hash = hashlib.md5()
    try:
        with open(file_path, "rb") as f:
            while chunk := f.read(chunk_size):
                md5_hash.update(chunk)
        return md5_hash.hexdigest()
    except Exception as e:
        print(f"Error calculating hash for {file_path}: {e}")
        return None

def get_config():
    """Parses environment variables and returns configuration."""
    source_dirs_raw = os.getenv("SOURCE_DIRS", "")
    source_dirs = [d.strip() for d in source_dirs_raw.split(",")] if source_dirs_raw.strip() else [os.getcwd()]
    
    target_dir = os.getenv("TARGET_DIR")
    if not target_dir:
        print("Error: TARGET_DIR is not set in .env")
        exit(1)
        
    duplicates_dir_name = os.getenv("DUPLICATES_DIR_NAME", "Duplicates")
    recursive = os.getenv("RECURSIVE", "true").lower() == "true"
    use_ai = os.getenv("USE_AI", "false").lower() == "true"
    ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    
    # Configure Ollama host if needed
    if use_ai and OLLAMA_AVAILABLE:
        os.environ["OLLAMA_HOST"] = ollama_host
    
    categories = {}
    for key, value in os.environ.items():
        if key.startswith("CAT_"):
            cat_name = key[4:]  # Remove the 'CAT_' prefix
            extensions = [ext.strip().lower() for ext in value.split(",")]
            categories[cat_name] = extensions
            
    return {
        "source_dirs": source_dirs,
        "target_dir": target_dir,
        "duplicates_dir": os.path.join(target_dir, duplicates_dir_name),
        "recursive": recursive,
        "use_ai": use_ai,
        "categories": categories
    }

def move_file(source_path, target_dir_path):
    """Moves a file, handling filename conflicts by appending a counter."""
    if not os.path.exists(target_dir_path):
        os.makedirs(target_dir_path, exist_ok=True)
        
    base_name = os.path.basename(source_path)
    target_path = os.path.join(target_dir_path, base_name)
    
    # Handle naming conflicts
    if os.path.exists(target_path):
        name, ext = os.path.splitext(base_name)
        counter = 1
        while os.path.exists(target_path):
            target_path = os.path.join(target_dir_path, f"{name}_{counter}{ext}")
            counter += 1
            
    try:
        shutil.move(source_path, target_path)
        print(f"Moved: {os.path.basename(source_path)} -> {target_path}")
    except Exception as e:
        print(f"Failed to move {source_path}: {e}")

def get_category_with_ai(filename, categories):
    """Determines category folder name using Ollama Qwen 1.5b."""
    if not OLLAMA_AVAILABLE:
        print("Warning: Ollama package not installed. Falling back to Other.")
        return "Other"
        
    cat_names = set(categories.keys()) if categories else {"Finance", "Documents", "Images", "Programming"}
    categories_prompt = ", ".join(cat_names)
    
    prompt = f"Categorize the file '{filename}' into EXACTLY ONE of the following precise categories based on its apparent purpose: {categories_prompt}, or Other. Reply with strictly ONLY the category name. Do not say anything else."
    
    try:
        response = ollama.chat(model='qwen2.5:1.5b', messages=[
            {'role': 'user', 'content': prompt}
        ])
        category = response['message']['content'].strip()
        
        # Basic parsing to verify it outputted a valid category
        for cat in cat_names:
            if cat.lower() in category.lower():
                return cat
                
        return "Other"
    except Exception as e:
        print(f"AI classification failed for {filename}, falling back to Other. Error: {e}")
        return "Other"

def get_category_for_file(filename, categories):
    """Determines the category folder name based on the file extension."""
    _, ext = os.path.splitext(filename)
    ext = ext.lstrip(".").lower()
    
    for cat_name, extensions in categories.items():
        if ext in extensions:
            return cat_name
            
    return "Other"

def main():
    config = get_config()
    print(f"Starting file sorter...")
    print(f"Sources: {config['source_dirs']} (Recursive: {config['recursive']})")
    print(f"Target: {config['target_dir']}")
    print(f"AI Categorization: {'Enabled' if config['use_ai'] else 'Disabled'}")
    
    seen_hashes = set()
    
    for source_dir in config['source_dirs']:
        if not os.path.exists(source_dir):
            print(f"Warning: Source directory does not exist: {source_dir}")
            continue
            
        print(f"\nScanning: {source_dir}")
        for root, _, files in os.walk(source_dir):
            # If not recursive, we skip subdirectories by forcing root to only be source_dir
            if not config['recursive'] and root != source_dir:
                break
                
            for filename in files:
                file_path = os.path.join(root, filename)
                
                # Check if the current file is actually the script itself or its environment
                # to avoid moving our own files when source_dirs is current directory
                if os.path.abspath(file_path) == os.path.abspath(__file__):
                    continue
                if ".env" in filename or filename == "docker-compose.yml" or filename == "Dockerfile" or filename == "requirements.txt" or filename == "Readme.md" or filename == ".gitignore":
                     # In case we run from the project root, don't move project configuration files
                     if os.path.dirname(os.path.abspath(file_path)) == os.getcwd():
                        continue
                if ".git" in root.split(os.sep):
                    continue
                
                file_hash = calculate_md5(file_path)
                if not file_hash:
                    continue
                    
                # Deduplication logic
                if file_hash in seen_hashes:
                    print(f"Duplicate found: {filename}")
                    move_file(file_path, config['duplicates_dir'])
                else:
                    seen_hashes.add(file_hash)
                    
                    if config['use_ai']:
                        category = get_category_with_ai(filename, config['categories'])
                    else:
                        category = get_category_for_file(filename, config['categories'])
                        
                    target_category_dir = os.path.join(config['target_dir'], category)
                    move_file(file_path, target_category_dir)
                    
    print("\nFile sorting completed successfully!")

if __name__ == "__main__":
    main()
