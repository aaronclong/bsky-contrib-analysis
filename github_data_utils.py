from github import Github
from typing import Tuple, Iterable

from dtos import PullRequest, Contributors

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

class RepoDataResolver:
    """Simple Wrapper to ease github data fetching"""
    __QUERY = """
    query($owner: String!, $repo: String!, $endCursor: String) {
      repository(owner: $owner, name: $repo) {
        pullRequests(first: 100, after: $endCursor) {
          pageInfo {
            endCursor
            hasNextPage
          }
          nodes {
            number
            title
            url
            author {
              login
            }
            createdAt
            mergedAt
            closedAt
            state
          }
        }
      }
    }
    """
    
    def __init__(self, gh_client: Github):
        self.__gh_client = gh_client

    def stream_pr_data(self, owner: str, repo: str) -> Iterable[PullRequest]:
        has_pages = True
        last_cursor = None
        variables = { "owner": owner, "repo": repo, "endCursor": last_cursor }

        while has_pages:
            headers, data = self.__gh_client.requester.graphql_query(self.__QUERY, variables)
            has_pages, last_cursor = has_another_page(data)
            print(f'Last cursor: ${last_cursor}')
            variables['endCursor'] = last_cursor

            metadata = metadata_extractor(headers)
            limit = metadata.get('limit')
            remaining = metadata.get('remaining')
            print(f'Just ran: ${remaining}/${limit} in quota')
        
            for pr_node in get_data_nodes(data):
                yield map_node_to_pr_dto(pr_node)

    def get_contributors(self, owner: str, repo: str):
        repo = self.__gh_client.get_repo(f"{owner}/{repo}")

        # Get contributors
        return [
            Contributors(handle=c.login, contributions=c.contributions)
            for c in repo.get_contributors()
        ]
            
          
    
    

    
