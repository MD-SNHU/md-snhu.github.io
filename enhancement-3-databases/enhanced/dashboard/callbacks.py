"""Dashboard callbacks.

Same four callbacks as the original notebook with the same outputs.

The chart callback changed for the database enhancement. It listens to
the rescue filter now instead of the table, and MongoDB does the breed
counting. The table's text filters are just a viewing feature and don't
change what the chart means anymore.
"""

import logging

import dash_leaflet as dl
import pandas as pd
import plotly.express as px
from dash import Input, Output, dcc, html

from dashboard.animal_reader import AnimalReader, DataAccessError
from dashboard.data import records_to_dataframe
from dashboard.queries import RESET, build_rescue_query

logger = logging.getLogger(__name__)


def register_callbacks(app, reader: AnimalReader) -> None:
    """Hook up all callbacks. Called once by app.py at startup."""

    @app.callback(
        Output("datatable-id", "data"),
        Output("status-message", "children"),
        Input("filter-type", "value"),
    )
    def update_dashboard(filter_type):
        # ENHANCEMENT (DB): reads go through the new read-only class,
        # so only the projected dashboard fields come back.
        try:
            records = reader.find_animals(build_rescue_query(filter_type))
        except DataAccessError:
            logger.error(f"Filter '{filter_type}' failed, database unreachable")
            return [], "Could not reach the database. Check that MongoDB is running!"

        df = records_to_dataframe(records)
        return df.to_dict("records"), ""

    @app.callback(
        Output("graph-id", "children"),
        Input("filter-type", "value"),
    )
    def update_graphs(filter_type):
        # ENHANCEMENT (DB): this used to listen to the table data and
        # count breeds in pandas. Now it asks MongoDB to aggregate the
        # selected rescue profile directly. Also switched the pie to a
        # bar chart, since only showing the top ten in a pie made it
        # look like those were 100 percent of the animals.
        try:
            summary = reader.get_breed_summary(build_rescue_query(filter_type))
        except DataAccessError:
            logger.error(f"Breed summary for '{filter_type}' failed")
            return html.P("Could not load the breed chart.")

        if not summary:
            return html.P("No animals match the current filter.")

        dff = pd.DataFrame(summary).rename(columns={"_id": "breed"})

        # For a rescue profile every breed fits in the chart. Only
        # Reset has enough breeds for the top ten limit to kick in.
        if filter_type == RESET:
            title = "Top 10 Breeds - All Animals"
        else:
            title = "Breeds for " + filter_type

        return [
            dcc.Graph(
                figure=px.bar(dff, x="breed", y="count", title=title)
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
        # Before any row is clicked the selection comes through as []
        # and that empty state is just the map's normal starting point.
        if not viewData or not index:
            return html.P("Select a row in the table to see that animal's location.")

        dff = pd.DataFrame.from_dict(viewData)
        row = index[0]
        # Filtering the table down can leave a selection pointing past
        # the end of the new data.
        if row >= len(dff):
            return html.P("Select a row in the table to see that animal's location.")

        selected = dff.iloc[row]
        # Fields by name instead of the column positions. This prevents
        # issues if the columns change or move. That mattered for this
        # enhancement, since the projection did change the columns.
        animal_name = selected["name"] or "No name recorded"

        return [
            dl.Map(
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