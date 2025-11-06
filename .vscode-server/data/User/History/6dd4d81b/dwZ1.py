import os
from datetime import datetime, timezone
from typing import Iterator, Optional, Any, List, Dict

from sqlalchemy import create_engine, MetaData, Table, select, and_, or_, text
from sqlalchemy.engine import Engine, RowMapping


def get_engine() -> Engine:
    """
    Crée un engine SQLAlchemy à partir de l'URL dans la variable d'environnement DATABASE_URI.
    Exemple : postgresql+psycopg://user:password@host:5432/dbname
    """
    db_uri = os.getenv("DATABASE_URI")
    if not db_uri:
        raise RuntimeError("Veuillez définir la variable d'environnement DATABASE_URI.")
    return create_engine(db_uri, pool_pre_ping=True, future=True)


def reflect_articles_table(engine: Engine, table_name: str = "Article") -> Table:
    """
    Réfléchit la table des articles (DealFact) depuis la base.
    Par défaut le nom de table est 'Article'. Adaptez si besoin ('articles', etc.).
    """
    metadata = MetaData()
    return Table(table_name, metadata, autoload_with=engine)


def iter_article_batches(
    engine: Engine,
    batch_size: int = 1000,
    start_updated_at: Optional[datetime] = None,
    start_id: Optional[int] = None,
    table_name: str = "Article",
    extra_where_sql: Optional[str] = None,
) -> Iterator[List[Dict[str, Any]]]:
    """
    Itère sur la table Article par lots (keyset pagination) ordonnée par (updated_at, id).

    Paramètres
    ----------
    engine : Engine
        Engine SQLAlchemy connecté à la base.
    batch_size : int
        Taille des lots retournés.
    start_updated_at : Optional[datetime]
        Watermark de départ pour updated_at (inclusif). Si None, démarre à l'époque Unix.
    start_id : Optional[int]
        ID minimal pour départ (0 si None).
    table_name : str
        Nom de la table à lire (par défaut 'Article').
    extra_where_sql : Optional[str]
        Clause SQL additionnelle (ex: "source_domain = 'cfnews.fr'") appliquée à chaque batch.

    Yields
    ------
    List[Dict[str, Any]]
        Un lot d'articles (chaque ligne est un dict colonne->valeur).
    """
    articles = reflect_articles_table(engine, table_name)

    # Colonnes nécessaires : 'updated_at' et 'id'
    if "updated_at" not in articles.c or "id" not in articles.c:
        raise RuntimeError(
            f"La table '{table_name}' doit contenir les colonnes 'updated_at' et 'id' pour cette pagination."
        )

    last_updated_at = start_updated_at or datetime.fromtimestamp(0, tz=timezone.utc)
    last_id = start_id or 0

    with engine.connect() as conn:
        while True:
            base_where = or_(
                articles.c.updated_at > last_updated_at,
                and_(
                    articles.c.updated_at == last_updated_at,
                    articles.c.id > last_id,
                ),
            )

            where_clause = base_where
            if extra_where_sql:
                # Ajout d'un filtre brut optionnel (ex: "country = 'FR'")
                where_clause = and_(where_clause, text(extra_where_sql))

            stmt = (
                select(articles)
                .where(where_clause)
                .order_by(articles.c.updated_at.asc(), articles.c.id.asc())
                .limit(batch_size)
            )

            rows = conn.execute(stmt).mappings().all()  # type: List[RowMapping]
            if not rows:
                break

            # Conversion RowMapping -> dict pour un usage simple en aval
            batch = [dict(r) for r in rows]
            yield batch

            # Mise à jour du curseur (keyset)
            last_row = rows[-1]
            last_updated_at = last_row["updated_at"]
            last_id = last_row["id"]


if __name__ == "__main__":
    # Exemple d'utilisation simple : impression des tailles de batch
    eng = get_engine()
    for i, batch in enumerate(
        iter_article_batches(
            eng,
            batch_size=1000,
            start_updated_at=None,  # ou datetime(2025, 1, 1, tzinfo=timezone.utc)
            start_id=None,
            table_name="Article",   # adaptez si nécessaire
            extra_where_sql=None,   # ex: "source_domain = 'cfnews.fr'"
        ),
        start=1,
    ):
        print(f"Batch {i}: {len(batch)} lignes")
