import os, re, sys, requests

USER = "yar3dalemayehu"
TAG = "portfolio"
headers = {
    "Authorization": f"Bearer {os.environ['GH_TOKEN']}",
    "Accept": "application/vnd.github+json",
}

# Repo name -> display name. Adjust to your real repo names;
# anything missing falls back to a prettified repo name.
NAMES = {
    "taste-matchup": "Runout",
    "free-aau-uat-simulator": "AAU UAT Simulator",
    "jj-gpa-calculator": "GPA Calculator",
    "amharic-charades": "Amharic Charades",
    "cutline-bg": "Cutline",
}

# Repo topic -> pretty stack label
STACK = {
    "nextjs": "Next.js", "typescript": "TypeScript", "nextauth": "NextAuth",
    "supabase": "Supabase", "vue": "Vue 3", "vite": "Vite", "react": "React",
    "python": "Python", "fastapi": "FastAPI", "nodejs": "Node.js",
    "sqlite": "SQLite", "javascript": "JavaScript",
}

repos = requests.get(
    f"https://api.github.com/users/{USER}/repos?per_page=100&sort=created",
    headers=headers, timeout=30,
).json()

featured = [r for r in repos if TAG in r.get("topics", []) and not r["fork"]]
if not featured:
    print("No repos tagged with 'portfolio'; leaving README untouched.")
    sys.exit(0)

def esc(s):
    return (s or "").replace("|", "\\|").replace("\n", " ")

rows = ["| Project | What it does | Stack | Status |", "| --- | --- | --- | --- |"]
for r in featured:
    name = NAMES.get(r["name"], r["name"].replace("-", " ").title())
    link = r["homepage"] or r["html_url"]
    topics = [t for t in r["topics"] if t != TAG]
    stack = ", ".join(STACK.get(t, t.title()) for t in topics) or "Web app"
    status = "Live" if r["homepage"] else "In progress"
    rows.append(f"| **[{name}]({link})** | {esc(r['description'])} | {stack} | {status} |")

block = "<!-- PROJECTS:START -->\n" + "\n".join(rows) + "\n<!-- PROJECTS:END -->"
text = open("README.md", encoding="utf-8").read()
text = re.sub(r"<!-- PROJECTS:START -->.*?<!-- PROJECTS:END -->", lambda m: block, text, flags=re.S)
open("README.md", "w", encoding="utf-8").write(text)
