from datetime import datetime
from pathlib import Path


def capture_screenshot(driver, test_name: str) -> str:
    root_dir = Path(__file__).resolve().parent.parent
    screenshot_dir = root_dir / "screenshots"
    screenshot_dir.mkdir(parents=True, exist_ok=True)

    safe_test_name = test_name.replace("/", "_").replace("\\", "_").replace("::", "_")
    file_name = f"{safe_test_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    file_path = screenshot_dir / file_name
    driver.save_screenshot(str(file_path))
    return str(file_path)
