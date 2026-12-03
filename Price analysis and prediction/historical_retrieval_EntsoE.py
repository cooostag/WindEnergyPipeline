import requests
import xmltodict
import json
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import date, datetime, timedelta

import os
from dotenv import load_dotenv

load_dotenv()

ENTSOE_API_TOKEN = os.getenv("ENTSOE_API_TOKEN")

if not ENTSOE_API_TOKEN:
    raise RuntimeError("ENTSOE_API_TOKEN is not configured")

start_date_ = str("202610282300")
# date.today() - timedelta(days=1))
end_date_ = str("202610292300")
# date.today()
bidding_zone = "10Y1001A1001A82H"

def get_historical_DA_prices (start_date, end_date, bidding_zone, api_token ) :

#extract
    params = {
        "periodStart": start_date,
        "periodEnd": end_date,
        "classificationSequence_AttributeInstanceComponent.position": "1",
        "in_Domain": bidding_zone,
        "out_Domain": bidding_zone,
        "documentType": "A44",
        "securityToken": api_token,
        #remove it here!


    }
    base_url = "https://web-api.tp.entsoe.eu/api?"

    # extract raw data
    response = requests.get(base_url, params=params)
    response.raise_for_status()

    #transform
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



    return prices


#test_data = get_historical_DA_prices(start_date_, end_date_, bidding_zone)


#for loop over 3 years divided in periods of 3 monhts using the datetime library and transofrming the date into the right str format every time
#then upload

histo_start_1h = date(year= 2025, month= 9, day = 1)
histo_end_1h = date(year= 2025, month= 10, day= 1)
histo_start_15min = date(year= 2025, month= 9, day= 1)
histo_end_15min = date(year= 2025, month= 10, day= 29)

def generate_chunks(start_date, end_date, months=3):
    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)

    chunks = []
    current = start

    while current < end:
        next_date = min(current + pd.DateOffset(months=months), end)
        chunks.append((current.date(), next_date.date()))
        current = next_date

    return chunks

chunks_1h = generate_chunks(
    histo_start_1h,
    histo_end_1h,
    months=3
)
chunks_15min = generate_chunks(
    histo_start_15min,
    histo_end_15min,
    months=3
)

all_prices = []

for start, end in chunks_15min:
    #print(start, "->", end)
    start_histo_date = start.strftime("%Y%m%d") + "2300"
    end_histo_date = end.strftime("%Y%m%d") + "2300"

    data = get_historical_DA_prices(start_histo_date, end_histo_date, bidding_zone, ENTSOE_API_TOKEN)
    all_prices.append(data)

histo_prices = pd.concat(all_prices, ignore_index=True)

histo_prices.to_csv("historical_DA_prices_15min.csv", index=False)

print ("test")