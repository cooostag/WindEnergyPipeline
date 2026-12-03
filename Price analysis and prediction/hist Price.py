#structuring

# 1. get prices for 2/3 years in the past
# 2. get relevant weather parameters as well: which parameters to consider from literature?
# 3. establish which type of statistical analysis to do?
# 4. In particular, establish if there is any correlation with prices and weather / other dimension?

# 5. based on correlation try to create a multiple regression algorithm to predict price of tomorrow
# 6. run algorithm and check how goof prices can be predicted

#Get history of prices
from datetime import datetime, date, timedelta
import requests
import xmltodict
import json
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

import sys
from pathlib import Path

import os
from dotenv import load_dotenv

load_dotenv()

ENTSOE_API_TOKEN = os.getenv("ENTSOE_API_TOKEN")

if not ENTSOE_API_TOKEN:
    raise RuntimeError("ENTSOE_API_TOKEN is not configured")

# Add the parent directory to Python's module search path
parent_dir = Path(__file__).resolve().parent.parent
sys.path.append(str(parent_dir))

from ImportWeather import get_target_day_weather


#import weather for same time period and plot on same graph?
todays_weather_ =     tomorrow = pd.Timestamp.today().normalize()
target_days_weather = get_target_day_weather(todays_weather_)

weather_data = target_days_weather.data.copy()
weather_data.index = weather_data.index.tz_convert("UTC")

print ("test")


#write a function that gives as an input the different parameters for the API function
start_date = str("202610282300")
        #date.today() - timedelta(days=1))
end_date = str("202610292300")
#date.today()
bidding_zone= "10Y1001A1001A82H"

params= {
    "periodStart": start_date,
    "periodEnd": end_date,
    "classificationSequence_AttributeInstanceComponent.position" : "1",
    "in_Domain" : bidding_zone,
    "out_Domain" : bidding_zone,
    "documentType" : "A44",
    "securityToken" : ENTSOE_API_TOKEN

}
base_url= "https://web-api.tp.entsoe.eu/api?"
classification_attribute = "classificationSequence_AttributeInstanceComponent.position=1" # this =1 for EPEX DE-LU prices or =2 for EXAA DE-LU prices
#document_type = "A44"

#extract raw data
response = requests.get(base_url, params=  params )
response.raise_for_status()

# transform
# convert XML to a Python dictionary
data = xmltodict.parse(response.text)

# Convert the dictionary to a JSON string
price_json = json.dumps(data, indent=2)

# Navigate to the relevant part of the response
document = data["Publication_MarketDocument"]
time_series = document["TimeSeries"]

# Handle one or multiple time series
if isinstance(time_series, dict):
    time_series = [time_series]

rows = []

for series in time_series:
    period = series["Period"]
    start = pd.Timestamp(period["timeInterval"]["start"])
    resolution = period["resolution"]

    # Convert ENTSO-E resolution to a pandas frequency
    frequency = {
        "PT60M": "1h",
        "PT15M": "15min",
    }[resolution]

    points = period["Point"]

    # Handle a response containing only one point
    if isinstance(points, dict):
        points = [points]

    for point in points:
        position = int(point["position"])

        timestamp = start + (position - 1) * pd.Timedelta(frequency)

        rows.append({
            "timestamp_utc": timestamp,
            "price_eur_mwh": float(point["price.amount"])
        })

prices = pd.DataFrame(rows)
prices = prices.sort_values("timestamp_utc").reset_index(drop=True)

print(prices.head())
print(prices.info())

#plot the daily prices

fig, ax1 = plt.subplots(figsize=(12, 5))

# First y-axis: electricity prices
line1 = ax1.plot(
    prices["timestamp_utc"],
    prices["price_eur_mwh"],
    label="Electricity price",
    linewidth=1
)

ax1.set_xlabel("Time (UTC)")
ax1.set_ylabel("Price (€/MWh)")
ax1.tick_params(axis="y")

# Second y-axis: weather
ax2 = ax1.twinx()

line2 = ax2.plot(
    weather_data.index,
    weather_data["wind_speed_80m"],
    label="Wind speed",
    linewidth=1,
    color="tab:orange"
)

ax2.set_ylabel("Wind speed (m/s)")

# Combine legends from both axes
lines = line1 + line2
labels = [line.get_label() for line in lines]
ax1.legend(lines, labels, loc="upper left")

# Automatic date formatting
ax1.xaxis.set_major_locator(mdates.AutoDateLocator())
ax1.xaxis.set_major_formatter(
    mdates.ConciseDateFormatter(ax1.xaxis.get_major_locator())
)

ax1.set_title("Electricity Prices and Wind Speed")
ax1.grid(True, alpha=0.3)

fig.tight_layout()
plt.show()




print ("test")
#https://web-api.tp.entsoe.eu/api?documentType=A44&in_Domain=10Y1001A1001A82H&out_Domain=10Y1001A1001A82H&periodStart=202410282300&periodEnd=202410292359&classificationSequence_AttributeInstanceComponent.position=1