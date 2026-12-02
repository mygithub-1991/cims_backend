from sqlalchemy.orm import Session
from app.models import SyncTombstone


def log_tombstone(db: Session, entity: str, entity_id: int) -> None:
    """Remember a permanent delete so mobile devices can drop the row too (committed with the delete)."""
    db.add(SyncTombstone(entity=entity, entity_id=entity_id))
