"""Tasks/Kanban module state."""

import reflex as rx

from natrix.models import Board, Column, Card
from natrix.services import crud


class TasksState(rx.State):
    """State for the Tasks/Kanban module."""

    boards: list[dict] = []
    current_board: dict = {}
    columns: list[dict] = []
    total_boards: int = 0
    view: str = "list"

    # Card form
    show_card_form: bool = False
    card_form_column_id: str = ""
    card_form_title: str = ""
    card_form_description: str = ""
    card_form_priority: str = "medium"
    card_form_assignee: str = ""

    # Board form
    show_board_form: bool = False
    board_form_name: str = ""

    def load_boards(self) -> None:
        results = crud.list_all(Board, limit=100)
        self.boards = [
            {
                "id": b.id,
                "name": b.name,
                "created_at": b.created_at.strftime("%Y-%m-%d") if b.created_at else "",
            }
            for b in results
        ]
        self.total_boards = len(self.boards)

    def view_board(self, board_id: str) -> None:
        board = crud.get_by_id(Board, board_id)
        if not board:
            return
        self.current_board = {"id": board.id, "name": board.name}

        cols = crud.list_all(Column, filters={"board_id": board_id}, order_by="position", descending=False, limit=20)
        self.columns = []
        for col in cols:
            cards = crud.list_all(Card, filters={"column_id": col.id}, order_by="position", descending=False, limit=100)
            self.columns.append({
                "id": col.id,
                "name": col.name,
                "position": str(col.position),
                "cards": [
                    {
                        "id": c.id, "title": c.title, "description": c.description,
                        "priority": c.priority, "assignee": c.assignee, "labels": c.labels,
                        "column_id": c.column_id,
                    }
                    for c in cards
                ],
            })
        self.view = "board"

    def create_board(self) -> None:
        if not self.board_form_name.strip():
            return
        board = crud.create(Board, {"name": self.board_form_name.strip()})
        if board:
            # Create default columns
            for i, name in enumerate(["Backlog", "Todo", "In Progress", "Done"]):
                crud.create(Column, {"board_id": board.id, "name": name, "position": i})
        self.show_board_form = False
        self.board_form_name = ""
        self.load_boards()

    def open_board_form(self) -> None:
        self.board_form_name = ""
        self.show_board_form = True

    def close_board_form(self) -> None:
        self.show_board_form = False

    def open_card_form(self, column_id: str) -> None:
        self.card_form_column_id = column_id
        self.card_form_title = ""
        self.card_form_description = ""
        self.card_form_priority = "medium"
        self.card_form_assignee = ""
        self.show_card_form = True

    def close_card_form(self) -> None:
        self.show_card_form = False

    def create_card(self) -> None:
        if not self.card_form_title.strip():
            return
        existing = crud.list_all(Card, filters={"column_id": self.card_form_column_id}, limit=1000)
        crud.create(Card, {
            "column_id": self.card_form_column_id,
            "title": self.card_form_title.strip(),
            "description": self.card_form_description.strip(),
            "priority": self.card_form_priority,
            "assignee": self.card_form_assignee.strip(),
            "position": len(existing),
        })
        self.show_card_form = False
        self.view_board(self.current_board.get("id", ""))

    def move_card_to(self, card_id: str, target_column_id: str) -> None:
        existing = crud.list_all(Card, filters={"column_id": target_column_id}, limit=1000)
        crud.update(Card, card_id, {"column_id": target_column_id, "position": len(existing)})
        self.view_board(self.current_board.get("id", ""))

    def go_back(self) -> None:
        self.view = "list"
        self.load_boards()
