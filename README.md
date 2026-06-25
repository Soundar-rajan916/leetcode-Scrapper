# LeetCode Question Fetcher API

A small stateless FastAPI service that fetches a random free LeetCode coding question by topic and difficulty. It returns the prompt, public sample test cases, constraints, tags, and starter code.

## Install

```bash
pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload
```

If your network injects a proxy certificate, point requests at that CA bundle:

```bash
set LEETCODE_CA_BUNDLE=C:\path\to\company-root-ca.pem
uvicorn main:app --reload
```

Last resort for local testing only:

```bash
set LEETCODE_SSL_VERIFY=false
uvicorn main:app --reload
```

## Endpoints

### Health

```bash
curl http://127.0.0.1:8000/health
```

### Topics

```bash
curl http://127.0.0.1:8000/topics
```

### Question

```bash
curl "http://127.0.0.1:8000/question?topic=array&difficulty=Easy&lang=python3"
```

Example response:

```json
{
  "id": "1",
  "title": "Two Sum",
  "slug": "two-sum",
  "difficulty": "Easy",
  "url": "https://leetcode.com/problems/two-sum/",
  "tags": ["Array", "Hash Table"],
  "problem": "Given an array of integers nums and an integer target...",
  "test_cases": [
    {
      "input": { "nums": "[2,7,11,15]", "target": "9" },
      "output": "[0,1]"
    }
  ],
  "code_stub": "class Solution:\n    def twoSum(self, nums, target):\n        "
}
```

## Supported Topics

- array
- backtracking
- bfs
- binary search
- binary tree
- bit manipulation
- dfs
- dp
- dynamic programming
- graph
- greedy
- hash table
- hashmap
- heap
- linked list
- math
- matrix
- queue
- recursion
- sliding window
- sorting
- stack
- string
- tree
- trie
- two pointers

Unknown topics are converted to LeetCode slug format with `topic.lower().replace(" ", "-")`.

## Notes

Only sample test cases are available. Hidden test cases are private to LeetCode.

This uses LeetCode's unofficial GraphQL API and may break if LeetCode changes it.

If requests fail with `CERTIFICATE_VERIFY_FAILED`, your machine or network is likely intercepting HTTPS traffic. Prefer `LEETCODE_CA_BUNDLE` over disabling verification.
