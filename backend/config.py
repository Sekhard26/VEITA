# config.py
import os

# Expose absolute project file structures cleanly
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USER_HOME = os.path.expanduser("~")

# Resolve synced desktop paths
SAFE_ZONE = os.path.join(USER_HOME, "OneDrive", "Desktop", "VEITA_Workspace")
os.makedirs(SAFE_ZONE, exist_ok=True)