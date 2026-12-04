import subprocess, time, requests

# 1) Username check - runs the real Sherlock tool (Ubuntu)
def check_username(username):
    """Runs Sherlock and returns a list of possible public profiles."""
    results = []
    cmd = ["sherlock", username, "--print-found", "--timeout", "5", "--no-color"]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    for line in out.stdout.splitlines():
        line = line.strip()
        if line.startswith("[+]"):                 # a found site
            body = line[3:].strip()                # remove "[+]"
            site, _, url = body.partition(":")     # "7Cups: https://..." -> "7Cups", "https://..."
            results.append({"site": site.strip(), "url": url.strip(), "found": True})
    return results

# 2) Email leak check - Have I Been Pwned API (needs an API key)
def check_email_breach(email):
    key = "PUT_YOUR_KEY_HERE"
    url = "https://haveibeenpwned.com/api/v3/breachedaccount/" + email
    headers = {"hibp-api-key": key, "user-agent": "OSINT360-StudentProject"}
    r = requests.get(url, headers=headers)
    if r.status_code == 404:
        return {"breached": False, "breach_count": 0, "names": []}
    if r.status_code == 200:
        names = [b["Name"] for b in r.json()]
        return {"breached": True, "breach_count": len(names), "names": names}
    return {"breached": None, "breach_count": 0, "names": [], "error": r.status_code}

# 3) Password audit - only on fictional test hashes you generated yourself
def audit_password_hash(hash_file_path):
    start = time.time()
    subprocess.run(["john", hash_file_path], capture_output=True, text=True)
    show = subprocess.run(["john", "--show", hash_file_path], capture_output=True, text=True)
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
