import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
repo_root = Path(os.getenv("ROOT_PATH")).resolve()