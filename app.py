from flask import Flask, jsonify, render_template, request

from solver import solve_with_steps, validate_grid
from storage import delete_sudoku, list_sudokus, load_sudoku, save_sudoku

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/sudokus")
def api_list_sudokus():
    return jsonify(list_sudokus())


@app.get("/api/sudokus/<sudoku_id>")
def api_load_sudoku(sudoku_id):
    sudoku = load_sudoku(sudoku_id)
    if not sudoku:
        return jsonify({"error": "Sudoku not found"}), 404
    return jsonify(sudoku)


@app.post("/api/sudokus")
def api_save_sudoku():
    payload = request.get_json(force=True)
    name = payload.get("name", "").strip() or "Untitled Sudoku"
    grid = payload.get("grid")

    ok, error = validate_grid(grid)
    if not ok:
        return jsonify({"error": error}), 400

    sudoku = save_sudoku(name, grid)
    return jsonify(sudoku), 201


@app.delete("/api/sudokus/<sudoku_id>")
def api_delete_sudoku(sudoku_id):
    deleted = delete_sudoku(sudoku_id)
    if not deleted:
        return jsonify({"error": "Sudoku not found"}), 404
    return jsonify({"ok": True})


@app.post("/api/solve")
def api_solve():
    payload = request.get_json(force=True)
    grid = payload.get("grid")

    ok, error = validate_grid(grid)
    if not ok:
        return jsonify({"error": error}), 400

    try:
        result = solve_with_steps(grid)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True)
