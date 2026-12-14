import os
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from monitoring.hash_manager import calculate_file_hash
from database.database import query_db, execute_db
from fim_logging.event_logger import log_event
from config import HASH_ALGORITHM
from monitoring.baseline import backup_file

class FIMEventHandler(FileSystemEventHandler):
    """
    Handles filesystem events and triggers the appropriate database updates and logs.
    """
    
    def on_modified(self, event):
        if event.is_directory: return
        self._handle_modification(event.src_path)

    def on_created(self, event):
        if event.is_directory: return
        self._handle_creation(event.src_path)

    def on_deleted(self, event):
        if event.is_directory: return
        self._handle_deletion(event.src_path)

    def on_moved(self, event):
        if event.is_directory: return
        self._handle_deletion(event.src_path)
        self._handle_creation(event.dest_path)
        log_event("RENAMED", f"{event.src_path} -> {event.dest_path}", "WARNING", "File moved or renamed.")

    def _handle_modification(self, file_path):
        record = query_db("SELECT * FROM files WHERE file_path = ?", (file_path,), one=True)
        if record:
            new_hash = calculate_file_hash(file_path, record['algorithm'])
            if new_hash and new_hash != record['hash']:
                execute_db("UPDATE files SET hash = ?, status = 'MODIFIED', modified_at = CURRENT_TIMESTAMP WHERE id = ?", (new_hash, record['id']))
                log_event("MODIFIED", file_path, "WARNING", "File modification detected.", old_hash=record['hash'], new_hash=new_hash)
        else:
            # Modified a file that wasn't previously tracked? Track it as NEW.
            self._handle_creation(file_path)

    def _handle_creation(self, file_path):
        # Wait a tiny bit for file to be fully written
        time.sleep(0.1)
        if not os.path.exists(file_path): return
        
        file_hash = calculate_file_hash(file_path, HASH_ALGORITHM)
        file_size = os.path.getsize(file_path)
        file_name = os.path.basename(file_path)
        
        record = query_db("SELECT * FROM files WHERE file_path = ?", (file_path,), one=True)
        if record:
            if record['hash'] != file_hash:
                execute_db("UPDATE files SET hash = ?, status = 'MODIFIED', modified_at = CURRENT_TIMESTAMP WHERE id = ?", (file_hash, record['id']))
                log_event("MODIFIED", file_path, "WARNING", "File modified (saved/recreated).", old_hash=record['hash'], new_hash=file_hash)
            else:
                execute_db("UPDATE files SET status = 'OK', modified_at = CURRENT_TIMESTAMP WHERE id = ?", (record['id'],))
        else:
            record_id = execute_db("""
                INSERT INTO files (file_path, file_name, file_size, hash, algorithm, status)
                VALUES (?, ?, ?, ?, ?, 'NEW')
            """, (file_path, file_name, file_size, file_hash, HASH_ALGORITHM))
            log_event("CREATED", file_path, "INFO", "New file created.", new_hash=file_hash)
            backup_file(file_path, record_id)

    def _handle_deletion(self, file_path):
        record = query_db("SELECT * FROM files WHERE file_path = ?", (file_path,), one=True)
        if record:
            execute_db("UPDATE files SET status = 'DELETED', modified_at = CURRENT_TIMESTAMP WHERE id = ?", (record['id'],))
            log_event("DELETED", file_path, "CRITICAL", "Monitored file deleted.", old_hash=record['hash'])

class MonitorEngine:
    def __init__(self):
        self.observer = Observer()
        self.watches = {}
        self.is_running = False

    def start(self):
        if self.is_running: return
        
        self.observer = Observer()
        directories = query_db("SELECT * FROM monitored_directories WHERE status = 'ACTIVE'")
        event_handler = FIMEventHandler()
        
        for d in directories:
            path = d['directory_path']
            if os.path.exists(path):
                watch = self.observer.schedule(event_handler, path, recursive=bool(d['recursive']))
                self.watches[path] = watch
                
        self.observer.start()
        self.is_running = True
        log_event("SYSTEM", "FIM Engine", "INFO", "Monitoring engine started.")

    def stop(self):
        if not self.is_running: return
        self.observer.stop()
        self.observer.join()
        self.is_running = False
        self.watches.clear()
        log_event("SYSTEM", "FIM Engine", "INFO", "Monitoring engine stopped.")
