from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from typing import Iterable

Grid = list[list[int]]
Cell = tuple[int, int]
State = dict[Cell, set[int]]


class Contradiction(Exception):
    pass


@dataclass
class Recorder:
    steps: list[dict]

    def add(self, kind: str, message: str, state: State, cell: Cell | None = None, value: int | None = None):
        self.steps.append(
            {
                "kind": kind,
                "message": message,
                "cell": list(cell) if cell else None,
                "value": value,
                "grid": state_to_grid(state),
                "candidates": state_to_candidates(state),
            }
        )


def validate_grid(grid) -> tuple[bool, str | None]:
    if not isinstance(grid, list) or len(grid) != 9:
        return False, "Grid must have 9 rows"

    for row in grid:
        if not isinstance(row, list) or len(row) != 9:
            return False, "Every row must have 9 cells"
        for value in row:
            if not isinstance(value, int) or value < 0 or value > 9:
                return False, "Cells must be integers from 0 to 9"

    return True, None


def units() -> list[list[Cell]]:
    result: list[list[Cell]] = []

    for r in range(9):
        result.append([(r, c) for c in range(9)])

    for c in range(9):
        result.append([(r, c) for r in range(9)])

    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            result.append([(r, c) for r in range(br, br + 3) for c in range(bc, bc + 3)])

    return result


ALL_UNITS = units()


def peers(cell: Cell) -> set[Cell]:
    r, c = cell
    result = set()

    for i in range(9):
        result.add((r, i))
        result.add((i, c))

    br = (r // 3) * 3
    bc = (c // 3) * 3
    for rr in range(br, br + 3):
        for cc in range(bc, bc + 3):
            result.add((rr, cc))

    result.remove(cell)
    return result


PEERS = {(r, c): peers((r, c)) for r in range(9) for c in range(9)}


def grid_to_state(grid: Grid) -> State:
    state: State = {}

    for r in range(9):
        for c in range(9):
            value = grid[r][c]
            state[(r, c)] = {value} if value else set(range(1, 10))

    return state


def state_to_grid(state: State) -> Grid:
    grid = [[0 for _ in range(9)] for _ in range(9)]
    for (r, c), candidates in state.items():
        if len(candidates) == 1:
            grid[r][c] = next(iter(candidates))
    return grid


def state_to_candidates(state: State) -> list[list[list[int]]]:
    return [
        [sorted(state[(r, c)]) for c in range(9)]
        for r in range(9)
    ]


def assert_consistent(state: State):
    for cell, candidates in state.items():
        if not candidates:
            raise Contradiction(f"Cell {cell} has no candidates")

    for unit in ALL_UNITS:
        fixed = []
        for cell in unit:
            candidates = state[cell]
            if len(candidates) == 1:
                fixed.append(next(iter(candidates)))
        if len(fixed) != len(set(fixed)):
            raise Contradiction("Duplicate fixed value in unit")


def propagate(state: State, recorder: Recorder | None = None):
    changed = True

    while changed:
        changed = False
        assert_consistent(state)

        # Naked singles: a collapsed cell removes its value from all peers.
        singles = [
            (cell, next(iter(candidates)))
            for cell, candidates in state.items()
            if len(candidates) == 1
        ]

        for cell, value in singles:
            for peer in PEERS[cell]:
                if value in state[peer] and len(state[peer]) > 1:
                    state[peer].remove(value)
                    changed = True
                    if recorder:
                        recorder.add(
                            "eliminate",
                            f"{value} removed from {human(peer)} because {human(cell)} is collapsed",
                            state,
                            peer,
                            value,
                        )

                    if not state[peer]:
                        raise Contradiction(f"{human(peer)} has no candidates")

                    if len(state[peer]) == 1 and recorder:
                        collapsed = next(iter(state[peer]))
                        recorder.add(
                            "collapse",
                            f"{human(peer)} collapsed to {collapsed}",
                            state,
                            peer,
                            collapsed,
                        )

        # Hidden singles: inside a row, column or block, a value has only one possible cell.
        for unit in ALL_UNITS:
            for value in range(1, 10):
                possible = [cell for cell in unit if value in state[cell]]
                if len(possible) == 0:
                    raise Contradiction(f"No place for {value} in a unit")
                if len(possible) == 1:
                    cell = possible[0]
                    if len(state[cell]) > 1:
                        state[cell] = {value}
                        changed = True
                        if recorder:
                            recorder.add(
                                "hidden-single",
                                f"{human(cell)} is the only place for {value} in its unit",
                                state,
                                cell,
                                value,
                            )


def solved(state: State) -> bool:
    return all(len(candidates) == 1 for candidates in state.values())


def entropy_cell(state: State) -> Cell | None:
    open_cells = [cell for cell, candidates in state.items() if len(candidates) > 1]
    if not open_cells:
        return None
    return min(open_cells, key=lambda cell: len(state[cell]))


def solve_state(state: State, recorder: Recorder, depth: int = 0) -> State:
    propagate(state, recorder)

    if solved(state):
        recorder.add("solved", "Sudoku solved", state)
        return state

    cell = entropy_cell(state)
    if cell is None:
        return state

    candidates = sorted(state[cell])
    recorder.add(
        "choose",
        f"Lowest entropy cell is {human(cell)} with candidates {candidates}",
        state,
        cell,
    )

    for value in candidates:
        branch = deepcopy(state)
        branch[cell] = {value}

        recorder.add(
            "guess",
            f"Measuring {human(cell)} as {value}",
            branch,
            cell,
            value,
        )

        try:
            return solve_state(branch, recorder, depth + 1)
        except Contradiction as exc:
            recorder.add(
                "backtrack",
                f"Contradiction after {human(cell)} = {value}: {exc}",
                branch,
                cell,
                value,
            )

    raise Contradiction(f"All candidates failed for {human(cell)}")


def solve_with_steps(grid: Grid) -> dict:
    state = grid_to_state(grid)
    recorder = Recorder(steps=[])

    recorder.add("start", "Initial superposition", state)

    try:
        solved_state = solve_state(state, recorder)
    except Contradiction as exc:
        raise ValueError(f"Sudoku is unsolvable or inconsistent: {exc}") from exc

    return {
        "solved": state_to_grid(solved_state),
        "steps": recorder.steps,
    }


def human(cell: Cell) -> str:
    r, c = cell
    return f"R{r + 1}C{c + 1}"
