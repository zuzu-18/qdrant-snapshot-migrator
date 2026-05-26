#!/usr/bin/env python3

import os
import time
import logging
from pathlib import Path

import requests
from dotenv import load_dotenv

# =========================================================
# LOAD ENV
# =========================================================

load_dotenv()

SOURCE_URL = os.getenv("SOURCE_URL")
SOURCE_API_KEY = os.getenv("SOURCE_API_KEY")

TARGET_URL = os.getenv("TARGET_URL")
TARGET_API_KEY = os.getenv("TARGET_API_KEY")

COLLECTIONS = [
    "kuraray_prod_website_v3_4_2_sandbox",
    "kuraray-beta-implant",
    "kuraray-lab-faq-jan-14",
    "kuraray-chair-content-v2",
    "kuraray-speedster-v1",
    "kuraray-voice-bot",
    "kuraray-voice-bot-v2",
    "kuraray-voice-bot-v3",
]

SNAPSHOT_DIR = Path("snapshots")
LOG_DIR = Path("logs")

SNAPSHOT_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)

REQUEST_TIMEOUT = 600
RETRY_COUNT = 3

# =========================================================
# LOGGING
# =========================================================

logging.basicConfig(
    filename=LOG_DIR / "migration.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

console = logging.StreamHandler()

console.setLevel(logging.INFO)

formatter = logging.Formatter(
    "%(asctime)s [%(levelname)s] %(message)s"
)

console.setFormatter(formatter)

logging.getLogger().addHandler(console)

# =========================================================
# HEADERS
# =========================================================

def src_headers():

    return {
        "api-key": SOURCE_API_KEY
    }

def tgt_headers():

    return {
        "api-key": TARGET_API_KEY
    }

# =========================================================
# HELPERS
# =========================================================

def separator(char="═", width=70):

    print(char * width)

def safe_request(method, url, **kwargs):

    for attempt in range(RETRY_COUNT):

        try:

            response = requests.request(
                method,
                url,
                **kwargs
            )

            response.raise_for_status()

            return response

        except requests.RequestException as e:

            logging.warning(
                f"Request failed ({attempt + 1}/{RETRY_COUNT}) "
                f"for {url}: {e}"
            )

            time.sleep(2)

    raise Exception(
        f"Failed after {RETRY_COUNT} attempts: {url}"
    )

# =========================================================
# CREATE SNAPSHOT
# =========================================================

def create_snapshot(collection):

    logging.info(
        f"[{collection}] Creating snapshot..."
    )

    url = (
        f"{SOURCE_URL}/collections/"
        f"{collection}/snapshots"
    )

    response = safe_request(
        "POST",
        url,
        headers=src_headers(),
        timeout=120
    )

    data = response.json()

    snapshot_name = data["result"]["name"]

    logging.info(
        f"[{collection}] Snapshot created: "
        f"{snapshot_name}"
    )

    return snapshot_name

# =========================================================
# DOWNLOAD SNAPSHOT
# =========================================================

def download_snapshot(collection, snapshot_name):

    url = (
        f"{SOURCE_URL}/collections/"
        f"{collection}/snapshots/"
        f"{snapshot_name}"
    )

    local_path = SNAPSHOT_DIR / (
        f"{collection}.snapshot"
    )

    logging.info(
        f"[{collection}] Downloading snapshot..."
    )

    with requests.get(
        url,
        headers=src_headers(),
        stream=True,
        timeout=REQUEST_TIMEOUT
    ) as response:

        response.raise_for_status()

        total = int(
            response.headers.get(
                "content-length",
                0
            )
        )

        downloaded = 0

        with open(local_path, "wb") as f:

            for chunk in response.iter_content(
                chunk_size=1024 * 1024
            ):

                if chunk:

                    f.write(chunk)

                    downloaded += len(chunk)

                    if total:

                        percent = (
                            downloaded / total
                        ) * 100

                        print(
                            f"\r⬇️  "
                            f"{downloaded / (1024*1024):.1f} MB "
                            f"/ "
                            f"{total / (1024*1024):.1f} MB "
                            f"({percent:.0f}%)",
                            end=""
                        )

        print()

    logging.info(
        f"[{collection}] Download complete: "
        f"{local_path}"
    )

    return local_path

# =========================================================
# UPLOAD SNAPSHOT
# =========================================================

def upload_snapshot(collection, local_path):

    logging.info(
        f"[{collection}] Uploading snapshot..."
    )

    url = (
        f"{TARGET_URL}/collections/"
        f"{collection}/snapshots/upload"
    )

    with open(local_path, "rb") as f:

        response = safe_request(
            "POST",
            url,
            headers=tgt_headers(),
            files={
                "snapshot": (
                    local_path.name,
                    f,
                    "application/octet-stream"
                )
            },
            timeout=REQUEST_TIMEOUT
        )

    logging.info(
        f"[{collection}] Upload successful"
    )

    return response.json()

# =========================================================
# VERIFY COLLECTION
# =========================================================

def verify_collection(collection):

    url = (
        f"{TARGET_URL}/collections/"
        f"{collection}"
    )

    response = safe_request(
        "GET",
        url,
        headers=tgt_headers(),
        timeout=60
    )

    data = response.json()

    result = data.get("result", {})

    points = result.get(
        "points_count",
        "?"
    )

    status = result.get(
        "status",
        "unknown"
    )

    logging.info(
        f"[{collection}] "
        f"Status={status}, "
        f"Points={points}"
    )

# =========================================================
# DELETE SOURCE SNAPSHOT
# =========================================================

def cleanup_snapshot(collection, snapshot_name):

    url = (
        f"{SOURCE_URL}/collections/"
        f"{collection}/snapshots/"
        f"{snapshot_name}"
    )

    try:

        safe_request(
            "DELETE",
            url,
            headers=src_headers(),
            timeout=60
        )

        logging.info(
            f"[{collection}] "
            f"Source snapshot deleted"
        )

    except Exception as e:

        logging.warning(
            f"[{collection}] "
            f"Cleanup failed: {e}"
        )

# =========================================================
# MAIN
# =========================================================

def main():

    separator()

    print(
        "Qdrant Snapshot Migration Tool"
    )

    separator()

    results = []

    for index, collection in enumerate(
        COLLECTIONS,
        start=1
    ):

        print(
            f"\n[{index}/{len(COLLECTIONS)}] "
            f"{collection}"
        )

        separator("─")

        try:

            snapshot_name = create_snapshot(
                collection
            )

            local_path = download_snapshot(
                collection,
                snapshot_name
            )

            upload_snapshot(
                collection,
                local_path
            )

            verify_collection(
                collection
            )

            cleanup_snapshot(
                collection,
                snapshot_name
            )

            results.append(
                (collection, "SUCCESS")
            )

        except Exception as e:

            logging.error(
                f"[{collection}] Failed: {e}"
            )

            results.append(
                (collection, f"FAILED: {e}")
            )

    separator()

    print("Migration Summary")

    separator()

    for collection, status in results:

        print(
            f"{status:<20} {collection}"
        )

    separator()

# =========================================================

if __name__ == "__main__":

    main()
