import csv
from io import StringIO
from database.database import query_db

def generate_csv_report():
    """Generates a CSV report of all security events."""
    events = query_db("SELECT timestamp, severity, event_type, file_path, description FROM events ORDER BY timestamp DESC")
    
    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(['Timestamp', 'Severity', 'Event Type', 'File Path', 'Description'])
    
    for event in events:
        cw.writerow([event['timestamp'], event['severity'], event['event_type'], event['file_path'], event['description']])
        
    return si.getvalue()
