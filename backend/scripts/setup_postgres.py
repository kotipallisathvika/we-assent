"""PostgreSQL Database Setup & Connectivity Verification Script for We Assent.

Usage:
    python backend/scripts/setup_postgres.py
    python backend/scripts/setup_postgres.py --password your_password
    python backend/scripts/setup_postgres.py --url postgresql://postgres:password@localhost:5432/we_assent_db
"""

import argparse
import os
from pathlib import Path
import subprocess
import sys

# Windows UTF-8 console output safe configuration
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


def ensure_venv():
    """Automatically re-executes using the project .venv if available."""
    root = Path(__file__).resolve().parent.parent.parent
    venv_python = (
        root / ".venv" / "Scripts" / "python.exe"
        if sys.platform == "win32"
        else root / ".venv" / "bin" / "python"
    )
    if venv_python.exists():
        try:
            if Path(sys.executable).resolve() != venv_python.resolve():
                ret = subprocess.run([str(venv_python)] + sys.argv, check=False)
                sys.exit(ret.returncode)
        except KeyboardInterrupt:
            sys.exit(0)


ensure_venv()

# Ensure project root is in sys.path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from urllib.parse import urlparse

from backend.config import DATABASE_URL
from backend.db.database import (
    Base,
    create_engine,
    get_normalized_database_url,
    init_db,
    is_db_connected,
)
from backend.db.models import DocumentRecord


def setup_database(db_url: str):
    """Verifies PostgreSQL connectivity, creates database if missing, and initializes tables."""
    print("\n" + "=" * 70)
    print("  [We Assent] PostgreSQL Database Setup & Diagnostic Tool")
    print("=" * 70)

    parsed = urlparse(db_url)
    user = parsed.username or "postgres"
    password = parsed.password or ""
    host = parsed.hostname or "localhost"
    port = parsed.port or 5432
    target_dbname = parsed.path.lstrip("/") or "we_assent_db"

    print(f"\n  Host:     {host}:{port}")
    print(f"  User:     {user}")
    print(f"  Database: {target_dbname}")

    # 1. Connect to PostgreSQL server maintenance DB ('postgres')
    print(f"\n  [1/3] Connecting to PostgreSQL instance at {host}:{port}...")
    try:
        conn = psycopg2.connect(
            dbname="postgres",
            user=user,
            password=password,
            host=host,
            port=port,
            connect_timeout=5,
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        print("        [OK] Connection to PostgreSQL server successful!")
    except Exception as e:
        print(f"\n  [ERROR] Failed to connect to PostgreSQL server: {e}")
        print("\n  Tip: Check your password in .env or pass --password <your_password>")
        return False

    # 2. Check and create target database if needed
    print(f"  [2/3] Checking if database '{target_dbname}' exists...")
    try:
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (target_dbname,))
        exists = cursor.fetchone()
        if not exists:
            print(f"        [INFO] Database '{target_dbname}' does not exist. Creating it now...")
            cursor.execute(f'CREATE DATABASE "{target_dbname}"')
            print(f"        [OK] Database '{target_dbname}' created successfully!")
        else:
            print(f"        [OK] Database '{target_dbname}' already exists.")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"  [WARNING] Error verifying/creating database '{target_dbname}': {e}")

    # 3. Connect via SQLAlchemy & Create Tables
    print(f"  [3/3] Initializing SQLAlchemy tables in '{target_dbname}'...")
    try:
        norm_url = get_normalized_database_url(db_url)
        engine = create_engine(norm_url, pool_pre_ping=True)
        Base.metadata.create_all(bind=engine)
        print("        [OK] Table 'documents' verified and ready!")
        print("\n" + "=" * 70)
        print("  [SUCCESS] PostgreSQL is fully connected and ready for We Assent!")
        print(f"  Database URL: {db_url}")
        print("=" * 70 + "\n")
        return True
    except Exception as e:
        print(f"  [ERROR] Table creation failed: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="We Assent PostgreSQL Setup")
    parser.add_argument(
        "--url",
        type=str,
        default=None,
        help="Full PostgreSQL database URL (e.g., postgresql://postgres:pass@localhost:5432/we_assent_db)",
    )
    parser.add_argument(
        "--password",
        type=str,
        default=None,
        help="Password for user 'postgres' if not configured in .env",
    )
    parser.add_argument(
        "--host",
        type=str,
        default="localhost",
        help="PostgreSQL host (default: localhost)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=5432,
        help="PostgreSQL port (default: 5432)",
    )
    parser.add_argument(
        "--user",
        type=str,
        default="postgres",
        help="PostgreSQL user (default: postgres)",
    )
    parser.add_argument(
        "--db",
        type=str,
        default="we_assent_db",
        help="Database name (default: we_assent_db)",
    )

    args = parser.parse_args()

    target_url = args.url or DATABASE_URL
    if not target_url or "YOUR_POSTGRES_PASSWORD" in target_url:
        password = args.password or "postgres"
        target_url = f"postgresql://{args.user}:{password}@{args.host}:{args.port}/{args.db}"

    if args.password and not args.url:
        target_url = f"postgresql://{args.user}:{args.password}@{args.host}:{args.port}/{args.db}"

    success = setup_database(target_url)
    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()
