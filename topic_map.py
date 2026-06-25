"""Topic name normalization for LeetCode tags."""

TOPIC_MAP: dict[str, str] = {
    "array": "array",
    "string": "string",
    "linked list": "linked-list",
    "tree": "tree",
    "binary tree": "binary-tree",
    "graph": "graph",
    "dp": "dynamic-programming",
    "dynamic programming": "dynamic-programming",
    "hash table": "hash-table",
    "hashmap": "hash-table",
    "stack": "stack",
    "queue": "queue",
    "heap": "heap-priority-queue",
    "binary search": "binary-search",
    "sorting": "sorting",
    "math": "math",
    "recursion": "recursion",
    "backtracking": "backtracking",
    "greedy": "greedy",
    "bit manipulation": "bit-manipulation",
    "sliding window": "sliding-window",
    "two pointers": "two-pointers",
    "trie": "trie",
    "matrix": "matrix",
    "dfs": "depth-first-search",
    "bfs": "breadth-first-search",
}


def topic_to_slug(topic: str) -> str:
    """Convert a user-friendly topic string to a LeetCode tag slug."""

    normalized = " ".join(topic.lower().split())
    return TOPIC_MAP.get(normalized, normalized.replace(" ", "-"))


def supported_topics() -> list[str]:
    """Return supported user-friendly topic strings."""

    return sorted(TOPIC_MAP)
