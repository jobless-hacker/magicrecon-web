from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid

class Scan(BaseModel):
    scan_id: str
    target_type: str        # domain | wildcard | list
    target_value: str
    mode: str               # all | passive | active | recon | vuln | massive
    status: str             # created | running | completed | failed | stopped
    created_at: datetime
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    pid: Optional[int] = None

    @staticmethod
    def create(target_type, target_value, mode):
        return Scan(
            scan_id=str(uuid.uuid4()),
            target_type=target_type,
            target_value=target_value,
            mode=mode,
            status="created",
            created_at=datetime.utcnow()
        )
