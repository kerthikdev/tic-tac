"""Simple command-line Tic-Tac-Toe game for two players."""

from __future__ import annotations

WINNING_LINES = (
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
)


def print_board(board: list[str]) -> None:
    """Display the 3x3 board with cell numbers for empty squares."""
    cells = [cell if cell != " " else str(i + 1) for i, cell in enumerate(board)]
    print()
    for row in range(0, 9, 3):
        print(f" {cells[row]} | {cells[row + 1]} | {cells[row + 2]} ")
        if row < 6:
            print("---+---+---")
    print()


def check_winner(board: list[str]) -> str | None:
    """Return 'X' or 'O' if a player has won, otherwise None."""
    for a, b, c in WINNING_LINES:
        if board[a] != " " and board[a] == board[b] == board[c]:
            return board[a]
    return None


def get_move(board: list[str], player: str) -> int:
    """Prompt the current player for a valid move index (0-8)."""
    while True:
        raw = input(f"Player {player}, choose a square (1-9): ").strip()
        if not raw.isdigit():
            print("Please enter a number from 1 to 9.")
            continue

        index = int(raw) - 1
        if index < 0 or index > 8:
            print("Number must be between 1 and 9.")
            continue
        if board[index] != " ":
            print("That square is already taken. Try another.")
            continue

        return index


def play_game() -> None:
    """Run a single match of Tic-Tac-Toe."""
    board = [" "] * 9
    current_player = "X"

    print("Welcome to Tic-Tac-Toe!")
    print_board(board)

    while True:
        move = get_move(board, current_player)
        board[move] = current_player
        print_board(board)

        winner = check_winner(board)
        if winner:
            print(f"Player {winner} wins!")
            break

        if " " not in board:
            print("It's a draw!")
            break

        current_player = "O" if current_player == "X" else "X"


if __name__ == "__main__":
    try:
        play_game()
    except (KeyboardInterrupt, EOFError):
        print("\nGame exited.")
