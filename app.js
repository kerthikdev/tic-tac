const WINNING_LINES = [
  [0, 1, 2],
  [3, 4, 5],
  [6, 7, 8],
  [0, 3, 6],
  [1, 4, 7],
  [2, 5, 8],
  [0, 4, 8],
  [2, 4, 6],
];

const cells = Array.from(document.querySelectorAll(".cell"));
const modeButtons = Array.from(document.querySelectorAll(".mode-btn"));
const statusEl = document.getElementById("status");
const scoreXEl = document.getElementById("score-x");
const scoreOEl = document.getElementById("score-o");
const scoreDrawEl = document.getElementById("score-draw");
const labelXEl = document.getElementById("label-x");
const labelOEl = document.getElementById("label-o");
const newRoundBtn = document.getElementById("new-round-btn");
const resetScoreBtn = document.getElementById("reset-score-btn");

let board = Array(9).fill("");
let currentPlayer = "X";
let gameOver = false;
let isAiThinking = false;
let mode = "pvp";
let aiTimerId = null;
const scores = { X: 0, O: 0, draw: 0 };

function findWinner(state) {
  for (const line of WINNING_LINES) {
    const [a, b, c] = line;
    if (state[a] && state[a] === state[b] && state[a] === state[c]) {
      return { winner: state[a], line };
    }
  }
  return null;
}

function getAvailableMoves(state) {
  const moves = [];
  for (let i = 0; i < state.length; i += 1) {
    if (!state[i]) moves.push(i);
  }
  return moves;
}

function minimax(state, depth, isMaximizing) {
  const result = findWinner(state);
  if (result) {
    return result.winner === "O" ? 10 - depth : depth - 10;
  }
  const available = getAvailableMoves(state);
  if (available.length === 0) return 0;

  if (isMaximizing) {
    let best = -Infinity;
    for (const idx of available) {
      state[idx] = "O";
      best = Math.max(best, minimax(state, depth + 1, false));
      state[idx] = "";
    }
    return best;
  }

  let best = Infinity;
  for (const idx of available) {
    state[idx] = "X";
    best = Math.min(best, minimax(state, depth + 1, true));
    state[idx] = "";
  }
  return best;
}

function pickAiMove() {
  const available = getAvailableMoves(board);
  if (available.length === 0) return -1;

  if (mode === "ai-easy") {
    return available[Math.floor(Math.random() * available.length)];
  }

  let bestScore = -Infinity;
  let bestMove = available[0];
  for (const idx of available) {
    board[idx] = "O";
    const score = minimax(board, 0, false);
    board[idx] = "";
    if (score > bestScore) {
      bestScore = score;
      bestMove = idx;
    }
  }
  return bestMove;
}

function playerName(player) {
  if (mode === "pvp") return `Player ${player}`;
  return player === "X" ? "You (X)" : "Computer (O)";
}

function renderBoard(winningLine = []) {
  cells.forEach((cell, index) => {
    const mark = board[index];
    cell.textContent = mark;
    cell.className = "cell";
    if (mark) cell.classList.add(mark.toLowerCase());
    if (winningLine.includes(index)) cell.classList.add("win");
    cell.disabled = Boolean(mark) || gameOver || isAiThinking;
  });
}

function renderScores() {
  scoreXEl.textContent = scores.X;
  scoreOEl.textContent = scores.O;
  scoreDrawEl.textContent = scores.draw;
  labelXEl.textContent = mode === "pvp" ? "Player X" : "You (X)";
  labelOEl.textContent = mode === "pvp" ? "Player O" : "Computer (O)";
}

function applyMove(index) {
  if (gameOver || board[index]) return;

  board[index] = currentPlayer;
  const result = findWinner(board);

  if (result) {
    gameOver = true;
    scores[result.winner] += 1;
    statusEl.textContent = `${playerName(result.winner)} wins!`;
    renderScores();
    renderBoard(result.line);
    return;
  }

  if (getAvailableMoves(board).length === 0) {
    gameOver = true;
    scores.draw += 1;
    statusEl.textContent = "It's a draw!";
    renderScores();
    renderBoard();
    return;
  }

  currentPlayer = currentPlayer === "X" ? "O" : "X";
  statusEl.textContent = `${playerName(currentPlayer)}'s turn`;
  renderBoard();

  if (mode !== "pvp" && currentPlayer === "O") {
    isAiThinking = true;
    renderBoard();
    aiTimerId = setTimeout(() => {
      isAiThinking = false;
      const aiMove = pickAiMove();
      if (aiMove !== -1) applyMove(aiMove);
    }, 220);
  }
}

function startNewRound() {
  if (aiTimerId) {
    clearTimeout(aiTimerId);
    aiTimerId = null;
  }
  board = Array(9).fill("");
  currentPlayer = "X";
  gameOver = false;
  isAiThinking = false;
  statusEl.textContent = `${playerName(currentPlayer)}'s turn`;
  renderBoard();
}

function resetScores() {
  scores.X = 0;
  scores.O = 0;
  scores.draw = 0;
  renderScores();
  startNewRound();
}

cells.forEach((cell) => {
  cell.addEventListener("click", () => {
    if (isAiThinking || gameOver) return;
    const index = Number(cell.dataset.index);
    applyMove(index);
  });
});

modeButtons.forEach((btn) => {
  btn.addEventListener("click", () => {
    const nextMode = btn.dataset.mode;
    if (nextMode === mode) return;
    mode = nextMode;
    modeButtons.forEach((b) => b.classList.toggle("active", b === btn));
    resetScores();
  });
});

newRoundBtn.addEventListener("click", startNewRound);
resetScoreBtn.addEventListener("click", resetScores);

renderScores();
renderBoard();
