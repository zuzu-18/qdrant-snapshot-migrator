# Qdrant Snapshot Migrator

A production-ready Python tool for migrating Qdrant collections using snapshots.

Supports:
- Snapshot creation
- Snapshot download
- Snapshot upload
- Collection verification
- Cleanup
- Retry handling
- Logging
- Progress tracking

---

# Features

✅ Qdrant snapshot migration  
✅ Secure `.env` configuration  
✅ Automatic retries  
✅ Download progress tracking  
✅ Upload verification  
✅ Logging support  
✅ Snapshot cleanup  
✅ Production-ready structure  

---

# Repository Structure

```bash
.
├── migrate.py
├── requirements.txt
├── .env.example
├── .gitignore
├── snapshots/
└── logs/
```

---

# Installation

## Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/qdrant-snapshot-migrator.git

cd qdrant-snapshot-migrator
```

---

# Create Virtual Environment

```bash
python3 -m venv venv
```

Activate:

## Linux/macOS

```bash
source venv/bin/activate
```

## Windows

```bash
venv\Scripts\activate
```

---

# Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Configure Environment Variables

Copy:

```bash
cp .env.example .env
```

Update:

```env
SOURCE_URL=
SOURCE_API_KEY=

TARGET_URL=
TARGET_API_KEY=
```

---

# Configure Collections

Edit:

```python
COLLECTIONS = [
    "collection_name"
]
```

---

# Run Migration

```bash
python3 migrate.py
```

---

# Logs

Logs stored in:

```bash
logs/migration.log
```

---

# Snapshots

Downloaded snapshots stored in:

```bash
snapshots/
```

---

# Security Notes

⚠️ Never commit:
- `.env`
- API keys
- snapshots
- logs

---

# Example Workflow

1. Create snapshot
2. Download snapshot
3. Upload snapshot
4. Verify collection
5. Cleanup source snapshot

---

# Recommended Use Cases

- Qdrant migration
- Backup migration
- Cluster migration
- Environment cloning
- Disaster recovery

---

# Future Improvements

- Parallel uploads
- Progress bars
- Docker support
- Kubernetes CronJob
- Slack alerts
- Telegram alerts
- Snapshot compression
- Resume failed migrations

---

# License

MIT License

---

# Author

Pradeep G
