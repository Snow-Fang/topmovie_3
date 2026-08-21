from typing import Optional

from topmovie.domain.models import AuditLog
from topmovie.repository.base_repository import BaseRepository


class AuditRepository(BaseRepository):
    """操作审计日志仓储。"""

    def create(
        self,
        action: str,
        resource: str,
        user_id: Optional[int] = None,
        resource_id: Optional[str] = None,
        detail: Optional[str] = None,
    ) -> AuditLog:
        """写入一条审计日志。"""
        log = AuditLog(
            action=action,
            resource=resource,
            user_id=user_id,
            resource_id=resource_id,
            detail=detail,
        )
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log
