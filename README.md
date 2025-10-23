
# GitHub Activity Tracker

A simple Python program that uses **GitHub’s public REST API** to analyze how active a user is across public repositories.

It lists:

- Each repository the user recently contributed to
- The top 3 most common event types (e.g. PushEvent, PullRequestEvent, IssueCommentEvent)
- Whether the repository is owned by the user

If the user has no public activity in the last 30 days (as per GitHub API limits), the script clearly reports:

> “No recent public events found (last 30 days).”

---

## 🧩 Project Setup

```bash
git clone <your_repo_url>
cd github-activity-tracker
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
requirements.txt
Contains minimal dependencies:

nginx
Copy code
requests
🚀 Running the Script
bash
Copy code
python src/main.py
Enter a GitHub username when prompted (e.g., torvalds, antfu, JakeWharton).

Example output:

pgsql
Copy code
📦 torvalds/linux
   Owned by user: ✅
   Events in this repo: 84
   Top event types: PushEvent
🧪 Running Tests
Tests are included in tests/test_main.py.

Run them with:

bash
Copy code
python -m unittest tests/test_main.py -v
These tests make three live API calls (safe and light).
If all passes, you’ll see:

nginx
Copy code
OK
⚙️ Notes
No API key required (public data only).

Optional: Set GITHUB_TOKEN to increase rate limits.

Each API call respects GitHub’s 60-requests/hour unauthenticated limit.

Users with no recent public activity will simply show a “No recent public events found” message.
```
