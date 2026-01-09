from typing import NamedTuple
from datetime import datetime
from typing import Optional

class PullRequest(NamedTuple):
    number: int
    title: str
    url: str
    author: str
    createdAt: datetime
    state: str
    mergedAt: Optional[datetime] = None
    closedAt: Optional[datetime] = None
