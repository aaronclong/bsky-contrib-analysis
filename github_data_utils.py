from typing import Tuple
from dtos import PullRequest

def map_node_to_pr_dto(pr_node: dict) -> PullRequest:
    author = pr_node['author']
    handle = author.get('login') if author is not None else None
    return PullRequest(
        number=pr_node['number'],
        # number=pr_node.get('number'), # till refetch
        title=pr_node['title'],
        url=pr_node['url'],
        author=handle,
        createdAt=pr_node['createdAt'],
        mergedAt=pr_node.get('mergedAt'),
        closedAt=pr_node.get('closedAt'),
        state=pr_node['state']
    )

def _get_data_pr(result: dict) -> dict:
    data = result['data']
    repo = data['repository']
    return repo['pullRequests']

def has_another_page(result: dict) -> Tuple[bool, str]:
    # data = result['data']
    # repo = data['repository']
    # prs = repo['pullRequests']
    # page = prs['pageInfo']
    prs = _get_data_pr(result)
    page = prs['pageInfo']
    has_next_page = page['hasNextPage']
    end_cursor = page['endCursor']
    return has_next_page, end_cursor

def get_data_nodes(result: dict) -> list[dict]:
    prs = _get_data_pr(result)
    return prs['nodes']

def metadata_extractor(data: dict):
    # x-ratelimit-limit"5000"
    # x-ratelimit-remaining"4999"
    # x-ratelimit-reset"1767966987"
    # x-ratelimit-used"1"
    return {
        "limit": data.get('x-ratelimit-limit'),
        "remaining": data.get('x-ratelimit-remaining'),
        "reset": data.get('x-ratelimit-reset'),
        "used": data.get('x-ratelimit-used')
    }
