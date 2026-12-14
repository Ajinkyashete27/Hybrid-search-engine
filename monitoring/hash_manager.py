import hashlib
import os

def calculate_file_hash(file_path, algorithm='sha256'):
    """
    Calculates the hash of a given file.
    Uses SHA-256 by default.
    """
    if not os.path.exists(file_path):
        return None
        
    try:
        # Dynamically select the hash algorithm
        if algorithm.lower() == 'sha512':
            hasher = hashlib.sha512()
        else:
            hasher = hashlib.sha256()
            
        with open(file_path, 'rb') as f:
            # Read in chunks to handle large files efficiently
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
                
        return hasher.hexdigest()
    except Exception as e:
        print(f"Error calculating hash for {file_path}: {e}")
        return None
