from sqlalchemy.orm import Session


class BaseRepository:
    """仓储基类：统一持有数据库会话，供子类复用。"""

    def __init__(self, db: Session):
        self.db = db
