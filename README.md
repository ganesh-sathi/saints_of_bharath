# Saints of Bharath

Saints of Bharath is a Streamlit app for exploring Indian saints and devotional compositions. It provides a sleek chat-style search experience backed by a local SQLite database seeded from the included JSON dataset.

## Project contents

- `main.py` - Streamlit chat-style UI.
- `services.py` - application-level catalog and composition search logic.
- `db.py` - SQLite persistence and JSON catalog seeding.
- `saints_of_bharath/data/saints.json` - composition records with fields such as saint name, composition title, type, raga, and excerpt.
- `pyproject.toml` and `uv.lock` - Python project dependencies and their lock file.

The project requires Python 3.13 or newer and includes Streamlit, LangChain, the Google GenAI LangChain integration, and `python-dotenv`.

## Run locally

Install [uv](https://docs.astral.sh/uv/) and run:

```bash
uv sync --frozen --no-install-project --no-dev
uv run --no-sync streamlit run main.py
```

Streamlit opens at <http://localhost:8501>. Search naturally by saint, composition title, raga, or lyrics. For example, try “compositions of Tulsidas”, “Krishna Nee Begane”, or “compositions in Kapi raga”.

## Deploy with Docker on Ubuntu

Install Docker Engine on the Ubuntu machine, then copy or clone this repository onto it. Create a private environment file on the server (do not commit it) containing your real key:

```dotenv
GEMINI_API_KEY=your_real_google_gemini_api_key
```

From the project directory, build and start the container:

```bash
docker build -t saints-of-bharath .
docker run -d \
  --name saints-of-bharath \
  --restart unless-stopped \
  --env-file .env \
  -p 8501:8501 \
  saints-of-bharath
```

The app listens on port `8501`; open `http://<ubuntu-server-address>:8501` from a machine that can reach the server. Configure the Ubuntu firewall or cloud network rules to allow that port as needed. The `.env` file is excluded from the Docker build context and is supplied at runtime. Restrict its permissions and do not expose it publicly.

To inspect logs or stop the container:

```bash
docker logs -f saints-of-bharath
docker stop saints-of-bharath
```
