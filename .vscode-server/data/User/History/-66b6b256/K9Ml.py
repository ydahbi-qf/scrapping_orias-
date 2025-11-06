from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from app.models.deal import Deal

def upsert_deal(session: Session, deal_data: dict) -> None:
    """
    Insère un deal en base ou le met à jour s'il existe déjà (upsert).
    Nécessite PostgreSQL.
    """
    stmt = insert(Deal).values(**deal_data)
    stmt = stmt.on_conflict_do_update(
        index_elements=["id"],  # clé de conflit → ici l'ID
        set_=deal_data          # colonnes à mettre à jour
    )
    session.execute(stmt)
    session.commit()

