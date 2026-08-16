"""Entry point for the Grazioso Salvare dashboard.

The original ran as one Jupyter notebook cell. This wires everything
together. I'm pulling them in order: config, database, layout, callbacks, then serve.
"""

import logging

from dash import Dash

from dashboard.animal_shelter import AnimalShelter
from dashboard.callbacks import register_callbacks
from dashboard.config import load_config
from dashboard.data import records_to_dataframe
from dashboard.layout import build_layout

# This configures logging for the whole app. The modules just
# grab their own loggers. Makes it easy to tweak config for the whole app.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    """Load config, connect to the database, build the app, serve it."""
    config = load_config()
    shelter = AnimalShelter(config)

    try:
        df = records_to_dataframe(shelter.read({}))
        logger.info(f"Loaded {len(df)} records at startup")

        # assets are inside the dashboard folder. This points Dash at it.
        app = Dash(__name__, assets_folder="dashboard/assets")
        app.title = "Grazioso Salvare Dashboard"
        app.layout = build_layout(df)
        register_callbacks(app, shelter)

        app.run(debug=False)
    finally:
        # Connection gets closed even if the server
        # stops or crashes.
        shelter.close()


if __name__ == "__main__":
    main()