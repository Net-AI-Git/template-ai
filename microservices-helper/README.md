### Template AI Microservice API

#### Template Setup — fill these before first run
After cloning, replace every `<FILL_ME>` / `<project-name>` placeholder:
1. `pyproject.toml` → `name` — set the service name.
2. `README.md` clone commands below → replace `<project-name>` with the new repo name.
3. `.env` → fill every `<FILL_ME>` value (copy from the template `.env`, see path at the bottom).
4. `src/conts.py` → `SPLUNK_APP_NAME` — set the Splunk sourcetype for this service.

Internal build infrastructure (artifactory / docker-local-repo / GitLab host) is pre-wired and works as-is inside the org — do not change it.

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
git clone https://gitlab.migdal-group.co.il/ai/<project-name>.git
 
# 2. Move into the cloned repository directory
cd <project-name>
 
# 3. Remove the old remote
git remote remove origin
 
# 4. (Create a new repo in GitLab manually)
 
# 5. Add the new remote
git remote add origin https://gitlab.migdal-group.co.il/ai/*new_repo*.git
 
# 6. Push all branches to the new repo
git push --all origin
 
# 7. Push all tags to the new repo
git push --tags origin
 
# 8. Verify remotes (optional)
git remote -v
```

- Copy the .env file to the root   
Template .env is at:
```
\\naswp-ssd2\shared_folders2\Data Analytics\ai-department\technical\template-repo-dot-env\
```
