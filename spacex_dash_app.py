"""
SpaceX Launch Records Dashboard
Plotly Dash app — all 4 tasks completed
Run: python spacex_dash_app.py  →  http://127.0.0.1:8050/
"""

import pandas as pd
import dash
from dash import html, dcc
from dash.dependencies import Input, Output
import plotly.express as px

# ── Load data ──────────────────────────────────────────────────────────────────
spacex_df = pd.read_csv(
    "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/"
    "IBM-DS0321EN-SkillsNetwork/datasets/spacex_launch_dash.csv"
)

min_payload = int(spacex_df['Payload Mass (kg)'].min())
max_payload = int(spacex_df['Payload Mass (kg)'].max())

# ── App layout ─────────────────────────────────────────────────────────────────
app = dash.Dash(__name__)

app.layout = html.Div([

    html.H1(
        'SpaceX Launch Records Dashboard',
        style={'textAlign': 'center', 'color': '#503D36', 'fontSize': 40}
    ),

    # ── TASK 1: Launch Site Dropdown ──────────────────────────────────────────
    dcc.Dropdown(
        id='site-dropdown',
        options=[{'label': 'All Sites', 'value': 'ALL'}] + [
            {'label': site, 'value': site}
            for site in sorted(spacex_df['Launch Site'].unique())
        ],
        value='ALL',
        placeholder='Select a Launch Site here',
        searchable=True
    ),

    html.Br(),

    # Pie chart output
    html.Div(dcc.Graph(id='success-pie-chart')),

    html.Br(),

    # ── TASK 3: Payload Range Slider ──────────────────────────────────────────
    html.P('Payload range (Kg):'),
    dcc.RangeSlider(
        id='payload-slider',
        min=0,
        max=10000,
        step=1000,
        marks={i: str(i) for i in range(0, 10001, 2500)},
        value=[min_payload, max_payload]
    ),

    html.Br(),

    # Scatter chart output
    html.Div(dcc.Graph(id='success-payload-scatter-chart')),
])


# ── TASK 2: Pie chart callback ─────────────────────────────────────────────────
@app.callback(
    Output(component_id='success-pie-chart', component_property='figure'),
    Input(component_id='site-dropdown',      component_property='value')
)
def get_pie_chart(entered_site):
    if entered_site == 'ALL':
        # Total successful launches per site
        site_success = (spacex_df[spacex_df['class'] == 1]
                        .groupby('Launch Site', as_index=False)['class']
                        .count())
        fig = px.pie(
            site_success,
            values='class',
            names='Launch Site',
            title='Total Success Launches By Site'
        )
    else:
        # Success vs failure count for the selected site
        filtered = spacex_df[spacex_df['Launch Site'] == entered_site]
        outcome_counts = filtered['class'].value_counts().reset_index()
        outcome_counts.columns = ['class', 'count']
        outcome_counts['Outcome'] = outcome_counts['class'].map({1: 'Success', 0: 'Failure'})
        fig = px.pie(
            outcome_counts,
            values='count',
            names='Outcome',
            title=f'Total Success Launches for site {entered_site}',
            color='Outcome',
            color_discrete_map={'Success': '#2196F3', 'Failure': '#F44336'}
        )
    return fig


# ── TASK 4: Scatter chart callback ────────────────────────────────────────────
@app.callback(
    Output(component_id='success-payload-scatter-chart', component_property='figure'),
    [Input(component_id='site-dropdown',  component_property='value'),
     Input(component_id='payload-slider', component_property='value')]
)
def get_scatter_chart(entered_site, payload_range):
    low, high = payload_range

    # Filter by payload range first
    mask = ((spacex_df['Payload Mass (kg)'] >= low) &
            (spacex_df['Payload Mass (kg)'] <= high))
    filtered = spacex_df[mask]

    if entered_site == 'ALL':
        fig = px.scatter(
            filtered,
            x='Payload Mass (kg)',
            y='class',
            color='Booster Version Category',
            title='Correlation between Payload and Success for all Sites',
            labels={'class': 'Launch Outcome (1=Success, 0=Failure)'}
        )
    else:
        site_filtered = filtered[filtered['Launch Site'] == entered_site]
        fig = px.scatter(
            site_filtered,
            x='Payload Mass (kg)',
            y='class',
            color='Booster Version Category',
            title=f'Correlation between Payload and Success for site {entered_site}',
            labels={'class': 'Launch Outcome (1=Success, 0=Failure)'}
        )

    fig.update_layout(yaxis=dict(tickvals=[0, 1], ticktext=['Failure', 'Success']))
    return fig


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8050)