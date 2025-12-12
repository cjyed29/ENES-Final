#!/usr/bin/env python
# coding: utf-8

# In[1]:
''' As I am very new to Python coding, there are a few things that I was unable to iron out before submitting this assignment.
The current code has calls to each individual plot commented out, and running it should output three graphs stacked on top of each other.
By commenting out lines 216 to the end and uncommenting lines 75, 134, and 215 individually, you'll be able to see and interact with each
line as you wish'''

get_ipython().system('pip install plotly')

import plotly
import plotly.express as px
import plotly.io as pio
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import math

# ensures running graphs will work in Jupyter Notebook
pio.renderers.default = 'notebook'


# In[6]:


plotly_data = {
    # We'll look at these 6 countries spread across the world
    "Country": [
        "United Kingdom", "United States", "Japan", 
        "India", "Brazil", "Egypt"
    ],
    # ISO 3166 Codes for cholorpleth map (to highlight the correct countries)
    "ISO_Code": ["GBR", "USA", "JPN", "IND", "BRA", "EGY"],

    # years used for the choropleth slider
    "Adoption_Year": [1796, 1800, 1849, 1802, 1804, 1827],

    # milestone year as integer
    "Milestone_Year": [1853, 1855, 1876, 1892, 1904, 1827],

    # approximate coverage estimation (None = insufficient data to confirm)
    "Coverage_Estimate": [
        66,     # ~66%
        None,   # no reliable statistic
        None,   # no nationwide % documented
        70,     # ~70% in some provinces by ~1891
        None,   # measured by mortality not coverage
        None    # not great documentation
    ],

    # text for hover tooltips
    "Details": [
        "UK (1796): Smallpox vaccine introduced. By 1860s: ~66% infants vaccinated.",
        "US (1800): Early vaccinations; 1855 school mandate in Massachusetts.",
        "Japan (1849): First vaccination; 1876 Meiji compulsory law.",
        "India (1802): Early introduction; ~70% births vaccinated by ~1891.",
        "Brazil (1804): Early use; major adoption after 1904 Oswaldo Cruz reforms.",
        "Egypt (1827): Introduced under Mehmed Ali; increased adoption through 1840s."
    ]
}

df_plotly = pd.DataFrame(plotly_data)

fig1 = px.choropleth(
    df_plotly,
    locations="ISO_Code",
    color="Adoption_Year",
    hover_name="Country",
    hover_data={"Details": True, "Adoption_Year": True},
    color_continuous_scale="Bluered_r",
    title="Historical Introduction of the Smallpox Vaccination"
)

# fig1.show()


# In[3]:


data = {
    'Country': ['United Kingdom', 'United States', 'Japan', 'India', 'Brazil', 'Egypt'],
    'Iso_Code': ['GBR', 'USA', 'JPN', 'IND', 'BRA', 'EGY'],
    'Year': [1796, 1800, 1849, 1802, 1804, 1827],
    'Adoption_Rate': 6 * [100]   # 100 = max adoption by 1905
}
# create a pandas dataframe
df = pd.DataFrame(data)

# Make a time series:
# For animation need data for *every year*.
years = list(range(1796, 1905))  # Slider years
expanded = []

# apply iso_code, adoption_rate, and country to each year to ensure slider continuity
for _, row in df.iterrows():
    for y in years:
        expanded.append({
            'Iso_Code': row['Iso_Code'],
            'Country': row['Country'],
            'Year': y,
            # rates are going to be assumed to be linear after initial adoption (not enough data to support alternative claims)
            'Adoption_Rate': 0 if y < row['Year'] else ((y - 1796) * 66) / 109
        })

df_full = pd.DataFrame(expanded)

# -------------------------------------
# Plotly choropleth with slider
# -------------------------------------
fig2 = px.choropleth(
    df_full,
    locations='Iso_Code',
    color='Adoption_Rate',
    hover_name='Country',
    animation_frame='Year',
    color_continuous_scale=['black', 'red'],
    title='Global Adoption of the Smallpox Vaccine (Animated)'
)

fig2.update_geos(
    showcountries=True,
    projection_type='orthographic'
)

fig2.update_layout(
    coloraxis_colorbar=dict(
        title='Adoption',
        tickvals=[0,1],
        ticktext=['Not Adopted', 'Adopted']
    )
)

# fig2.show()


# In[5]:


# Load data, define hover text and bubble size
data = px.data.gapminder()
df_2007 = data[data.year == 2007]
df_2007 = df_2007.sort_values(['continent', 'country'])

hover_text = []
bubble_size = []

# initialize a list of texts to appear when hovering over each dot
# <br> is an HTML break tag ('\n')
for index, row in df_2007.iterrows():
    hover_text.append(
        f'Country: {row.country}<br>'
        f'Life Expectency: {row.lifeExp}<br>'
        # wanted commas in big nums -> :, + :,.2f (to 2 decimals)
        f"GDP per capita: {row['gdpPercap']:,.2f}<br>"
        f"Population: {row['pop']:,}<br>"
        f'Year: {row.year}'
    )
    bubble_size.append(math.sqrt(row['pop']))

df_2007['text'] = hover_text
df_2007['size'] = bubble_size

# Dictionary continent_data with dataframes for each continent
continent_names = ['Africa', 'Americas', 'Asia', 'Europe', 'Oceania']

# .query to filter using a string expression
# expression dynamically inserts each continent name
continent_data = {continent: df_2007[df_2007['continent'] == continent]
                              for continent in continent_names}

# Create figure
fig3 = go.Figure()

# continent_data.items() isolates each column as its own series
# continent_name is the index, continent is the value
for continent_name, continent in continent_data.items():
    #.add_trace allows addition of series to the figure
    fig3.add_trace(go.Scatter(
        x = continent['gdpPercap'], y = continent['lifeExp'],
        name = continent_name, text = continent.text,
        marker_size = continent['size'], #i don't understand why .size and ['size'] don't both work
        ))

# Marker appearance and layout
sizeref = 2.*max(df_2007['size'])/(100**2)
fig3.update_traces(mode='markers', marker=dict(sizemode='area',
                                              sizeref=sizeref, line_width=2))

# help me this is pain
fig3.update_layout(
    title = 'Life Expectancy v. GDP per Capita',
    xaxis=dict(
        title = 'GDP per Capita',
        gridcolor='white',
        type='log',
        gridwidth=2,
    ),
    yaxis=dict(
        title = 'Life Expectancy (years)',
        gridcolor='white',
        gridwidth=2,
    ),
    # pretty colors
    paper_bgcolor='rgb(243, 243, 243)',
    plot_bgcolor='rgb(243, 243, 243)',
    # I did something and the hover text broke so this should fix it
    hoverlabel = dict(
        font_size = 10,
        font_family = 'Arial',
        namelength = -1
    ),
)

# fig3.show()


# In[ ]:


# Create subplots to properly display graphs
fig = make_subplots(
    rows=3, cols=1,
    specs=[
        [{"type": "choropleth"}], # fig1
        [{"type": "choropleth"}], # fig2
        [{"type": "xy"}]          # fig3
    ]
)

for t in fig1.data:
    fig.add_trace(t, row=1, col=1)

for t in fig2.data:
    fig.add_trace(t, row=2, col=1)

for t in fig3.data:
    fig.add_trace(t, row=3, col=1)

fig.update_layout(height=1600, width=800)

fig.show()

