#!/usr/bin/env python3
"""
Final deploy — pushes the full fighter app with Coach tab to GitHub.
Run once. After this, Netlify auto-deploys on every GitHub push.

Usage: python3 deploy_to_github.py
"""
import urllib.request, urllib.error, json, base64, os

TOKEN = "PASTE_YOUR_NEW_GITHUB_TOKEN_HERE"
OWNER = "fregam"
REPO  = "fighter-app"

def gh(method, path, body=None):
    url = f"https://api.github.com{path}"
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"token {TOKEN}",
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
        "User-Agent": "fighter-deploy",
    })
    try:
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise Exception(f"GitHub {e.code}: {e.read().decode()}")

def push_file(path, content, message):
    b64 = base64.b64encode(content if isinstance(content, bytes) else content.encode()).decode()
    sha = None
    try:
        existing = gh("GET", f"/repos/{OWNER}/{REPO}/contents/{path}")
        sha = existing.get("sha")
    except: pass
    body = {"message": message, "content": b64}
    if sha: body["sha"] = sha
    gh("PUT", f"/repos/{OWNER}/{REPO}/contents/{path}", body)
    print(f"  ✓ {path}")

script_dir = os.path.dirname(os.path.abspath(__file__))
index_path = os.path.join(script_dir, "index.html")
with open(index_path, "r") as f:
    INDEX_HTML = f.read()

MANIFEST = '''{
  "name": "Fighter Training System",
  "short_name": "FIGHTER",
  "start_url": "./index.html",
  "display": "standalone",
  "background_color": "#0a0a0a",
  "theme_color": "#e63222",
  "orientation": "portrait",
  "icons": [
    {"src":"icon-192.png","sizes":"192x192","type":"image/png","purpose":"any maskable"},
    {"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"any maskable"}
  ]
}'''

SW = """const CACHE='fighter-v3';const ASSETS=['./index.html','./manifest.json'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)));self.skipWaiting();});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k!==CACHE).map(k=>caches.delete(k)))));self.clients.claim();});
self.addEventListener('fetch',e=>{e.respondWith(caches.match(e.request).then(cached=>cached||fetch(e.request).catch(()=>caches.match('./index.html'))));});"""

NETLIFY = """[build]
  publish = "."
[[headers]]
  for = "/*"
  [headers.values]
    Cache-Control = "public, max-age=0, must-revalidate"
[[headers]]
  for = "/sw.js"
  [headers.values]
    Cache-Control = "no-cache"
"""

print(f"\n🚀 Pushing to github.com/{OWNER}/{REPO}...\n")
push_file("index.html",    INDEX_HTML, "Add Coach chat tab with Claude AI + Supabase live edits")
push_file("manifest.json", MANIFEST,   "PWA manifest")
push_file("sw.js",         SW,         "Service worker v3")
push_file("netlify.toml",  NETLIFY,    "Netlify config")

print("""
✅ Done! 

IMPORTANT — one thing left:
In index.html, find this line:
  const ANTHROPIC_KEY = 'PASTE_YOUR_ANTHROPIC_API_KEY_HERE';

Get your Anthropic API key at console.anthropic.com → API Keys.
Replace that placeholder, save, and run this script once more.

Then connect Netlify to GitHub if you haven't yet:
  app.netlify.com → Add new site → Import from GitHub → fighter-app
  Publish directory: .  (just a dot)
  
From then on: Netlify auto-deploys every push. 
The Coach tab talks directly to Claude with your full training context.
""")
