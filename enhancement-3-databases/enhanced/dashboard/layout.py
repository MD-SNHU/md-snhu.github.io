"""Dashboard layout.

I split this out of the original single notebook cell for CS-499. I kept the same
components and IDs as the original so the callbacks stay the same,
just having them built by a function instead of at import time.
"""

import pandas as pd
from dash import dash_table, dcc, html

from dashboard.queries import RESCUE_PROFILES, RESET

# The map still needs these fields, but the raw coordinates
# don't need to be shown in the table.
HIDDEN_COLUMNS = ["location_lat", "location_long"]


def build_layout(df: pd.DataFrame) -> html.Div:
    """Build the page layout around the starting set of records."""
    # ENHANCEMENT: radio options come from the
    # profiles dict now, so the UI and the queries can't drift apart.
    filter_options = [
        {"label": name, "value": name} for name in RESCUE_PROFILES
    ]
    filter_options.append({"label": RESET, "value": RESET})

    return html.Div([
        html.Center(html.B(html.H1("Grazioso Salvare Dashboard"))),
        html.Center("CS-499 Enhancement - Michael Daniel"),
        html.Center(
            html.A(
                href="http://www.snhu.edu",
                target="_blank",
                # Dash serves the logo from the assets directory.
                children=[
                    html.Img(src="/assets/grazioso_logo.png",
                             style={"height": "100px"})
                ],
            )
        ),
        html.Hr(),
        html.Div(
            style={"padding": "10px 20px"},
            children=[
                dcc.RadioItems(
                    id="filter-type",
                    options=filter_options,
                    value=RESET,
                    labelStyle={"marginRight": "20px",
                                "display": "inline-block"},
                )
            ],
        ),
        # Show database status messages on the page.
        html.Center(html.Div(id="status-message")),
        html.Hr(),
        dash_table.DataTable(
            id="datatable-id",
            columns=[
                {"name": c, "id": c, "deletable": False, "selectable": True}
                for c in df.columns
            ],
            hidden_columns=HIDDEN_COLUMNS,
            data=df.to_dict("records"),
            editable=False,
            filter_action="native",
            sort_action="native",
            sort_mode="multi",
            column_selectable="single",
            row_selectable="single",
            row_deletable=False,
            selected_columns=[],
            selected_rows=[], # Start with nothing selected
            page_action="native",
            page_current=0,
            page_size=10,
        ),
        html.Div(
            style={"display": "flex"},
            children=[
                # ENHANCEMENT: Used a flex sizing to get the map to render on the screen
                # The old way didn't work when trying to make the layout a bit more flexible.
                html.Div(id="graph-id", style={"flex": "1", "minWidth": "0"}),
                html.Div(id="map-id", style={"flex": "1", "minWidth": "0"}),
            ],
        ),
    ])