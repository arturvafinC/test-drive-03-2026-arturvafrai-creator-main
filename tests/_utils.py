import importlib.util
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"


def load_solution():
    solution_file = os.environ.get("STUDENT_SOLUTION_FILE")
    if solution_file:
        solution_path = Path(solution_file).resolve()
        spec = importlib.util.spec_from_file_location("student_solution_dynamic", solution_path)
        if spec is None or spec.loader is None:
            raise RuntimeError(f"Не удалось загрузить решение из {solution_path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    import student_solution

    return student_solution


SOLUTION = load_solution()


def dataset(name):
    return DATA_DIR / name
