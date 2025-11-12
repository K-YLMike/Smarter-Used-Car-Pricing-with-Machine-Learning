import datetime
import joblib
import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import json
import gzip
import pandas_datareader.data as web
import folium
from streamlit_folium import folium_static

# Page Configuration
st.set_page_config(
    page_title="Car Market Trends Dashboard", page_icon="🚗", layout="wide"
)

# Sidebar Navigation
st.sidebar.markdown("## Car Market Trends Dashboard")
page = st.sidebar.radio(
    "Select a Page:",
    [
        "User's Guide",
        "Car Sale Price Prediction",
        "Comparative Analysis",
        "Geographical Insights",
    ],
)

with gzip.open("updated_cars.csv.gz", "rt", encoding="utf-8") as f:
    df = pd.read_csv(f)

with open("make_model_mapping.json", "r") as f:
    make_model_dict = json.load(f)

# removing unneccesary columns
comparative_analysis_df = df.drop(["vin", "seller", "saledate"], axis=1, inplace=False)


# Comparative Analysis Page
if page == "Comparative Analysis":
    st.title("Comparative Analysis")

    # User Inputs
    col1, col2, col3 = st.columns(3)
    with col1:
        car_company = st.selectbox("Select Car Company", df["make"].unique())
    with col2:
        model = st.selectbox("Select Model", make_model_dict.get(car_company, []))
    with col3:
        state = st.selectbox("Select State", df["state"].str.upper().unique())

    # Compute mean price
    def get_mean_price(make, model, state):
        filtered_df = df[
            (df["make"] == make) & (df["model"] == model) & (df["state"] == state)
        ]
        return filtered_df["sellingprice"].mean() if not filtered_df.empty else None

    mean_price = get_mean_price(car_company, model, state)

    # Display Results
    col1, col2 = st.columns(2)

    # Compute statistics
    def get_car_statistics(make, model, state):
        filtered_df = df[
            (df["make"] == make) & (df["model"] == model) & (df["state"] == state)
        ]
        if filtered_df.empty:
            return None, None, None, None, None
        mean_price = filtered_df["sellingprice"].mean()
        median_price = filtered_df["sellingprice"].median()
        min_price = filtered_df["sellingprice"].min()
        max_price = filtered_df["sellingprice"].max()
        count = len(filtered_df)
        return mean_price, median_price, min_price, max_price, count

    mean_price, median_price, min_price, max_price, count = get_car_statistics(
        car_company, model, state
    )

    # Display Results
    st.header("Comparative Analysis Result")
    col1, col2, col3 = st.columns(3)
    with col1:
        if mean_price:
            st.metric(
                label=f"Average Price of {car_company} {model} in {state}",
                value=f"${mean_price:,.2f}",
            )
        else:
            st.warning("No data available for the selected combination.")
    with col2:
        if median_price:
            st.metric(
                label=f"Median Price of {car_company} {model} in {state}",
                value=f"${median_price:,.2f}",
            )
    with col3:
        if count:
            st.metric(label=f"Total Listings", value=f"{count}")

    col4, col5, col_margin = st.columns([1, 1, 1])
    with col4:
        if min_price:
            st.metric(label="Minimum Price", value=f"${min_price:,.2f}")
    with col5:
        if max_price:
            st.metric(label="Maximum Price", value=f"${max_price:,.2f}")

    # Display table of matching cars
    filtered_df = comparative_analysis_df[
        (comparative_analysis_df["make"] == car_company)
        & (comparative_analysis_df["model"] == model)
        & (comparative_analysis_df["state"] == state)
    ].reset_index(drop=True)
    st.header("Matching Cars")
    st.dataframe(filtered_df)

    # Price Distribution Graph
    if not filtered_df.empty:
        st.header("Price Distribution of Selected Car in Selected State")
        fig = px.histogram(
            filtered_df,
            x="sellingprice",
            nbins=20,
            title=f"Price Distribution of {car_company} {model} in {state}",
        )
        st.plotly_chart(fig)

    # make a horizontal line
    st.markdown("---")

    # Show 5 expensive and least expensive cars
    if not filtered_df.empty:
        st.header("Top 5 Most Expensive & Least Expensive Listings")
        top_expensive = filtered_df.nlargest(5, "sellingprice").reset_index(drop=True)
        top_cheap = filtered_df.nsmallest(5, "sellingprice").reset_index(drop=True)
        st.subheader("Most Expensive Cars")
        st.dataframe(top_expensive)
        st.subheader("Least Expensive Cars")
        st.dataframe(top_cheap)

    st.markdown("---")

    # Multiple car comparison
    st.header("Multiple Cars Comparison (Table)")
    models = st.multiselect(
        "Select Car Models",
        comparative_analysis_df["model"].unique(),
        default=comparative_analysis_df["model"].unique()[:2],
    )

    # Filter data based on selected models
    if models:
        df_filtered = comparative_analysis_df[df["model"].isin(models)].reset_index(
            drop=True
        )
        st.header("Comparison Table")
        st.dataframe(df_filtered)

    st.markdown("---")

    # Dropdown for Selecting States to Compare
    st.header("Price Comparison Across States")
    selected_states = st.multiselect(
        "Select States for Comparison",
        df["state"].unique(),
        default=df["state"].unique()[:5],
    )

    # Filter Data Based on Selected States
    filtered_avg_price_df = comparative_analysis_df[
        comparative_analysis_df["state"].isin(selected_states)
    ]
    avg_price_df = (
        filtered_avg_price_df.groupby(["state", "model"])["sellingprice"]
        .mean()
        .reset_index()
    )

    show_custom_models = st.checkbox("Select Custom car Models")

    # Limit Number of Models for Better Visualization
    if show_custom_models:
        multi_select_models = st.multiselect(
            "Select Models to Display",
            avg_price_df["model"].unique(),
            default=avg_price_df["model"].unique()[:5],
        )
    else:
        multi_select_models = (
            avg_price_df["model"].value_counts().index[:10]
        )  # Top 10 most common models
    avg_price_df = avg_price_df[avg_price_df["model"].isin(multi_select_models)]

    # Bar Chart for Average Price Comparison
    avg_state_price_chart = px.bar(
        avg_price_df,
        x="model",
        y="sellingprice",
        color="state",
        barmode="group",  # Group bars for better comparison
        title="Average Car Prices Across Selected States",
        labels={
            "sellingprice": "Average Price ($)",
            "model": "Car Model",
            "state": "State",
        },
    )

    # Show the bar chart
    st.plotly_chart(avg_state_price_chart)

    # Line Chart for Price Trend Across States
    st.header("Price Trends Across States")
    fig3 = px.line(
        avg_price_df,
        x="model",
        y="sellingprice",
        color="state",
        markers=True,
        title="Price Trends for Selected Car Models Across States",
        labels={
            "sellingprice": "Average Price ($)",
            "model": "Car Model",
            "state": "State",
        },
    )

    # Show the line chart
    st.plotly_chart(fig3)

    st.markdown("---")

# Geographical Insights Page
elif page == "Geographical Insights":

    st.title("Geographical Price Insights")

    # Load location data
    location_data = pd.read_csv("location_data.csv")

    # Map Visualization
    st.subheader("Price Variation by Location")
    st.write("Map DataFrame columns:", location_data.columns.tolist())
    fig_map = px.scatter_mapbox(
        location_data,
        lat="Latitude",
        lon="Longitude",
        size="Average Price",
        hover_name="state",
        zoom=3,
        title="Car Price Distribution",
        mapbox_style="carto-positron",
    )
    st.plotly_chart(fig_map, use_container_width=True)

    st.markdown("---")

    # Display Location Data
    st.subheader("Location Data")

    # filter dataframe
    st.dataframe(location_data)

    st.markdown("---")

    # State-wise Price Distribution Bar Chart
    st.subheader("State-wise Price Distribution")
    state_price = df.groupby("state")["sellingprice"].mean().reset_index()
    fig_states_price_dist = px.bar(
        state_price, x="state", y="sellingprice", title="State-wise Price Distribution"
    )
    st.plotly_chart(fig_states_price_dist)

    st.markdown("---")

    st.title("Geographical Insights")

    def create_analysis_map(model_price_df):
        # Calculate state-level statistics
        state_stats = (
            model_price_df.groupby("state")
            .agg(
                avg_price=("sellingprice", "mean"),
                max_price=("sellingprice", "max"),
                listings_count=("sellingprice", "count"),
            )
            .reset_index()
            .sort_values("avg_price", ascending=False)
        )

        if state_stats.empty:
            return None, None

        # Find states with highest averages and absolute max prices
        max_avg_state = state_stats.iloc[0]
        max_max_state = state_stats.loc[state_stats["max_price"].idxmax()]

        # Create base map
        m = folium.Map(location=[37.0902, -95.7129], zoom_start=4)

        # Add markers for all states with listings
        for idx, row in state_stats.iterrows():
            state_data = location_data[location_data["state"] == row["state"]]
            if not state_data.empty:
                lat = state_data["Latitude"].values[0]
                lon = state_data["Longitude"].values[0]

                # Marker color logic
                is_highest_avg = row["state"] == max_avg_state["state"]
                is_highest_max = row["state"] == max_max_state["state"]
                color = (
                    "red" if is_highest_avg else "green" if is_highest_max else "blue"
                )

                popup_html = f"""
                    <b>State:</b> {row['state']}<br>
                    <b>Avg Price:</b> ${row['avg_price']:,.0f}<br>
                    <b>Highest Price:</b> ${row['max_price']:,.0f}<br>
                    <b>Listings:</b> {row['listings_count']:,}
                """

                folium.Marker(
                    location=[lat, lon],
                    popup=folium.Popup(popup_html, max_width=250),
                    icon=folium.Icon(color=color, icon="info-sign"),
                ).add_to(m)

        # Center map on highest average state
        if not state_stats.empty:
            center_state = location_data[
                location_data["state"] == max_avg_state["state"]
            ]
            if not center_state.empty:
                m.location = [
                    center_state["Latitude"].values[0],
                    center_state["Longitude"].values[0],
                ]
                m.zoom_start = 6

        return m, state_stats

    # Model selection and main logic
    try:
        col1, col2 = st.columns(2)
        with col1:
            selected_make = st.selectbox(
                "Select make : ", df["make"].unique(), key="make_select_geo"
            )
        with col2:
            selected_car = st.selectbox(
                "Select a car model :",
                df[df["make"] == selected_make]["model"].unique(),
                key="model_select_geo",
            )
        model_price_df = df[df["model"] == selected_car]

        if not model_price_df.empty:
            # Create map and get stats
            m, state_stats = create_analysis_map(model_price_df)

            if m:
                folium_static(m, width=1000, height=600)

                st.markdown("---")

                # Calculate overall statistics
                most_common_color = model_price_df["color"].mode()[0]
                avg_odometer = model_price_df["odometer"].mean()
                total_listings = len(model_price_df)
                most_listings_state = state_stats.loc[
                    state_stats["listings_count"].idxmax()
                ]
                max_max_state = state_stats.loc[state_stats["max_price"].idxmax()]

                st.subheader(f"Market Summary for {selected_car}")
                st.write(
                    f"""
                **Key Insights:**
                - Highest average price: **{state_stats.iloc[0]['state']}** (${state_stats.iloc[0]['avg_price']:,.0f})
                - Highest single price: **{max_max_state['state']}** (${max_max_state['max_price']:,.0f})
                - Most listings: **{most_listings_state['state']}** ({most_listings_state['listings_count']:,} vehicles)
                - Most common color: **{most_common_color}**
                - Average mileage: **{avg_odometer:,.0f}** miles
                - Total listings nationwide: **{total_listings:,}**
                """
                )

                # Display formatted state statistics
                st.dataframe(
                    state_stats[["state", "avg_price", "max_price", "listings_count"]]
                    .sort_values("avg_price", ascending=False)
                    .reset_index(drop=True)
                    .style.format(
                        {
                            "avg_price": "${:,.0f}",
                            "max_price": "${:,.0f}",
                            "listings_count": "{:,}",
                        }
                    ),
                    height=300,
                    use_container_width=True,
                )
            else:
                st.warning("No geographical data available for this model")
        else:
            st.warning("No listings found for the selected model")
    except KeyError:
        st.error("No model data available for analysis")


elif page == "Car Sale Price Prediction":

    with gzip.open("cleaned_upper_cars.csv.gz", "rt") as f:
        df = pd.read_csv(f)
    df.columns = df.columns.str.strip().str.lower()
    st.title("Car Sale Price Prediction")

    col1, col2 = st.columns(2)
    col3, col4 = st.columns(2)
    col5, col6 = st.columns(2)
    col7, col8 = st.columns(2)
    col9, col10 = st.columns(2)

    # selection follows make > model > trim > body > color dependency

    with col1:
        make = st.selectbox("Select Make", df["make"].unique())
    with col2:
        if make:
            models = df[df["make"] == make]["model"].unique()
            model_name = st.selectbox("Select Model", models)
        else:
            model_name = st.selectbox("Select Model", df["model"].unique())

    with col3:
        if make and model_name:
            trims = df[(df["make"] == make) & (df["model"] == model_name)][
                "trim"
            ].unique()
            trim = st.selectbox("Select Trim", trims)
        else:
            trim = st.selectbox("Select Trim", df["trim"].unique())
    with col4:
        if make and model_name and trim:
            bodies = df[
                (df["make"] == make)
                & (df["model"] == model_name)
                & (df["trim"] == trim)
            ]["body_mapped"].unique()
            body = st.selectbox("Select Body Type", bodies)
        else:
            body = st.selectbox("Select Body Type", df["body"].unique())

    with col5:
        transmission = st.selectbox("Select Transmission", df["transmission"].unique())
    with col6:
        car_age = st.number_input("Car Age (years)", min_value=0, max_value=21, step=1)
        car_age += 1
    with col7:
        if make and model_name and trim and body:
            colors = df[
                (df["make"] == make)
                & (df["model"] == model_name)
                & (df["trim"] == trim)
                & (df["body_mapped"] == body)
            ]["color"].unique()
            color = st.selectbox("Select Color", colors)
        else:
            color = st.selectbox("Select Color", df["color"].unique())

    with col8:
        odometer = st.number_input(
            "Select Odometer", min_value=0, max_value=500000, step=1000
        )
        odometer_level = odometer // 5000

    with col9:

        condition = st.slider("Condition", 1, 49, step=1, value=25)

        col1, col2, col3 = st.columns([3, 1, 3])
        with col1:
            st.write("⬅️ Low(Bad Condition)")
        with col3:
            st.markdown("High(Good Condition) ➡️")

    with col10:
        state = st.selectbox("Select State", df["state"].unique())
        state = state.lower()

    sale_year = datetime.datetime.today().year - car_age

    # Load frequency encoding
    with open("label_encodings.json", "r") as f:
        frequency_encoded_dict = json.load(f)

    # Handle missing values in encoding (replace missing with 'Other')
    encoded_model = frequency_encoded_dict["model"][model_name]
    encoded_trim = frequency_encoded_dict["trim"][trim]

    encoded_data = [
        condition,
        car_age,
        odometer_level,
        frequency_encoded_dict["make"][make],
        encoded_model,
        encoded_trim,
        frequency_encoded_dict["body"][body],
        frequency_encoded_dict["transmission"][transmission],
        frequency_encoded_dict["color"][color],
        frequency_encoded_dict["state"][state],
    ]

    # Function to get latest CPI
    def get_used_cars_cpi():
        today = datetime.datetime.today()
        start = today - datetime.timedelta(days=365)  # Fetch last year's data
        cpi_data = web.DataReader("CUSR0000SETA02", "fred", start, today)
        return cpi_data.iloc[-1].values[0]

    # Predict Price
    if st.button("Predict Price"):
        # Load trained model
        trained_model = joblib.load("stacked_model.pkl")
        prediction = trained_model.predict([encoded_data])

        adj_sellingprice_2015_log = prediction
        adj_sellingprice = np.expm1(adj_sellingprice_2015_log)

        # Get current CPI
        BASE_YEAR_CPI = 144.875
        current_cpi = get_used_cars_cpi()

        # Adjust for inflation
        inflation_adjusted_price = adj_sellingprice * (current_cpi / BASE_YEAR_CPI)

        # Load listing counts
        with open("listings_count.json", "r") as f:
            listings_count_dict = json.load(f)

        # Get listing count for the selected model
        listing_count = listings_count_dict.get(
            model_name, 1
        )  # Default to 1 if not found

        # Apply market adjustment (reduce price by 0.5% per 100 listings)
        supply_adjustment = 1 - (0.005 * (listing_count / 1000))
        supply_adjustment = max(
            0.7, supply_adjustment
        )  # Prevent excessive discounting (min 70% price)

        # Final adjusted price
        final_selling_price = inflation_adjusted_price * supply_adjustment

        # Display result
        st.info(f"Predicted Final Selling Price: ${inflation_adjusted_price[0]:,.0f}")

elif page == "User's Guide":
    st.title("User's Guide")
    st.subheader("How to Use the Dashboard")
    st.write(
        """
        1. **Car Sale Price Prediction**: Input car details to predict the selling price based on historical data.
        2. **Comparative Analysis**: Compare different car models and states to find the best deals.
        3. **Geographical Insights**: Visualize car prices across different states and get insights into geographical trends.
    """
    )

    st.markdown("---")

    # Detailed and technical guide
    st.header("Detailed Guide")
    st.write(
        """
         - **Car Sale Price Prediction**:
            - You can input various car attributes to predict the selling price.
            - The model uses historical data to make predictions based on your inputs.
        - **Comparative Analysis**:
            - This section allows you to compare different car models and states.
            - You can select a car make, model, and state to view average prices and other statistics.
            - The data is filtered based on your selections, and the results are displayed in a table format.
             - Comparative analysis stats includes:
                - Average price
                - Median price
                - Minimum and maximum prices
                - Total listings
            - You can also view the price distribution of selected cars in a histogram format.
            - Expensive and least expensive cars are displayed in a table format.
            - Multiple Car Comparison :
              - You can select multiple car models to compare their prices and features.
              - The comparison is displayed in a table format for easy analysis.
            - Price Comparison Across States:
              - You can select multiple states to compare average car prices.
              - The bar chart displays the average price of selected car models across different states.
              - You can also view the line chart to see price trends for selected car models across states.
        - **Geographical Insights**:
            - The map visualization shows the average car prices across different states.
            - Markers are color-coded based on the average price of cars in each state.
            - States with higher average prices are highlighted in red.
            - States with higher maximum prices are highlighted in green.
            - The map provides a visual representation of car prices across the country.
            - You can hover over the markers to see detailed information about each state.
            - The map is centered on the state with the highest average price.
               """
    )

    st.markdown("---")

    st.subheader("Data Sources")
    st.write(
        """
        - The data used in this dashboard is sourced from Kaggle.
        - The model predictions are based on historical data and may vary based on market conditions.
    """
    )
