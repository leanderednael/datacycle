import os
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import plotly.express as px
import plotly.graph_objs as go
from dash import Dash, Input, Output, callback, dcc, html

from src.clients.api import count, fetch, query
from src.queries.dates import build_date_range_filter
from src.utils.logging import logger

ENV = os.getenv("ENV", "prod")
MY_CONTENT_COLLECTION_ID = os.getenv("MY_CONTENT_COLLECTION_ID")
if not MY_CONTENT_COLLECTION_ID:
    logger.warning("MY_CONTENT_COLLECTION_ID not set. API calls may fail.")


app = Dash(__name__)


logger.info("Fetching concept schemes...")
concepts = []
try:
    concepts = fetch("concept_schemes")
except Exception as e:
    logger.error(f"Error fetching concepts: {e}")


def build_figure(
    *,
    title: str,
    label: str,
    min_count_without_subtree: int = 0,
    concepts: list[dict],
) -> go.Figure:
    logger.info(f"Fetching {title} data...")
    data = []
    try:
        concept_schemes = [
            obj for obj in concepts if obj.get("skos:prefLabel", "") == label
        ]
        if concept_schemes:
            concept_scheme_id = concept_schemes[0]["@id"]
            data = query(
                f"endpoints/{MY_CONTENT_COLLECTION_ID}/facets/{concept_scheme_id}",
                {
                    "minCountWithoutSubtree": min_count_without_subtree,
                    "sort": "-dc:thingCountWithoutSubtree",
                },
            )
    except Exception as e:
        logger.error(f"Error fetching {title.lower()}: {e}")

    df = pd.DataFrame(data)
    if (
        not df.empty
        and "skos:prefLabel" in df.columns
        and "dc:thingCountWithoutSubtree" in df.columns
    ):
        fig = px.bar(
            df,
            x="skos:prefLabel",
            y="dc:thingCountWithoutSubtree",
            title=f"{title} by Count",
        )
    else:
        fig = px.bar(title=f"No {title} data found")

    return fig


fig_areas = build_figure(
    title="Areas",
    label="destination.one - Areas",
    min_count_without_subtree=100,
    concepts=concepts,
)
fig_event_categories = build_figure(
    title="Event Categories",
    label="destination.one - Event - Categories",
    concepts=concepts,
)


app.layout = html.Div(
    children=[
        html.H1("dataCycle"),
        html.Div([html.H2("Areas"), dcc.Graph(figure=fig_areas)]),
        html.Div(
            [
                html.H2("Creation Dates"),
                html.Label("Select Granularity:"),
                dcc.RadioItems(
                    id="date-granularity",
                    options=[  # type:ignore[arg-type]
                        {"label": "Yearly", "value": "year"},
                        {"label": "Monthly", "value": "month"},
                    ],
                    value="year",
                    inline=True,
                ),
                html.Br(),
                html.Label("Select Date Range:"),
                dcc.DatePickerRange(
                    id="date-range",
                    start_date="2020-01-01",
                    end_date="2025-12-31",
                    display_format="YYYY-MM-DD",
                ),
                dcc.Graph(id="creation-dates-graph"),
            ]
        ),
        html.Div([html.H2("Event Categories"), dcc.Graph(figure=fig_event_categories)]),
    ],
)


@callback(
    Output("creation-dates-graph", "figure"),
    Input("date-granularity", "value"),
    Input("date-range", "start_date"),
    Input("date-range", "end_date"),
)
def update_creation_dates(granularity, start_date, end_date):
    if not start_date or not end_date:
        return px.line(title="Select a date range")

    if not MY_CONTENT_COLLECTION_ID:
        return px.line(title="MY_CONTENT_COLLECTION_ID not set")

    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)

    data = []

    try:
        with ThreadPoolExecutor() as executor:
            futures = []

            if granularity == "year":
                for year in range(start.year, end.year + 1):
                    futures.append(
                        executor.submit(
                            lambda y: {
                                "date": str(y),
                                "count": count(
                                    f"endpoints/{MY_CONTENT_COLLECTION_ID}",
                                    {**build_date_range_filter("dct:created", y)},
                                ),
                            },
                            year,
                        )
                    )
            else:
                for date in pd.date_range(start=start, end=end, freq="MS"):
                    futures.append(
                        executor.submit(
                            lambda dt: {
                                "date": dt.strftime("%Y-%m"),
                                "count": count(
                                    f"endpoints/{MY_CONTENT_COLLECTION_ID}",
                                    {
                                        **build_date_range_filter(
                                            "dct:created", dt.year, dt.month
                                        )
                                    },
                                ),
                            },
                            date,
                        )
                    )

            for future in as_completed(futures):
                data.append(future.result())
    except Exception as e:
        logger.error(f"Error in callback: {e}")
        return px.line(title=f"Error fetching data: {e}")

    df = pd.DataFrame(data).sort_values(by="date")
    if df.empty:
        return px.line(title="No data for selected range")

    fig = px.bar(df, x="date", y="count", title=f"Creation Dates ({granularity})")
    return fig


if __name__ == "__main__":
    app.run(debug=(ENV != "prod"))
