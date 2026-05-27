import pandas as pd

def load_sensor_data(file_path, param_config):
    df = pd.read_csv(file_path, low_memory=False)

    df["ts"] = pd.to_datetime(df["ts"], errors="coerce")
    df = df.dropna(subset=["ts"]).sort_values("ts")

    column = param_config["column"]
    valid_column = param_config.get("valid_column")
    plot_column = param_config["plot_column"]

    if column not in df.columns:
        raise ValueError(f"{column} column not found in this sensor file.")

    if valid_column and valid_column in df.columns:
        df = df[df[valid_column] == 1]

    df = df.sort_values("ts").copy()
    df[plot_column] = df[column]

    df["time_gap_minutes"] = df["ts"].diff().dt.total_seconds() / 60
    gap_threshold_minutes = param_config.get("gap_threshold_minutes", 5)

    df.loc[df["time_gap_minutes"] > gap_threshold_minutes, plot_column] = None

    return df


def find_peak_low(df, param_config):
    column = param_config["column"]

    peak_index = df[column].idxmax()
    peak_time = df.loc[peak_index, "ts"]
    peak_value = df.loc[peak_index, column]

    low_index = df[column].idxmin()
    low_time = df.loc[low_index, "ts"]
    low_value = df.loc[low_index, column]

    return peak_time, peak_value, low_time, low_value