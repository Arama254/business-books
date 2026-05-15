import shutil
from datetime import datetime

# Creates a timestamped copy of the DB
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_name = f"backup_{timestamp}.db"
shutil.copy("business_books.db", backup_name)
print(f"✓ Backup saved: {backup_name}")
