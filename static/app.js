const boardEl = document.querySelector("#board");
const savedListEl = document.querySelector("#savedList");
const statusEl = document.querySelector("#status");
const logEl = document.querySelector("#log");
const nameEl = document.querySelector("#sudokuName");
const speedEl = document.querySelector("#speed");

let stopAnimation = false;
let givenCells = new Set();

function emptyGrid() {
  return Array.from({ length: 9 }, () => Array.from({ length: 9 }, () => 0));
}

function renderBoard(grid = emptyGrid(), candidates = null, active = null, kind = null) {
  boardEl.innerHTML = "";

  for (let r = 0; r < 9; r++) {
    for (let c = 0; c < 9; c++) {
      const cell = document.createElement("div");
      cell.className = "cell";

      const key = `${r},${c}`;
      if (givenCells.has(key)) cell.classList.add("given");
      if (active && active[0] === r && active[1] === c) {
        cell.classList.add(kind === "backtrack" ? "backtrack" : kind === "guess" ? "guess" : "active");
      }

      const input = document.createElement("input");
      input.inputMode = "numeric";
      input.maxLength = 1;
      input.value = grid[r][c] === 0 ? "" : String(grid[r][c]);

      input.addEventListener("input", () => {
        input.value = input.value.replace(/[^1-9]/g, "").slice(0, 1);
        givenCells = collectFixedCells();
      });

      cell.appendChild(input);

      if (!grid[r][c] && candidates && candidates[r][c]?.length > 1) {
        const cand = document.createElement("div");
        cand.className = "candidates";

        for (let i = 1; i <= 9; i++) {
          const span = document.createElement("span");
          span.textContent = candidates[r][c].includes(i) ? i : "";
          cand.appendChild(span);
        }

        cell.appendChild(cand);
      }

      boardEl.appendChild(cell);
    }
  }
}

function collectFixedCells() {
  const fixed = new Set();
  const inputs = [...boardEl.querySelectorAll("input")];

  inputs.forEach((input, idx) => {
    if (input.value) {
      const r = Math.floor(idx / 9);
      const c = idx % 9;
      fixed.add(`${r},${c}`);
    }
  });

  return fixed;
}

function readGrid() {
  const inputs = [...boardEl.querySelectorAll("input")];
  const grid = emptyGrid();

  inputs.forEach((input, idx) => {
    const r = Math.floor(idx / 9);
    const c = idx % 9;
    grid[r][c] = input.value ? Number(input.value) : 0;
  });

  return grid;
}

function setStatus(text) {
  statusEl.textContent = text;
}

function addLog(text) {
  const entry = document.createElement("div");
  entry.className = "log-entry";
  entry.textContent = text;
  logEl.prepend(entry);
}

function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

async function loadSavedList() {
  const res = await fetch("/api/sudokus");
  const items = await res.json();

  savedListEl.innerHTML = "";

  for (const item of items) {
    const row = document.createElement("div");
    row.className = "saved-item";

    const title = document.createElement("strong");
    title.textContent = item.name;

    const loadBtn = document.createElement("button");
    loadBtn.textContent = "Laden";
    loadBtn.addEventListener("click", () => {
      nameEl.value = item.name;
      givenCells = fixedCellsFromGrid(item.grid);
      renderBoard(item.grid);
      setStatus(`Geladen: ${item.name}`);
    });

    const deleteBtn = document.createElement("button");
    deleteBtn.textContent = "X";
    deleteBtn.addEventListener("click", async () => {
      await fetch(`/api/sudokus/${item.id}`, { method: "DELETE" });
      await loadSavedList();
    });

    row.append(title, loadBtn, deleteBtn);
    savedListEl.appendChild(row);
  }
}

function fixedCellsFromGrid(grid) {
  const fixed = new Set();
  for (let r = 0; r < 9; r++) {
    for (let c = 0; c < 9; c++) {
      if (grid[r][c]) fixed.add(`${r},${c}`);
    }
  }
  return fixed;
}

document.querySelector("#newBtn").addEventListener("click", () => {
  stopAnimation = true;
  givenCells = new Set();
  nameEl.value = "Untitled Sudoku";
  logEl.innerHTML = "";
  renderBoard();
  setStatus("Neues Sudoku.");
});

document.querySelector("#saveBtn").addEventListener("click", async () => {
  const payload = {
    name: nameEl.value,
    grid: readGrid(),
  };

  const res = await fetch("/api/sudokus", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const err = await res.json();
    setStatus(err.error ?? "Fehler beim Speichern");
    return;
  }

  const saved = await res.json();
  setStatus(`Gespeichert: ${saved.name}`);
  await loadSavedList();
});

document.querySelector("#stopBtn").addEventListener("click", () => {
  stopAnimation = true;
  setStatus("Animation gestoppt.");
});

document.querySelector("#solveBtn").addEventListener("click", async () => {
  stopAnimation = false;
  givenCells = collectFixedCells();
  logEl.innerHTML = "";

  const res = await fetch("/api/solve", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ grid: readGrid() }),
  });

  const payload = await res.json();

  if (!res.ok) {
    setStatus(payload.error ?? "Solver error");
    return;
  }

  setStatus(`${payload.steps.length} Solver-Schritte erhalten. Animation läuft.`);

  for (const step of payload.steps) {
    if (stopAnimation) break;

    renderBoard(step.grid, step.candidates, step.cell, step.kind);
    addLog(`[${step.kind}] ${step.message}`);
    setStatus(step.message);

    const delay = Number(speedEl.max) - Number(speedEl.value) + Number(speedEl.min);
    await sleep(delay);
  }

  if (!stopAnimation) {
    renderBoard(payload.solved);
    setStatus("Gelöst.");
  }
});

renderBoard();
loadSavedList();
