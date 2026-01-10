from typing import NamedTuple
from datetime import datetime
from typing import Optional

class PullRequest(NamedTuple):
    number: str
    title: str
    url: str
    createdAt: datetime
    state: str
    author: Optional[str]
    mergedAt: Optional[datetime] = None
    closedAt: Optional[datetime] = None

class Contributors(NamedTuple):
    handle: str
    contributions: int