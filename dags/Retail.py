# VERSION 2
import json
from datetime import datetime, timedelta, timezone

from airflow.decorators import dag, task
from airflow.exceptions import AirflowSkipException

PROJECT = "project-86aaa6f6-ed27-40a2-803"
NOTEBOOK_REGION = "asia-south1"

# task name: notebook name in BigQuery, in run order
NOTEBOOKS = {
    "discard": "Discard",
    "load_to_bronz": "Load to bronz",
    "bronz_to_silver": "Bronz to Silver",
    "silver_to_gold": "Silver to gold",
    "archive": "Archive",
}


@task
def check_upload():
    """Skip the run if there are no new files or an upload is still in progress."""
    from google.cloud import storage

    bucket = storage.Client(project=PROJECT).bucket("demo_airflow_bucket-1")
    times = [f.updated for f in bucket.list_blobs() if "/" not in f.name]
    if not times:
        raise AirflowSkipException("No new files found")
    if datetime.now(timezone.utc) - max(times) < timedelta(minutes=5):
        raise AirflowSkipException("Files were just uploaded, waiting for the next run")
    print("New files found:", len(times))


@task
def run_notebook(title):
    """Read a notebook directly from BigQuery and run its code cells."""
    from google.cloud import dataform_v1beta1 as dataform

    client = dataform.DataformClient()
    parent = f"projects/{PROJECT}/locations/{NOTEBOOK_REGION}"
    repos = list(client.list_repositories(parent=parent))

    # Ignore extra spaces and upper/lower case in notebook names
    found = [r for r in repos
             if " ".join(r.display_name.split()).lower() == title.lower()]
    if len(found) != 1:
        names = [r.display_name for r in repos]
        raise ValueError(f"Expected 1 notebook named '{title}', found {len(found)} in {names}")

    file = client.read_repository_file(
        request={"name": found[0].name, "path": "content.ipynb"})
    notebook = json.loads(file.contents)

    values = {"__name__": "__main__"}
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code":
            exec("".join(cell["source"]), values)


@dag(
    dag_id="retail_pipeline",
    schedule="*/10 * * * *",  # every 10 minutes
    start_date=datetime(2026, 12, 1),
    catchup=False,
    max_active_runs=1,
)
def retail_pipeline():
    step = check_upload()
    for task_name, title in NOTEBOOKS.items():
        task_run = run_notebook.override(task_id=task_name)(title)
        step >> task_run
        step = task_run


retail_pipeline()