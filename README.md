# DocAI Batch Extractor

DocAI Batch Extractor processes research manuscript `.docx` files and extracts:

- authors
- corresponding authors
- affiliations
- institutions
- countries
- table citations
- conflict of interest statements

It supports two usage modes:

- FastAPI UI mode for browser-based folder processing
- Windows CMD batch mode using `python -> docker run -> batch script inside container`

## Open In Colab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1zMUX1ocmyd0tDtMDe3gCEMDFqQyauHuc?usp=sharing)

Open the notebook in Colab and save a copy to your own Drive before running it.

## Architecture

```text
+------------------------+         +---------------------------+
| Windows User / CMD /   |         | Browser UI               |
| run_batch.py           |         | FastAPI + HTML template  |
+-----------+------------+         +------------+--------------+
            |                                   |
            | docker run                        | POST /process-folder
            v                                   v
+---------------------------------------------------------------+
| Docker Container                                               |
|                                                               |
|  src.services.batch_runner                                     |
|          |                                                    |
|          v                                                    |
|  src.services.pipeline.run_batch                               |
|          |                                                    |
|          v                                                    |
|  src.services.extractor                                        |
|      |            |             |                             |
|      |            |             +--> regex table citations    |
|      |            +----------------> regex COI extraction     |
|      +----------------------------> LLM author metadata       |
|                                       via Groq                |
|                                                               |
|  outputs -> manuscripts.json / manuscripts.csv                |
+---------------------------------------------------------------+
            ^
            |
            +-- mounted Windows input/output folders
```

## Project Structure

```text
DOCAI/
|-- src/
|   |-- api/routes.py
|   |-- main.py
|   |-- services/
|   |   |-- batch_runner.py
|   |   |-- extractor.py
|   |   |-- llm_service.py
|   |   |-- pipeline.py
|   |-- utils/
|       |-- save_data_to_file.py
|       |-- segment_text.py
|-- frontend/
|   |-- template/
|       |-- index.html
|-- Dockerfile
|-- docker-compose.yml
|-- requirements.txt
|-- run_batch.py
|-- .env
```

## Requirements

- Python 3.10+
- Docker Desktop
- A valid Groq API key

Pinned Python dependencies are listed in [requirements.txt](/C:/Users/salpa360/OneDrive/Desktop/DOCAI/requirements.txt).

## Groq API Key Setup

Create a `.env` file in the project root:

```env
GROQ_API_KEY=gsk_your_real_key_here
```


## Build Docker Image

From the project root:

```powershell
docker build -t docai-batch .
```

You only need to rebuild when code or dependencies change.

## Run From CMD Using Docker

This is the easiest way to process any Windows folder path.

First run with build:

```powershell
python run_batch.py "C:\Users\salpa360\OneDrive\Documents\manuscripts" "C:\Users\salpa360\OneDrive\Documents\docai-output" --build
```

Next runs:

```powershell
python run_batch.py "C:\Users\salpa360\OneDrive\Documents\manuscripts" "C:\Users\salpa360\OneDrive\Documents\docai-output"
```

What this does:

1. validates your Windows input folder
2. creates the output folder if missing
3. mounts both folders into Docker
4. runs the batch extractor inside the container
5. writes `manuscripts.json` and `manuscripts.csv` back to your Windows output folder

## Run FastAPI UI Locally

Install dependencies:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Start the app:

```powershell
uvicorn src.main:app --host 127.0.0.1 --port 8000 --reload
```

Open:

[http://127.0.0.1:8000](http://127.0.0.1:8000)

In local UI mode, you can enter normal Windows paths like:

```text
Input Folder:  C:\Users\salpa360\OneDrive\Documents\manuscripts
Output Folder: C:\Users\salpa360\OneDrive\Documents\docai-output
```

## Run FastAPI UI In Docker

Start in background:

```powershell
docker compose up --build -d
```

Open:

[http://localhost:8000](http://localhost:8000)

Important:

- In Docker UI mode, the app only sees mounted container paths
- Do not enter raw Windows paths in the UI unless those folders are mounted into the container

Current example mounts in [docker-compose.yml](/C:/Users/salpa360/OneDrive/Desktop/DOCAI/docker-compose.yml):

- host `C:/Users/salpa360/Documents/manuscripts` -> container `/data/input`
- host `C:/Users/salpa360/Documents/docai-output` -> container `/data/output`

So in the Docker UI, enter:

```text
Folder Path:   /data/input
Output Folder: /data/output
```

## Output Files

Each batch run writes:

- `manuscripts.json`
- `manuscripts.csv`

These are written to the output folder you choose.


## Summary

This project demonstrates:

- document ingestion from `.docx`
- hybrid extraction using regex + LLM
- structured JSON/CSV export
- FastAPI-based UI/API
- Dockerized processing
- Windows-friendly batch execution through Python calling Docker
