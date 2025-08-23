# 🔎 NickChecker
NickChecker is a powerful tool for checking username availability across multiple platforms and social networks.

📖 Overview
NickChecker is a powerful tool for checking username availability across multiple platforms and social networks.
It works asynchronously, supports two modes:

⚡ Basic → Faster, less strict checking.

🔒 Strict → More precise, advanced detection.

The list of platforms and validation rules is fully customizable in sites.json.

⚙️ Installation
🔹 Option 1 — Using uv (recommended)
```
uv sync
```

🔹 Option 2 — Using pip
```
pip install -r requirements.txt
```

▶️ Running

With uv:
```
uv run nickcheker.py
```

With Python (after activating .venv):
```
python nickcheker.py
```

🗂 sites.json Structure
The sites.json file defines the platforms to check.
```
"SITE_NAME": {
  "url": "https://example.com/{}",
  "not_found": ["phrase1", "phrase2"],
  "redirects": ["login", "signup"],
  "min_length": 1000
}
```

Fields:
* url → Profile URL template ({} is replaced with username).
* not_found → Phrases that mean the username does not exist.
* redirects → URLs or patterns meaning invalid profile.
* min_length → Minimum response size (filters fake/empty pages).
