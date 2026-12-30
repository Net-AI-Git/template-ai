### Template AI Microservice API

#### Template Setup — fill these before first run
After cloning, replace every `<FILL_ME>` / `<project-name>` placeholder:
1. `pyproject.toml` → `name` — set the service name.
2. `README.md` clone commands below → replace `<project-name>` with the new repo name.
3. `.env` → fill every `<FILL_ME>` value (copy from `.env.example`).
4. `src/conts.py` → `SPLUNK_APP_NAME` — set the Splunk sourcetype for this service.
5. `pyproject.toml` → `url` under `[[tool.poetry.source]]` — set the package index address before the first install.

Internal build infrastructure (docker-local-repo) is pre-wired and works as-is inside the org — do not change it.

#### Local Run
- Copy the .env file to your local repo, this file contains the environment variables.

- On CMD, install poetry with the requirements file, run: 
```bash
pip install -r requirements.txt
```

- On CMD, install the project dependencies, run: 
```bash
poetry install
```

- Run the uvicorn server 
```bash
.venv/Scripts/python -m uvicorn main:app
```


- Verify the API works properly at http://127.0.0.1:8000/api/ping, and there are no errors in the console.


- Clone the template into a new project 
```bash
# 1. Clone the existing repository
git clone https://<FILL_ME>/<project-name>.git
 
# 2. Move into the cloned repository directory
cd <project-name>
 
# 3. Remove the old remote
git remote remove origin
 
# 4. (Create a new repo in GitLab manually)
 
# 5. Add the new remote
git remote add origin https://<FILL_ME>/*new_repo*.git
 
# 6. Push all branches to the new repo
git push --all origin
 
# 7. Push all tags to the new repo
git push --tags origin
 
# 8. Verify remotes (optional)
git remote -v
```

- Copy `.env.example` to `.env` in the root and fill every `<FILL_ME>` value locally.
