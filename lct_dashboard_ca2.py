import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.title('Energy Overview of European Union Countries from 2013-2024')

#adding some basic information

st.write('''
This dashboard explores energy availability, supply and consumption across European Union (EU) countries between 2013 and 2024.

**Data source:** [Eurostat](https://ec.europa.eu/eurostat/databrowser/explore/all/envir?sort=category&lang=en&subtheme=nrg.nrg_price&display=list) | [Energy Balance Manual](https://ec.europa.eu/eurostat/documents/38154/4956218/ENERGY-BALANCE-GUIDE.pdf/de76d0d2-8b17-b47c-f6f5-415bd09b7750?t=1632139948586) 

The datasets have been combined to provide an overview of national energy profiles.
''')

#catching data
@st.cache_data

# Loading the datasets
def load_data():
    ODS_EnergyOverview = pd.read_csv('ODS_EnergyvOverview.csv')
    ODS_EnergyBalancebyProduct = pd.read_csv('ODS_EnergyBalancebyProduct.csv')
    ODS_EnergyConsumptionbySector = pd.read_csv('ODS_EnergyConsumptionbySector.csv')
    ODS_HouseholdEnergyConsumption = pd.read_csv('ODS_HouseholdEnergyConsumption.csv')
    return ODS_EnergyOverview, ODS_EnergyBalancebyProduct, ODS_EnergyConsumptionbySector, ODS_HouseholdEnergyConsumption

#data_load_state = st.text('Loading Data...') --> just to check if the data has been loaded during building. No need for the final product.
ODS_EnergyOverview, ODS_EnergyBalancebyProduct, ODS_EnergyConsumptionbySector, ODS_HouseholdEnergyConsumption = load_data()
#data_load_state.text('Loading Data...Done!') --> just to check if the data has been loaded during building. No need for the final product.

# Dashboard navigation using the sidebar, splitting the dashboard into two view types
st.sidebar.title('Dashboard Navigation')

dashboard = st.sidebar.radio('Select Dashboard View', ['Country Profile', 'EU Comparison'])

#COUNTRY PROFILE DASHBOARD VIEW
# Filter data for COUNTRY PROFILE
if dashboard == 'Country Profile':
    st.header('Country Energy Balance')

    st.write('''
    Use the country selector to change the data view, with Ireland selected by default.
    ''')
    
    # Country selection
    country_list = sorted(ODS_EnergyOverview['Country'].unique())

    selected_country = st.selectbox(
        'Select Country',
        country_list,
        index=country_list.index('Ireland')
    )

    # Energy Balance Overview
    st.subheader('Energy Balance Overview')

    # Filter data for selected country
    country_energy = ODS_EnergyOverview[ODS_EnergyOverview['Country'] == selected_country].sort_values('Year')

    # Assign data for the raw data table
    raw_data = country_energy
    
    # Create interactive area chart
    fig = px.area(
        country_energy,
        x='Year',
        y=[
            'Total Gross (KTOE)',
            'Total Supply (KTOE)',
            'Total Consumption (KTOE)'
        ],
        title='Energy Balance Overview',
        labels={
            'value': 'Energy (KTOE)',
            'Year': 'Year',
            'variable': 'Energy Balance'
        }
    )

    fig.update_layout(
        hovermode='x unified',
        legend_title='Energy Balance'
    )

    st.plotly_chart(fig, use_container_width=True)
    
    # ENERGY CONSUMPTION BY SECTOR
    st.subheader('Average Energy Consumption by Sector (%)')

    # Filter data for selected country
    country_sectors = ODS_EnergyConsumptionbySector[ODS_EnergyConsumptionbySector['Country'] == selected_country]

    # Identify sector percentage columns
    sector_columns = [
        'Industry %',
        'Commercial and Public Services %',
        'Households %',
        'Transport %',
        'Others %'
    ]

    # Calculate mean and standard deviation across all years
    sector_stats = country_sectors[sector_columns].agg(['mean', 'std']).T.reset_index()
    
    #renaming the columns to better UX
    sector_stats.columns = ['Sector', 'Mean', 'Standard Deviation']

    # Sort by average percentage
    sector_stats = sector_stats.sort_values('Mean', ascending=True)

    # Create interactive horizontal bar chart
    fig = px.bar(
        sector_stats,
        x='Mean',
        y='Sector',
        orientation='h',
        labels={
            'Mean': 'Average Energy Product Consumption (%)',
            'Sector': 'Sector'
        },
        text='Mean',
        custom_data=['Standard Deviation']
    )

    fig.update_traces(
        texttemplate='%{text:.1f}%',
        textposition='outside',
        hovertemplate=
            '<b>%{y}</b><br>' +
            'Average: %{x:.2f}% ± %{customdata[0]:.2f}%<br>' +
            '<extra></extra>'
    )

    fig.update_layout(
        xaxis=dict(range=[0, 100], ticksuffix='%'),
        yaxis_title='',
        xaxis_title='Average Percentage (%)'
    )

    st.plotly_chart(fig, use_container_width=True)


    # HOUSEHOLD ENERGY PRODUCT BREAKDOWN
    st.subheader('Average Household Energy Product Breakdown (%)')

    # Filter data for selected country

    country_products = ODS_HouseholdEnergyConsumption[ODS_HouseholdEnergyConsumption['Country'] == selected_country    ]

    # Identify household energy product percentage columns
    product_columns = [
        'Heat Pumps %',
        'Electricity %',
        'Gas/Diesel Oil %',
        'Heat %',
        'LPG %',
        'Natural gas %',
        'Other kerosene %',
        'Primary solid biofuels %',
        'Solar thermal %',
        'Solid fossil fuels %'
    ]

    # Calculate mean and standard deviation across all years
    product_stats = country_products[product_columns].agg(['mean', 'std']).T.reset_index()

    #rename the column for better UX
    product_stats.columns = ['Energy Product', 'Mean', 'Standard Deviation']

    # Sort by average percentage
    product_stats = product_stats.sort_values('Mean', ascending=True)

    # Create interactive horizontal bar chart
    fig = px.bar(
        product_stats,
        x='Mean',
        y='Energy Product',
        orientation='h',
        labels={
            'Mean': 'Average Household Product Consumption (%)',
            'Energy Product': 'Energy Product'
        },
        text='Mean',
        custom_data=['Standard Deviation']
    )

    fig.update_traces(
        texttemplate='%{text:.1f}%',
        textposition='outside',
        hovertemplate=
            '<b>%{y}</b><br>' +
            'Average: %{x:.2f}% ± %{customdata[0]:.2f}%<br>' +
            '<extra></extra>'
    )

    fig.update_layout(
        xaxis=dict(range=[0, 100], ticksuffix='%'),
        yaxis_title='',
        xaxis_title='Average Percentage (%)'
    )

    st.plotly_chart(fig, use_container_width=True)


# EU COMPARISON DASHBOARD VIEW
# Selecting the EU COMPARISON
elif dashboard == 'EU Comparison':
    st.header('EU Energy Consumption per Capita')

    #writing instruction for this dashboard view
    st.write('''
    Compare energy consumption per capita across the 27 EU Member States.
    Select a year to explore how countries differ.
    ''')

    # Year selection using a slider

    selected_year = st.slider(
        'Select Year',
        min_value=2013,
        max_value=2024,
        value=2024,
        step=1
    )

    # Filter data for selected year
    eu_per_capita = ODS_EnergyOverview[ODS_EnergyOverview['Year'] == selected_year].copy()

    # Highlight Ireland
    eu_per_capita['Highlight'] = eu_per_capita['Country'].apply(lambda country: 'Ireland' if country == 'Ireland' else 'Other countries')

    # Sort countries by energy consumption per capita
    # Ascending order is used because the y-axis will be reversed
    eu_per_capita = eu_per_capita.sort_values('Energy per Capita (TOE/person)',ascending=True)

    # Set country order based on sorted data
    country_order = eu_per_capita['Country'].tolist()

    # Assign data for the raw data table
    raw_data = eu_per_capita

    # Create interactive horizontal bar chart
    fig = px.bar(
        eu_per_capita,
        x='Energy per Capita (TOE/person)',
        y='Country',
        orientation='h',
        color='Highlight',
        color_discrete_map={
            'Ireland': 'darkorange',
            'Other countries': 'royalblue'
        },
        category_orders={
            'Country': country_order
        },
        title=f'Energy Consumption per Capita by Country ({selected_year})',
        labels={
            'Energy per Capita (TOE/person)': 'Energy Consumption (TOE/person)',
            'Country': 'Country',
            'Highlight': ''
        },
        text='Energy per Capita (TOE/person)'
    )

    fig.update_traces(
        texttemplate='%{text:.2f}',
        textposition='outside',
        hovertemplate=
            '<b>%{y}</b><br>' +
            'Energy Consumption per Capita: %{x:.2f} TOE/person' +
            '<extra></extra>'
    )

    fig.update_layout(
        height=850,
        xaxis_title='Energy Consumption (TOE/person)',
        yaxis_title='',
        yaxis=dict(autorange='reversed'),
        showlegend=False,
        margin=dict(l=120, r=60, t=80, b=60)
    )

    st.plotly_chart(fig, use_container_width=True)

# RAW DATA TABLE, check or uncheck at the bottom of the dashboards
if st.checkbox('Show Raw Data'):
    st.subheader('Overall Energy Data')
    st.dataframe(
        raw_data,
        use_container_width=True,
        hide_index=True
    )