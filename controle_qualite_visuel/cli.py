import argparse
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Contrôle qualité visuel V2")
    parser.add_argument("--version", action="version", version="%(prog)s 1.0.0")
    parser.add_argument("service", choices=("api", "streamlit"))
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    if args.service == "api":
        import uvicorn

        uvicorn.run("controle_qualite_visuel.api.main:app", host=args.host, port=args.port or 8012)
    else:
        from streamlit.web import cli

        script = Path(__file__).parent / "ui/app.py"
        sys.argv = ["streamlit", "run", str(script), "--server.address", args.host,
                    "--server.port", str(args.port or 8502), "--server.headless", "true"]
        cli.main()
