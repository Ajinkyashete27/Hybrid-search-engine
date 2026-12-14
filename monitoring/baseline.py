import os
from pathlib import Path
from monitoring.hash_manager import calculate_file_hash
from database.database import execute_db, query_db
from fim_logging.event_logger import log_event
from config import HASH_ALGORITHM, BASE_DIR
import shutil

BACKUP_DIR = BASE_DIR / "baseline_backups"
os.makedirs(BACKUP_DIR, exist_ok=True)

def backup_file(file_path, record_id):
    """Saves a copy of the file for later diffing."""
    try:
        shutil.copy2(file_path, BACKUP_DIR / f"{record_id}.bak")
    except Exception as e:
        print(f"Error backing up {file_path}: {e}")

def create_baseline(directory_path, recursive=True):
    """
    Walks through a directory, calculating hashes and adding files to the baseline database.
    """
    if not os.path.exists(directory_path):
        return False, "Directory does not exist."
        
    # Mark directory as monitored
    try:
        execute_db(
            "INSERT INTO monitored_directories (directory_path, recursive, status) VALUES (?, ?, 'ACTIVE')",
            (directory_path, recursive)
        )
    except Exception as e:
        # Might already exist
        pass

    added_count = 0
    for root, dirs, files in os.walk(directory_path):
        for file in files:
            file_path = os.path.join(root, file)
            _add_file_to_baseline(file_path)
            added_count += 1
            
        if not recursive:
            break
            
    log_event(
        "BASELINE_CREATED", 
        directory_path, 
        "INFO", 
        f"Baseline created for {added_count} files in {directory_path}."
    )
    return True, f"Baseline created successfully. {added_count} files monitored."

def _add_file_to_baseline(file_path):
    """Helper to hash and add a single file."""
    if not os.path.isfile(file_path):
        return
        
    try:
        stat = os.stat(file_path)
        file_size = stat.st_size
        file_hash = calculate_file_hash(file_path, HASH_ALGORITHM)
        
        if not file_hash:
            return
            
        file_name = os.path.basename(file_path)
        
        record_id = execute_db("""
            INSERT OR REPLACE INTO files 
            (file_path, file_name, file_size, hash, algorithm, status, modified_at)
            VALUES (?, ?, ?, ?, ?, 'OK', CURRENT_TIMESTAMP)
        """, (file_path, file_name, file_size, file_hash, HASH_ALGORITHM))
        
        backup_file(file_path, record_id)
    except Exception as e:
        print(f"Error adding {file_path} to baseline: {e}")

def verify_baseline():
    """
    Manually checks all monitored files against the database to find integrity violations.
    """
    files = query_db("SELECT * FROM files WHERE status != 'DELETED'")
    violations = 0
    
    for f in files:
        file_path = f['file_path']
        stored_hash = f['hash']
        
        if not os.path.exists(file_path):
            # File was deleted while monitor was off
            execute_db("UPDATE files SET status = 'DELETED', modified_at = CURRENT_TIMESTAMP WHERE id = ?", (f['id'],))
            log_event("DELETED", file_path, "CRITICAL", "File deleted (detected during manual verification).", old_hash=stored_hash)
            violations += 1
            continue
            
        current_hash = calculate_file_hash(file_path, f['algorithm'])
        
        if current_hash != stored_hash:
            execute_db("UPDATE files SET status = 'INTEGRITY_VIOLATION', hash = ?, modified_at = CURRENT_TIMESTAMP WHERE id = ?", (current_hash, f['id']))
            log_event("MODIFIED", file_path, "CRITICAL", "File modified (detected during manual verification).", old_hash=stored_hash, new_hash=current_hash)
            violations += 1
            
    return True, f"Verification complete. {violations} violations found."
