"""MCP tools for Tasks/Kanban module."""

import mcp_server.db  # noqa: F401

from mcp_server.server import mcp
from natrix.models import Board, Column, Card
from natrix.services import crud


@mcp.tool()
def natrix_list_boards() -> str:
    """List all Kanban boards."""
    boards = crud.list_all(Board, limit=100)
    if not boards:
        return "No boards found."

    lines = [f"Found {len(boards)} board(s):\n"]
    for b in boards:
        # Count columns and cards for this board
        columns = crud.list_all(Column, filters={"board_id": b.id}, limit=100)
        total_cards = 0
        for col in columns:
            total_cards += crud.count(Card, filters={"column_id": col.id})
        lines.append(f"- **{b.name}** (id: {b.id}) — {len(columns)} columns, {total_cards} cards")
    return "\n".join(lines)


@mcp.tool()
def natrix_get_board(board_id: str) -> str:
    """Get a board with all its columns and cards.

    Args:
        board_id: The board's unique ID.
    """
    board = crud.get_by_id(Board, board_id)
    if not board:
        return f"Board not found: {board_id}"

    columns = crud.list_all(
        Column,
        filters={"board_id": board_id},
        order_by="position",
        descending=False,
        limit=100,
    )

    lines = [f"# {board.name}\n"]

    for col in columns:
        cards = crud.list_all(
            Card,
            filters={"column_id": col.id},
            order_by="position",
            descending=False,
            limit=100,
        )
        lines.append(f"\n## {col.name} ({len(cards)} cards)")
        for card in cards:
            priority_icon = {
                "urgent": "[!!!]",
                "high": "[!!]",
                "medium": "[!]",
                "low": "[-]",
            }.get(card.priority, "[?]")
            lines.append(f"  {priority_icon} **{card.title}** (id: {card.id})")
            if card.description:
                lines.append(f"      {card.description[:80]}")

    return "\n".join(lines)


@mcp.tool()
def natrix_create_card(
    column_id: str,
    title: str,
    description: str = "",
    priority: str = "medium",
    assignee: str = "",
    labels: str = "",
) -> str:
    """Create a new card in a Kanban column.

    Args:
        column_id: The column's unique ID (required).
        title: Card title (required).
        description: Card description.
        priority: Priority (low|medium|high|urgent).
        assignee: Assignee ("human" or "agent").
        labels: Comma-separated labels.
    """
    column = crud.get_by_id(Column, column_id)
    if not column:
        return f"Column not found: {column_id}"

    # Get next position
    existing = crud.list_all(Card, filters={"column_id": column_id}, limit=1000)
    position = len(existing)

    card = crud.create(Card, {
        "column_id": column_id,
        "title": title,
        "description": description,
        "priority": priority,
        "assignee": assignee,
        "labels": labels,
        "position": position,
    })
    return f"Created card: {card.title} (id: {card.id}) in column {column.name}"


@mcp.tool()
def natrix_move_card(card_id: str, target_column_id: str) -> str:
    """Move a card to a different column.

    Args:
        card_id: The card's unique ID.
        target_column_id: The target column's unique ID.
    """
    card = crud.get_by_id(Card, card_id)
    if not card:
        return f"Card not found: {card_id}"

    target_col = crud.get_by_id(Column, target_column_id)
    if not target_col:
        return f"Target column not found: {target_column_id}"

    # Get next position in target column
    existing = crud.list_all(Card, filters={"column_id": target_column_id}, limit=1000)
    position = len(existing)

    crud.update(Card, card_id, {
        "column_id": target_column_id,
        "position": position,
    })
    return f"Moved card '{card.title}' to column '{target_col.name}'"


@mcp.tool()
def natrix_update_card(
    card_id: str,
    title: str = "",
    description: str = "",
    priority: str = "",
    assignee: str = "",
    labels: str = "",
) -> str:
    """Update a card's fields.

    Args:
        card_id: The card's unique ID (required).
        title: New title.
        description: New description.
        priority: New priority.
        assignee: New assignee.
        labels: New labels.
    """
    data = {}
    if title:
        data["title"] = title
    if description:
        data["description"] = description
    if priority:
        data["priority"] = priority
    if assignee:
        data["assignee"] = assignee
    if labels:
        data["labels"] = labels

    if not data:
        return "No fields to update."

    card = crud.update(Card, card_id, data)
    if not card:
        return f"Card not found: {card_id}"

    return f"Updated card: {card.title} (id: {card.id})"
