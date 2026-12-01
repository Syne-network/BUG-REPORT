"""Create/update configured GitHub labels without deleting unrelated labels."""
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen


def request(method, path, payload=None):
    body = json.dumps(payload).encode() if payload is not None else None
    req = Request(
        f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{path}",
        data=body,
        method=method,
        headers={
            "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urlopen(req, timeout=30) as response:
        return json.load(response)


def main():
    labels = json.loads((Path(__file__).resolve().parents[1] / 'labels.json').read_text())
    for label in labels:
        path = 'labels/' + quote(label['name'], safe='')
        try:
            existing = request('GET', path)
        except HTTPError as error:
            if error.code != 404:
                raise
            request('POST', 'labels', label)
            print(f"Created: {label['name']}")
        else:
            if any(existing.get(key) != label[key] for key in ('color', 'description')):
                request('PATCH', path, label)
                print(f"Updated: {label['name']}")
            else:
                print(f"Unchanged: {label['name']}")


if __name__ == '__main__':
    main()
