import subprocess
import sys
from pathlib import Path

# UTF-8 encoding for Telugu on Windows console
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

# Ensure project root in sys.path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from backend.db.database import SessionLocal, is_db_connected
from backend.db.models import DocumentRecord


def main():
    print("\n" + "=" * 70)
    print("  🐘 We Assent - PostgreSQL Stored Documents Inspector")
    print("=" * 70)

    if not is_db_connected():
        print("\n  ❌ Error: Unable to connect to PostgreSQL. Check your .env DATABASE_URL.")
        sys.exit(1)

    db = SessionLocal()
    records = db.query(DocumentRecord).order_by(DocumentRecord.id.asc()).all()

    print(f"\n  ✓ Database Connected: we_assent_db")
    print(f"  ✓ Total Documents Stored: {len(records)}\n")

    if not records:
        print("  (No documents stored yet. Process a document in the app to save one!)\n")
        db.close()
        return

    for doc in records:
        print(f"  ┌── [Document #{doc.id}] ──────────────────────────────────────")
        print(f"  │ File Name:       {doc.file_name} ({doc.file_type or 'unknown'})")
        print(f"  │ Processing Mode: {doc.document_mode}")
        print(f"  │ Pages:           {doc.total_pages}")
        print(f"  │ Is Legal Deed:   {doc.is_legal_agreement}")
        print(f"  │ Processed At:    {doc.created_at}")
        if doc.full_text:
            preview_te = doc.full_text.replace("\n", " ").strip()[:90]
            print(f"  │ Telugu Text:     {preview_te}...")
        if doc.translated_text:
            preview_en = doc.translated_text.replace("\n", " ").strip()[:90]
            print(f"  │ English Trans:   {preview_en}...")
        if doc.legal_analysis:
            title = doc.legal_analysis.get("agreement_title", "Sale Deed")
            fin = doc.legal_analysis.get("financials", {})
            price = fin.get("total_amount_inr", "N/A")
            print(f"  │ Legal Entities:  Title: '{title}' | Sale Price: ₹{price}")
        print("  └─────────────────────────────────────────────────────────────\n")

    db.close()
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
