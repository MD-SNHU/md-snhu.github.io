"""Dashboard callbacks.

Same four callbacks as the original notebook with the same inputs and outputs.

This fixes the copy / pasted queries and won't crash out on empty data now.
"""

import logging

import dash_leaflet as dl
import pandas as pd
import plotly.express as px
from dash import Input, Output, dcc, html

from dashboard.animal_shelter import AnimalShelter, DataAccessError
from dashboard.data import records_to_dataframe
from dashboard.queries import build_rescue_query

logger = logging.getLogger(__name__)


def register_callbacks(app, shelter: AnimalShelter) -> None:
    """Hook up all callbacks. Called once by app.py at startup."""

    @app.callback(
        Output("datatable-id", "data"),
        Output("status-message", "children"),
        Input("filter-type", "value"),
    )
    def update_dashboard(filter_type):
        # ENHANCEMENT: one query builder call instead
        # of the three copy-pasted if branches. Much cleaner and more DRY.
        try:
            records = shelter.read(build_rescue_query(filter_type))
        except DataAccessError:
            # ENHANCEMENT: a database failure shows a
            # message on the page now. The old version would just crash.
            logger.error(f"Filter '{filter_type}' failed, database unreachable")
            return [], "Could not reach the database. Check that MongoDB is running!"

        df = records_to_dataframe(records)
        return df.to_dict("records"), ""

    @app.callback(
        Output("graph-id", "children"),
        Input("datatable-id", "derived_virtual_data"),
    )
    def update_graphs(viewData):
        # ENHANCEMENT: the old check only caught
        # None. An empty table would crash.
        if not viewData:
            return html.P("No animals match the current filter.")

        dff = pd.DataFrame.from_dict(viewData)
        # Same grouping as the original so the pie stays readable.
        top_ten_breeds = dff["breed"].value_counts().nlargest(10).index
        dff["breed_grouped"] = dff["breed"].apply(
            lambda x: x if x in top_ten_breeds else "Other"
        )
        return [
            dcc.Graph(
                figure=px.pie(dff, names="breed_grouped",
                              title="Breeds in Current View")
            )
        ]

    @app.callback(
        Output("datatable-id", "style_data_conditional"),
        Input("datatable-id", "selected_columns"),
    )
    def update_styles(selected_columns):
        if selected_columns is None:
            return []
        return [
            {"if": {"column_id": i}, "background_color": "#D2F3FF"}
            for i in selected_columns
        ]

    @app.callback(
        Output("map-id", "children"),
        Input("datatable-id", "derived_virtual_data"),
        Input("datatable-id", "derived_virtual_selected_rows"),
    )
    def update_map(viewData, index):
        # ENHANCEMENT: the old checks only caught
        # None. Before any row is clicked the selection comes through as []
        # and the old code would have crashed on index[0]. That empty state
        # is also just the map's normal starting point now.
        if not viewData or not index:
            return html.P("Select a row in the table to see that animal's location.")

        dff = pd.DataFrame.from_dict(viewData)
        row = index[0]
        # Filtering the table down can leave a selection pointing past
        # the end of the new data.
        if row >= len(dff):
            return html.P("Select a row in the table to see that animal's location.")

        selected = dff.iloc[row]
        # ENHANCEMENT: fields by name instead of the
        # column positions. This prevents issues if the columns change or move.
        animal_name = selected["name"] or "No name recorded"

        return [
            dl.Map(
                # ENHANCEMENT: responsive width instead of
                # the old fixed 1000px. Hopefully this looks better now on larger
                # displays.
                style={"width": "100%", "height": "500px"},
                center=[30.75, -97.48],
                zoom=10,
                children=[
                    dl.TileLayer(id="base-layer-id"),
                    dl.Marker(
                        position=[selected["location_lat"],
                                  selected["location_long"]],
                        children=[
                            dl.Tooltip(selected["breed"]),
                            dl.Popup([
                                html.H3("Animal Name"),
                                html.P(animal_name),
                            ]),
                        ],
                    ),
                ],
            )
        ]