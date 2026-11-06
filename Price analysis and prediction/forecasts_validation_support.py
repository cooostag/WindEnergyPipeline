import pandas as pd
import numpy as np

def load_weather_data(file_path):
    df = pd.read_csv(file_path)

    df["time"] = pd.to_datetime(
        df["time"],
        utc=True
    )

    return df

def validate_weather_data(df):


    print("Shape:", df.shape)
    print("Duplicates:", df["time"].duplicated().sum())
    print("Missing values:\n", df.isna().sum())
    print("Date range:", df["time"].min(),
          "to", df["time"].max())

    print("Time differences:\n",
          df["time"].diff().value_counts().head())

    print("Data types:\n", df.dtypes)


def validate_solar_data(df, radiation_col):

    print("Negative radiation values:",
          (df[radiation_col] < 0).sum())

    print("Maximum radiation:",
          df[radiation_col].max())



def load_weather_location(file_path, variable, new_name):

    df = pd.read_csv(file_path)

    df["time"] = pd.to_datetime(
        df["time"], utc=True
    )

    df = df[["time", variable]]

    df = df.rename(columns={
        variable: new_name
    })

    df = df.set_index("time").sort_index()

    return df

# 2. Combine all weather locations
# --------------------------------------------------

def combine_weather_data(location_files):

    weather_frames = []

    for file_path, variable, name in location_files:

        df = load_weather_location(
            file_path,
            variable,
            name
        )

        weather_frames.append(df)

    # Combine using timestamps as reference
    # Outer join preserves all available timestamps
    weather_data = pd.concat(
        weather_frames,
        axis=1,
        join="outer"
    )

    weather_data = weather_data.sort_index()

    return weather_data
