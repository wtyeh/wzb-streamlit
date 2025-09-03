import sys
from pathlib import Path

print("Step 1: Basic imports")

try:
    project_root = Path(__file__).parent.parent.parent
    print(f"Step 2: Project root: {project_root}")

    sys.path.insert(0, str(project_root))
    print("Step 3: Added to sys.path")

    from app.services.militia_service import militia_service

    print("Step 4: Imported militia_service")

    militias = militia_service.get_all_militias()
    print(f"Step 5: Found {len(militias)} militias")

except Exception as e:
    print(f"Error: {e}")
    import traceback

    traceback.print_exc()
