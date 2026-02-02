"""Data retention and cleanup service.

Policy:
- Events older than 365 days are flagged for deletion.
- A 7-day warning is displayed in the UI before deletion.
- After the warning period, cleanup executes.
"""

from datetime import datetime, timezone, timedelta

from sqlmodel import select, func, text

from natrix.models.agent_event import AgentSession, AgentEvent
from natrix.models.database import get_session, engine


RETENTION_DAYS = 365
WARNING_DAYS = 7


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def get_retention_stats() -> dict:
    """Get statistics about events approaching or past retention.

    Returns:
        {
            "total_events": int,
            "total_sessions": int,
            "expiring_events": int,   # events past 365 days
            "warning_events": int,     # events between 358-365 days (warning zone)
            "oldest_event_date": str,
            "needs_cleanup": bool,
            "warning_active": bool,
        }
    """
    now = _utcnow()
    retention_cutoff = now - timedelta(days=RETENTION_DAYS)
    warning_cutoff = now - timedelta(days=RETENTION_DAYS - WARNING_DAYS)

    with get_session() as db:
        total_events = db.exec(
            select(func.count()).select_from(AgentEvent)
        ).one()

        total_sessions = db.exec(
            select(func.count()).select_from(AgentSession)
        ).one()

        # Events past retention period
        expiring_events = db.exec(
            select(func.count())
            .select_from(AgentEvent)
            .where(AgentEvent.timestamp < retention_cutoff)
        ).one()

        # Events in warning zone (between 358 and 365 days old)
        warning_events = db.exec(
            select(func.count())
            .select_from(AgentEvent)
            .where(AgentEvent.timestamp < warning_cutoff)
            .where(AgentEvent.timestamp >= retention_cutoff)
        ).one()

        # Oldest event
        oldest = db.exec(
            select(AgentEvent.timestamp)
            .order_by(AgentEvent.timestamp.asc())
            .limit(1)
        ).first()

    return {
        "total_events": total_events,
        "total_sessions": total_sessions,
        "expiring_events": expiring_events,
        "warning_events": warning_events,
        "oldest_event_date": oldest.isoformat() if oldest else "",
        "needs_cleanup": expiring_events > 0,
        "warning_active": warning_events > 0,
    }


def cleanup_old_events() -> dict:
    """Delete events older than the retention period.

    Also cleans up orphan sessions (sessions with no remaining events).

    Returns:
        {
            "deleted_events": int,
            "deleted_sessions": int,
        }
    """
    now = _utcnow()
    retention_cutoff = now - timedelta(days=RETENTION_DAYS)

    with get_session() as db:
        # Find and delete old events
        old_events = db.exec(
            select(AgentEvent).where(AgentEvent.timestamp < retention_cutoff)
        ).all()

        deleted_events = len(old_events)
        affected_session_ids = set()

        for event in old_events:
            affected_session_ids.add(event.session_id)
            db.delete(event)

        db.commit()

        # Clean up orphan sessions (sessions with zero remaining events)
        deleted_sessions = 0
        for session_id in affected_session_ids:
            remaining = db.exec(
                select(func.count())
                .select_from(AgentEvent)
                .where(AgentEvent.session_id == session_id)
            ).one()

            if remaining == 0:
                session = db.get(AgentSession, session_id)
                if session:
                    db.delete(session)
                    deleted_sessions += 1

        db.commit()

    return {
        "deleted_events": deleted_events,
        "deleted_sessions": deleted_sessions,
    }
