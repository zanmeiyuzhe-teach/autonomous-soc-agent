"""生成桌面zip包"""
import shutil
import os
from pathlib import Path

PROJECT_DIR = Path(__file__).parent.parent
DESKTOP_DIR = Path(os.environ.get("USERPROFILE", "")) / "Desktop"
ZIP_NAME = "autonomous-soc-agent"

zip_path = DESK_DIR / ZIP_NAME
if zip_path.exists():
    shutil.rmtree(zip_path)

shutil.make_archive(str(DESKTOP_DIR / ZIP_NAME), "zip", str(PROJECT_DIR))
print(f"已生成: {DESKTOP_DIR / ZIP_NAME}.zip")