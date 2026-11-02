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


def get_hist_hourly_weather(latitude_: float = 0, longitude_ : float = 0, start_date_ :date = None, end_date_ : date = None) -> pd.DataFrame:
    #E:extract
    url = "https://historical-forecast-api.open-meteo.com/v1/forecast"
    params= {
        "latitude" : latitude_,
        "longitude": longitude_,
        "start_date": start_date_,
        "end_date": end_date_,
        "hourly" : ["wind_speed_100m", "wind_direction_100m"],
	    "models": "best_match",
        "timeformat" :"unixtime"
    }

    #response = requests.get(url, params = params)
    response = session.get(url, params=params)
    response.raise_for_status()

    #T:transform
    data = response.json()

    #separate the observables timeseries into a dataframe and set the time as index
    df=pd.DataFrame(data["hourly"])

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

start_date__ = date (2024,1,1)
end_date__= date (2024,2,1)

cache_session = requests_cache.CachedSession(".cache", expire_after=3600)
session = retry(cache_session, retries=5, backoff_factor=0.2)

#hist_forecast_husum = get_hist_hourly_weather(lati_husum,longi_husum, start_date__ , end_date__)
#hist_forecast_husum.data.to_csv("husum_hist_forecast.csv")


hist_forecast_cuxhaven = get_hist_hourly_weather(lati_cuxhaven,longi_cuxhaven, start_date__ , end_date__)
hist_forecast_cuxhaven.data.to_csv("cuxhaven_hist_forecast.csv")

hist_forecast_rostock = get_hist_hourly_weather(lati_rostock,longi_rostock, start_date__ , end_date__)
hist_forecast_rostock.data.to_csv("rostock_hist_forecast.csv")


print("done")
#wind historical hourly import works fine
#saved into a csv, remember to change name if change location!
#repeat for other 3 locations in Northern Germany