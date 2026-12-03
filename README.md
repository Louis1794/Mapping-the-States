***Starting with***

*Registration and Login*
- Registration in auth.py
- Logout in same

*Blueprints*
- Flask with the run.py starting the run
- Vercel to host (Maybe?)

*Forms*
- Comment submission
- Review submission

*Database stuff*
- MongoDB

*APIs*
- News API Reuters
- MongoDB


Current Structure plan
policy-tracker/
├── run.py
├── config.py
├── requirements.txt
├── .env                  # SECRET_KEY, MONGO_URI, NEWS_API_KEY (gitignored DO NOT FORGET LOL)
├── .gitignore
├── README.md
└── app/
    ├── __init__.py       # create_app(), extensions
    ├── models.py
    ├── services/
    │   ├── __init__.py
    │   └── news_client.py    # requests wrapper + caching
    ├── users/
    │   ├── __init__.py
    │   ├── forms.py
    │   └── routes.py
    ├── policy/
    │   ├── __init__.py
    │   ├── forms.py
    │   └── routes.py
    ├── articles/
    │   ├── __init__.py
    │   ├── forms.py
    │   └── routes.py
    ├── templates/
    │   ├── base.html     # converted from header.ejs / footer stuff
    │   ├── index.html
    │   ├── state.html
    │   ├── users/  (register.html, login.html, profile.html)
    │   └── articles/ (saved.html, edit.html)
    └── static/
        ├── css/style.css     # existing CSS (mostly as-is for the moment...)
        └── js/map.js         # D3 map