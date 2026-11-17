# import wind data for 3 locations in the north germany
#import solar data for 3 locations in the south of Germany

#do a multiple linear regression
#do a LASSO regression

#adusti the weather import function to historcal API
import pandas as pd
import requests
from datetime import datetime, date, timedelta
from DataClasses import HistWeatherForecast
import requests_cache
from retry_requests import retry

df = pd.DataFrame()


# url_ = "https://api.open-meteo.com/v1/forecast?latitude=53.5&longitude=9.9&minutely_15=wind_speed_80m,temperature_2m,precipitation&forecast_minutely_15=192&past_minutely_15=192&timezone=Europe%2FBerlin"


def get_hist_hourly_weather(latitude_: float = 0, longitude_ : float = 0, resolution_: str = "hourly", start_date_ :date = None, end_date_ : date = None, ) -> pd.DataFrame:
    #E:extract
    url = "https://historical-forecast-api.open-meteo.com/v1/forecast"

    RESOLUTIONS = {
        "hourly": {
            "key": "hourly",
            "variables": ["wind_speed_100m", "wind_direction_100m", "shortwave_radiation",
                          "cloud_cover", "temperature_2m"],
        },
        "15min": {
            "key": "minutely_15",
            "variables": ["wind_speed_80m", "wind_direction_80m", "shortwave_radiation",
                          "cloud_cover", "temperature_2m"],
        },
    }

    cfg = RESOLUTIONS[resolution_]

    params= {
        "latitude" : latitude_,
        "longitude": longitude_,
        "start_date": start_date_,
        "end_date": end_date_,
        cfg["key"]: cfg["variables"],
	    "models": "best_match",
        "timeformat" :"unixtime"
    }

    #response = requests.get(url, params = params)
    response = session.get(url, params=params)
    response.raise_for_status()

    #T:transform
    data = response.json()

    #separate the observables timeseries into a dataframe and set the time as index
    df=pd.DataFrame(data[cfg["key"]])

    df["time"] = pd.to_datetime(df["time"], unit="s", utc=True)
    df = df.set_index("time")

    #L:Load into final data object

    hist_weather_forecast = HistWeatherForecast(
        data = df,
        latitude = data["latitude"],
        longitude = data["longitude"],
        elevation = data["elevation"],
        timezone = data["timezone"]
    )
    return hist_weather_forecast

lati_husum= 54.4858
longi_husum = 9.0524
lati_cuxhaven = 53.86
longi_cuxhaven = 8.69
lati_rostock = 54.09
longi_rostock= 12.14

#Solar

lati_freiburg = 47.999
longi_freiburg = 7.842

lati_stutt = 48.775
longi_stutt= 9.182

#48.137	11.576

lati_muc = 48.137
longi_muc = 11.576






start_date__ = date (2026,4,1)
end_date__= date (2026,11,1)
resolution :str = "15min"

# a cache session is a temporary phisical save in local memory of an API response
cache_session = requests_cache.CachedSession(".cache", expire_after=3600)
session = retry(cache_session, retries=5, backoff_factor=0.2)

hist_forecast_husum_15min = get_hist_hourly_weather(lati_husum,longi_husum, resolution, start_date__ , end_date__)
hist_forecast_husum_15min.data.to_csv("husum_hist_forecast_15min_b2.csv")

print ("test")

hist_forecast_freiburg_15min = get_hist_hourly_weather(lati_freiburg,longi_freiburg, resolution, start_date__ , end_date__)
hist_forecast_freiburg_15min.data.to_csv("freiburg_hist_forecast_15min_b2.csv")

print ("test")



#hist_forecast_husum = get_hist_hourly_weather(lati_husum,longi_husum, start_date__ , end_date__)
#hist_forecast_husum.data.to_csv("husum_hist_forecast_final.csv")

#hist_forecast_cuxhaven = get_hist_hourly_weather(lati_cuxhaven,longi_cuxhaven, start_date__ , end_date__)
#hist_forecast_cuxhaven.data.to_csv("cuxhaven_hist_forecast_final.csv")

#hist_forecast_rostock = get_hist_hourly_weather(lati_rostock,longi_rostock, start_date__ , end_date__)
#hist_forecast_rostock.data.to_csv("rostock_hist_forecast.csv")

#hist_forecast_freiburg = get_hist_hourly_weather(lati_freiburg,longi_freiburg, start_date__ , end_date__)
#hist_forecast_freiburg.data.to_csv("freiburg_hist_forecast.csv")

#hist_forecast_stutt = get_hist_hourly_weather(lati_stutt,longi_stutt, start_date__ , end_date__)
#hist_forecast_stutt.data.to_csv("stuttgart_hist_forecast.csv")

#hist_forecast_muc = get_hist_hourly_weather(lati_muc,longi_muc, start_date__ , end_date__)
#hist_forecast_muc.data.to_csv("muenchen_hist_forecast.csv")


print("done")
#wind historical hourly import works fine
#saved into a csv, remember to change name if change location!
#repeat for other 3 locations in Northern Germany