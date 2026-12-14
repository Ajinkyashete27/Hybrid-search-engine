# File Integrity Monitoring (FIM) System

A robust, real-time File Integrity Monitoring system built with Python, Flask, and Bootstrap 5. This system continuously monitors selected directories and files for unauthorized changes, deletions, and additions using cryptographic hashing (SHA-256).

## Features
- **Real-Time Monitoring**: Automatically detects file modifications, creations, deletions, and renames.
- **Cryptographic Hashing**: Uses SHA-256 to create a secure baseline and verify integrity.
- **Web Dashboard**: A modern, dark-themed cybersecurity interface to manage monitoring and view alerts.
- **Detailed Event Logging**: Logs every change with severity levels (INFO, WARNING, CRITICAL) and old/new hashes.
- **Reporting**: Export security event logs as CSV files.
- **Demo Mode**: Easily test the system by generating sample files and modifying them.

## Architecture & Technologies
- **Backend**: Python 3, Flask framework.
- **Database**: SQLite (No external server required).
- **Monitoring Engine**: `watchdog` library for cross-platform real-time filesystem events.
- **Frontend**: HTML5, CSS3, Bootstrap 5.

## Installation

1. Clone or download the repository.
2. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Access the web dashboard at: `http://localhost:5000`

## Usage

1. **Login**: 
   - Default credentials are: **Username:** `admin` | **Password:** `admin123`
2. **Add Directories**: 
   - Go to "Monitored Directories" and enter an absolute path (e.g., `C:\Path\To\SecureFolder`).
   - The system will calculate hashes for all files and add them to the baseline.
3. **Start/Stop Engine**: 
   - From the Dashboard, use the Start/Stop buttons to control real-time monitoring.
4. **Demo Mode**: 
   - Click "Demo Mode" on the dashboard to automatically create a test directory with sample files and monitor them. You can manually modify or delete these files via your OS file explorer to see the alerts in real-time.

## Security Considerations
- The default `admin` password should be changed for production usage.
- The SQLite database (`fim.db`) is stored locally; ensure adequate OS-level permissions restrict access to it.
