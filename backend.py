import os, re, subprocess, time
from urllib.parse import quote
import requests

# The ONE rule for what a valid username / email looks like (used by the app too)
USERNAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,39}")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,185}\.[A-Za-z]{2,24}")

def valid_username(u):
    return bool(USERNAME_RE.fullmatch(u or ""))

def valid_email(e):
    return bool(EMAIL_RE.fullmatch(e or "")) and len(e) <= 254

# Popular sites for FAST scan (names as Sherlock spells them)
FAST_SITES = ["GitHub", "GitLab", "Instagram", "YouTube", "TikTok", "Reddit", "Pinterest",
              "Twitch", "Spotify", "SoundCloud", "Medium", "Telegram", "Snapchat", "Quora",
              "Vimeo", "Flickr", "Patreon", "Linktree", "Duolingo", "Roblox", "Chess",
              "HackerRank", "LeetCode", "Kaggle", "DockerHub"]

# 1) Username check - runs the real Sherlock tool (Ubuntu)
def check_username(username, sites=None):
    """Runs Sherlock and returns a list of possible public profiles.
    sites=None -> DEEP scan (all 400+ sites); sites=list -> only those sites (FAST scan)."""
    if not valid_username(username):               # checked again here (defence in depth)
        raise ValueError("invalid username")
    cmd = ["sherlock", "--print-found", "--timeout", "5", "--no-color"]
    for s in sites or []:
        cmd += ["--site", s]                       # limit the scan to these sites
    cmd += ["--", username]                        # "--" = everything after is a username, never an option
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return []                                  # tool too slow or missing -> no crash
    results = []
    for line in out.stdout.splitlines():
        line = line.strip()
        if line.startswith("[+]"):                 # a found site
            body = line[3:].strip()                # remove "[+]"
            site, _, url = body.partition(":")     # "7Cups: https://..." -> "7Cups", "https://..."
            results.append({"site": site.strip()[:60], "url": url.strip()[:300], "found": True})
    return results

# 2) Email leak check - Have I Been Pwned API
#    The key is read from an environment variable, NEVER written in the code (so it can't leak on GitHub)
def check_email_breach(email):
    key = os.environ.get("HIBP_API_KEY")
    if not key or not valid_email(email):
        return {"breached": None, "breach_count": 0, "names": [], "error": "not available"}
    url = "https://haveibeenpwned.com/api/v3/breachedaccount/" + quote(email, safe="")
    headers = {"hibp-api-key": key, "user-agent": "OSINT360-StudentProject"}
    try:
        r = requests.get(url, headers=headers, timeout=10)
    except requests.RequestException:
        return {"breached": None, "breach_count": 0, "names": [], "error": "network"}
    if r.status_code == 404:
        return {"breached": False, "breach_count": 0, "names": []}
    if r.status_code == 200:
        names = [str(b.get("Name", ""))[:60] for b in r.json()]
        return {"breached": True, "breach_count": len(names), "names": names}
    return {"breached": None, "breach_count": 0, "names": [], "error": r.status_code}

# 3) Password audit - only on fictional test hashes you generated yourself
def audit_password_hash(hash_file_path):
    path = os.path.abspath(hash_file_path)          # absolute path starts with "/", never read as an option
    if not os.path.isfile(path):
        return {"cracked": None, "time_seconds": 0, "error": "file not found"}
    start = time.time()
    try:
        subprocess.run(["john", path], capture_output=True, text=True, timeout=120)
        show = subprocess.run(["john", "--show", path], capture_output=True, text=True, timeout=30)
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return {"cracked": None, "time_seconds": 0, "error": "tool unavailable"}
    cracked = "0 password hashes cracked" not in show.stdout and ":" in show.stdout
    return {"cracked": cracked, "time_seconds": round(time.time() - start, 1)}   # never the password

# 4) Risk score - combines the three results
def assess_risk(osint, breach, password):
    score, reasons = 0, []
    if len(osint) > 3:
        score += 1; reasons.append("Many public profiles found")
    if breach.get("breached"):
        score += 2; reasons.append("Email found in a leak")
    if password.get("cracked"):
        score += 3; reasons.append("Test password was weak")
    level = "High" if score >= 4 else "Moderate" if score >= 2 else "Low"
    return {"level": level, "score": score, "reasons": reasons}
