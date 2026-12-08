"""Write my pull requests to other people's projects into README.md.

Runs daily from .github/workflows/update-readme.yml. Needs the gh CLI.
Shows merged and open PRs (closed-unmerged ones are skipped) between the
<!-- PRS:START --> and <!-- PRS:END --> markers.
"""
import html
import json
import re
import subprocess

USER = "mehmetalikaner"
SKIP_OWNERS = {USER.lower(), "vefkhq"}
SHOW = 10

QUERY = """
query($q: String!) {
  search(query: $q, type: ISSUE, first: 100) {
    nodes { ... on PullRequest {
      title url number merged state createdAt
      repository { nameWithOwner owner { login } }
    } }
  }
}
"""


def fetch():
    out = subprocess.run(
        ["gh", "api", "graphql", "-f", f"query={QUERY}",
         "-f", f"q=is:pr author:{USER} sort:created-desc"],
        check=True, capture_output=True, text=True,
    ).stdout
    nodes = json.loads(out)["data"]["search"]["nodes"]
    return [p for p in nodes
            if p and p["repository"]["owner"]["login"].lower() not in SKIP_OWNERS
            and (p["merged"] or p["state"] == "OPEN")]


def render(prs):
    merged = [p for p in prs if p["merged"]]
    opened = [p for p in prs if not p["merged"]]
    lines = [f"<samp>{len(merged)} merged · {len(opened)} in review</samp><br>"]
    for p in (merged + opened)[:SHOW]:
        tag = "merged&nbsp;&nbsp;&nbsp;" if p["merged"] else "review&nbsp;&nbsp;&nbsp;"
        repo = p["repository"]["nameWithOwner"]
        title = html.escape(p["title"])
        lines.append(f'<samp>{tag}<a href="{p["url"]}">{repo}#{p["number"]}</a>&nbsp;{title}</samp><br>')
    return "\n".join(lines)


def main():
    prs = fetch()
    if not prs:
        print("No PRs yet; README left as is.")
        return
    readme = open("README.md", encoding="utf-8").read()
    new = re.sub(r"(<!-- PRS:START -->\n).*?(<!-- PRS:END -->)",
                 lambda m: m.group(1) + render(prs) + "\n" + m.group(2), readme, flags=re.S)
    open("README.md", "w", encoding="utf-8").write(new)
    print(render(prs))


if __name__ == "__main__":
    main()
