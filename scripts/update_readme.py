import os, re, sys, requests

USER = "yar3dalemayehu"
headers = {
    "Authorization": f"Bearer {os.environ['GH_TOKEN']}",
    "Accept": "application/vnd.github+json",
}

# Optional: topic -> pretty label. Unknown topics are title-cased,
# so you never have to touch this for a new project to appear.
STACK = {
    "nextjs": "Next.js", "typescript": "TypeScript", "nextauth": "NextAuth",
    "supabase": "Supabase", "vue": "Vue 3", "vite": "Vite", "react": "React",
    "python": "Python", "fastapi": "FastAPI", "nodejs": "Node.js",
    "sqlite": "SQLite", "javascript": "JavaScript", "tailwindcss": "Tailwind CSS",
    "html": "HTML", "css": "CSS", "vercel": "Vercel",
}
NAMES = {
    "taste-matchup": "Runout",
}
ACRONYMS = {"gpa": "GPA", "uat": "UAT", "aau": "AAU"}

# Topics that are labels for this script, not part of the stack
RESERVED = {"portfolio", "hide"}
SKIP_NAMES = {USER, f"{USER}.github.io"}

resp = requests.get(
    f"https://api.github.com/users/{USER}/repos?per_page=100&sort=created",
    headers=headers, timeout=30,
)
resp.raise_for_status()
repos = resp.json()

def wanted(r):
    topics = r.get("topics", [])
    return (
        not r["fork"]
        and not r["archived"]
        and r["name"] not in SKIP_NAMES
        and "hide" not in topics
        and (r["homepage"] or "portfolio" in topics)
    )

featured = [r for r in repos if wanted(r)]
if not featured:
    print("No matching repos; leaving README untouched.")
    sys.exit(0)

def esc(s):
    return (s or "").replace("|", "\\|").replace("\n", " ")

def pretty(name):
    if name in NAMES:
        return NAMES[name]
    words = name.replace("_", "-").split("-")
    return " ".join(ACRONYMS.get(w.lower(), w.title()) for w in words)

rows = ["| Project | What it does | Stack | Status |", "| --- | --- | --- | --- |"]
for r in featured:
    link = r["homepage"] or r["html_url"]
    topics = [t for t in r.get("topics", []) if t not in RESERVED]
    stack = ", ".join(STACK.get(t, t.title()) for t in topics) or r["language"] or "Web app"
    status = "Live" if r["homepage"] else "In progress"
    rows.append(
        f"| **[{pretty(r['name'])}]({link})** | {esc(r['description'])} | {stack} | {status} |"
    )

block = "<!-- PROJECTS:START -->\n" + "\n".join(rows) + "\n<!-- PROJECTS:END -->"
text = open("README.md", encoding="utf-8").read()
text = re.sub(r"<!-- PROJECTS:START -->.*?<!-- PROJECTS:END -->", lambda m: block, text, flags=re.S)
open("README.md", "w", encoding="utf-8").write(text)
