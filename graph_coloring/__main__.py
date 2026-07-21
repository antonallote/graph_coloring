def main() -> None:
    """Start the Streamlit application."""
    import subprocess
    import sys
    from pathlib import Path

    app = Path(__file__).with_name("app.py")
    subprocess.run([sys.executable, "-m", "streamlit", "run", str(app)], check=True)


if __name__ == "__main__":
    main()
