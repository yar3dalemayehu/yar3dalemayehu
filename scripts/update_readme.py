import os, re, requests

USER = "yar3dalemayehu"
headers = {"Authorization": f"Bearer {os.environ['GH_TOKEN']}"}

repos = requests.get(
    f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed",
    headers=headers,
).json()

# Only repos you've tagged with the "portfolio" topic
featured = [r for r in repos if "portfolio" in r.get("topics", []) and not r["fork"]]

lines = []
for r in featured:
    live = f" · [Live]({r['homepage']})" if r["homepage"] else ""
    desc = r["description"] or ""
    lines.append(f"- **[{r['name']}]({r['html_url']})**{live}: {desc}")

block = "<!-- PROJECTS:START -->\n" + "\n".join(lines) + "\n<!-- PROJECTS:END -->"
text = open("README.md", encoding="utf-8").read()
text = re.sub(r"<!-- PROJECTS:START -->.*?<!-- PROJECTS:END -->", block, text, flags=re.S)
open("README.md", "w", encoding="utf-8").write(text)
