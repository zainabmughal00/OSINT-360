from backend import assess_risk
from database import init_db, save_assessment, load_history

# On Windows today we use sample results for the two tools
# (real Sherlock & John the Ripper come on Ubuntu). Risk + save are real.
osint = [{"site": "GitHub", "url": "...", "found": True}]
breach = {"breached": True}
password = {"cracked": True}

risk = assess_risk(osint, breach, password)
print("Risk:", risk)

init_db()
save_assessment("demo_user", "demo@example.com", risk["level"], risk["score"])

print("All saved reports:")
for row in load_history():
    print(row)