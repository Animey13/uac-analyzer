from pathlib import Path
import nbformat


def test_eda_notebook_is_valid_and_has_no_stale_outputs():
    root = Path(__file__).resolve().parents[1]
    notebook = nbformat.read(root / "notebooks" / "01_eda.ipynb", as_version=4)
    nbformat.validate(notebook)
    code_cells = [cell for cell in notebook.cells if cell.cell_type == "code"]
    assert code_cells
    assert all(cell.execution_count is None for cell in code_cells)
    assert all(not cell.outputs for cell in code_cells)
