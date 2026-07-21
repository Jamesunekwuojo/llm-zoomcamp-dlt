import os
import requests
from dotenv import load_dotenv
import dlt
from dlt.sources.rest_api import rest_api_resources
from minsearch import Index


def load_faq_data():
    docs_url = 'https://datatalks.club/faq/json/courses.json'
    response = requests.get(docs_url)
    courses_raw = response.json()

    documents = []
    url_prefix = 'https://datatalks.club/faq'

    for course in courses_raw:
        course_url = f'{url_prefix}{course["path"]}'
        course_response = requests.get(course_url)
        course_response.raise_for_status()
        course_data = course_response.json()

        documents.extend(course_data)

    return documents


def build_index(documents):
    index = Index(
        text_fields=['question', 'section', 'answer'],
        keyword_fields=['course']
    )
    index.fit(documents)
    return index


@dlt.source(name="logfire")
def logfire_source(
    read_token: str = dlt.secrets.value,
    min_timestamp: str = None,
):
    """
    dlt source to ingest spans/logs (records) and metrics from Pydantic Logfire.
    """
    if not min_timestamp:
        # Default to 30 days ago
        from datetime import datetime, timezone, timedelta
        min_timestamp = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat().replace("+00:00", "Z")

    config = {
        "client": {
            "base_url": "https://logfire-us.pydantic.dev/v2/",
            "auth": {
                "type": "bearer",
                "token": read_token,
            },
            "headers": {
                "Accept": "application/json",
            }
        },
        "resources": [
            {
                "name": "records",
                "endpoint": {
                    "path": "query",
                    "method": "POST",
                    "json": {
                        "sql": "SELECT * FROM records",
                        "min_timestamp": min_timestamp
                    },
                    "data_selector": "data"
                }
            },
            {
                "name": "metrics",
                "endpoint": {
                    "path": "query",
                    "method": "POST",
                    "json": {
                        "sql": "SELECT * FROM metrics",
                        "min_timestamp": min_timestamp
                    },
                    "data_selector": "data"
                }
            }
        ]
    }
    yield from rest_api_resources(config)


def run_logfire_pipeline():
    load_dotenv()
    
    # Load read token from env and set it in dlt secrets
    read_token = os.getenv("LOGFIRE_READ_TOKEN")
    if read_token:
        dlt.secrets["sources.logfire.read_token"] = read_token
    
    # Create the pipeline
    pipeline = dlt.pipeline(
        pipeline_name="logfire_pipeline",
        destination="duckdb",
        dataset_name="agent_traces"
    )
    
    # Run the pipeline
    load_info = pipeline.run(logfire_source())
    print(load_info)


if __name__ == "__main__":
    run_logfire_pipeline()
