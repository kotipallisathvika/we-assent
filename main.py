"""Unified Entrypoint for We Assent - Telugu Document Studio.

Usage:
  - Launch Production Flask Server + Modern Web Studio (Default):
      python main.py
  - Run via Terminal (CLI):
      python main.py --input "data/samples/telugu_sample.docx"
  - Generate Sample Files:
      python main.py --create-samples
"""

import argparse
from pathlib import Path
import subprocess
import sys
import threading
import time
import warnings
import webbrowser

warnings.filterwarnings("ignore")

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


def ensure_venv():
    """Automatically re-executes using the project .venv if available."""
    root = Path(__file__).resolve().parent
    venv_python = (
        root / ".venv" / "Scripts" / "python.exe"
        if sys.platform == "win32"
        else root / ".venv" / "bin" / "python"
    )
    try:
        if venv_python.exists():
            if Path(sys.executable).resolve() != venv_python.resolve():
                ret = subprocess.run([str(venv_python)] + sys.argv, check=False)
                if ret.returncode in (0, 1, 130, -2):
                    sys.exit(0)
                sys.exit(ret.returncode)
    except (OSError, PermissionError):
        pass
    except KeyboardInterrupt:
        sys.exit(0)


ensure_venv()


def launch_flask_server(host: str = "127.0.0.1", port: int = 8000, open_browser: bool = True):
    """Starts the production Flask server hosting both REST APIs and the modern Web UI."""
    from backend.api.main import app

    root = Path(__file__).resolve().parent
    frontend_dist = root / "frontend" / "dist" / "index.html"
    if not frontend_dist.exists():
        print("\n  📦 Building modern React Web UI bundle (frontend/dist)...")
        try:
            subprocess.run(
                ["npm", "run", "build", "--prefix", "frontend"],
                shell=(sys.platform == "win32"),
                check=False,
            )
        except Exception as e:
            print(f"  ⚠️ Note: frontend/dist not found and auto-build was skipped ({e}). Run 'npm run build' in frontend/.")

    server_url = f"http://{host}:{port}"
    print("\n" + "=" * 75)
    print("  🚀 Starting We Assent - Telugu Document Studio (Flask + Modern Web UI)")
    print(f"  🌐 Web Studio:   {server_url}")
    print(f"  🔌 Health API:   {server_url}/api/health")
    print(f"  📂 Demo Samples: {server_url}/api/samples")
    print("  Press Ctrl+C in terminal to stop.")
    print("=" * 75 + "\n")

    if open_browser:
        def _open():
            time.sleep(1.2)
            try:
                webbrowser.open(server_url)
            except Exception:
                pass

        threading.Thread(target=_open, daemon=True).start()

    app.run(
        host=host,
        port=port,
        debug=False,
    )



def run_cli_extraction(input_path: str, output_dir: str, use_gpu: bool, translate: bool = True):
    """Executes document extraction and optional neural translation from terminal."""
    from backend.services.extractor_service import TeluguExtractorService

    file_path = Path(input_path)
    if not file_path.exists():
        print(f"\n[Error] Specified file does not exist: {file_path}")
        sys.exit(1)

    service = TeluguExtractorService(use_gpu=use_gpu)
    result = service.process(
        file_path,
        output_dir=output_dir,
        translate_to_english=translate,
        auto_polish=True,
        enable_legal_ai=True,
    )

    print("\n" + "=" * 70)
    print(" EXTRACTED SOURCE CONTENT (సంగ్రహించిన సమాచారం):")
    print("=" * 70)
    print(result["full_text"])

    if translate and result.get("translation"):
        print("\n" + "=" * 70)
        print(" ENGLISH TRANSLATION (ఆంగ్ల అనువాదం):")
        print("=" * 70)
        print(result["translation"]["translated_text"])

    print("=" * 70)
    print(f"File: {result.get('file_name')}")
    print(f"File Type: {result.get('file_type')}")
    print(f"Pages: {result.get('total_pages')}")
    print(f"Processing Time: {result.get('processing_time_seconds')}s")
    print(f"Text Saved: {result.get('txt_path')}")
    if result.get("translation_txt_path"):
        print(f"Translation Saved: {result.get('translation_txt_path')}")
    print(f"Metadata JSON: {result.get('json_path')}")
    print("=" * 70 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="We Assent - Telugu Document Studio (Flask + Decoupled Modern Web UI)"
    )
    parser.add_argument(
        "-i",
        "--input",
        type=str,
        default=None,
        help="Path to document file for CLI extraction. If omitted, launches Flask Web Studio.",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=str,
        default="data/output",
        help="Directory to save extracted text and json (Default: data/output/)",
    )
    parser.add_argument(
        "--create-samples",
        action="store_true",
        help="Generate synthetic Telugu sample documents in data/samples/",
    )
    parser.add_argument(
        "--cpu",
        action="store_true",
        help="Force CPU execution mode (ignore GPU)",
    )
    parser.add_argument(
        "--no-translate",
        action="store_true",
        help="Skip automatic translation in CLI mode (extract text only)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port for Flask server (Default: 8000)",
    )
    parser.add_argument(
        "--host",
        type=str,
        default="127.0.0.1",
        help="Host address for Flask server (Default: 127.0.0.1)",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Do not auto-open default browser on server start",
    )

    args = parser.parse_args()

    if args.create_samples:
        from backend.utils.sample_generator import create_all_samples

        print("\n[Action] Generating sample Telugu test documents in data/samples/...")
        samples = create_all_samples()
        print("\nSamples ready:")
        for fmt, p in samples.items():
            print(f"  - {fmt.upper()}: {p}")
        return

    # CLI Extraction mode
    if args.input:
        run_cli_extraction(
            args.input,
            args.output_dir,
            use_gpu=not args.cpu,
            translate=not args.no_translate,
        )
    else:
        # Default behavior: Launch production Flask Server + Modern Web UI
        launch_flask_server(
            host=args.host,
            port=args.port,
            open_browser=not args.no_browser,
        )


if __name__ == "__main__":
    main()
