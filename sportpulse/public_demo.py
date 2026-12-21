"""Public, read-only portfolio demo seeded from a bundled historical snapshot."""
import json
import os
import tempfile
from pathlib import Path

from .dashboard import create_app
from .providers.openfootball import OpenFootball
from .storage import Store

DATA = Path(__file__).with_name("demo_data") / "epl_2024_25.json"


def create_public_app():
    # Isolate the demo completely from any local database or provider credentials.
    directory = tempfile.TemporaryDirectory(prefix="sportpulse-demo-")
    try:
        path = Path(directory.name) / "demo.db"
        with DATA.open(encoding="utf-8") as source:
            fixtures = OpenFootball.parse(json.load(source), "en.1", 2024)
        if not fixtures:
            raise RuntimeError("Demo snapshot is empty")
        store = Store(path)
        store.save_many(fixtures)
        app = create_app(path, public_demo=True)
        app.state.demo_directory = directory
        return app
    except BaseException:
        directory.cleanup()
        raise


def main():
    import uvicorn
    port = int(os.environ.get("PORT", "10000"))
    uvicorn.run(create_public_app(), host="0.0.0.0", port=port, limit_concurrency=32)


if __name__ == "__main__":
    main()
