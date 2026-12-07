# core/database.py
from __future__ import annotations

import threading
from datetime import datetime
from typing import Optional

from sqlalchemy import create_engine, Column, BigInteger, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.dialects.postgresql import JSONB, insert as pg_insert

from config import DATABASE_URL

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class PlayerRow(Base):
    __tablename__ = "players"

    user_id = Column(BigInteger, primary_key=True)
    data = Column(JSONB, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


Base.metadata.create_all(bind=engine)

# ====================== In-Memory Cache ======================
_players_cache: dict[str, dict] = {}
_cache_lock = threading.RLock()
_cache_loaded = False


def load_all_players() -> dict:
    """بارگذاری کامل از دیتابیس (فقط یک بار در استارت)"""
    global _cache_loaded
    session = SessionLocal()
    try:
        rows = session.query(PlayerRow).all()
        result = {}
        for row in rows:
            result[str(row.user_id)] = row.data
        with _cache_lock:
            _players_cache.clear()
            _players_cache.update(result)
            _cache_loaded = True
        return result
    finally:
        session.close()


def get_player_data(user_id: int | str) -> Optional[dict]:
    key = str(user_id)
    with _cache_lock:
        if not _cache_loaded:
            load_all_players()
        return _players_cache.get(key)


def save_player_data(user_id: int | str, data: dict) -> None:
    """ذخیره فقط یک بازیکن (سریع)"""
    key = str(user_id)
    with _cache_lock:
        _players_cache[key] = data

    session = SessionLocal()
    try:
        now = datetime.utcnow()
        stmt = pg_insert(PlayerRow).values(
            user_id=int(user_id),
            data=data,
            updated_at=now
        )
        stmt = stmt.on_conflict_do_update(
            index_elements=["user_id"],
            set_={"data": stmt.excluded.data, "updated_at": now}
        )
        session.execute(stmt)
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_all_players() -> dict:
    with _cache_lock:
        if not _cache_loaded:
            load_all_players()
        return dict(_players_cache)
