# Diurnal Profile
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import welch
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.stattools import acf




# only one sensor one room one site one day group
def plot_diurnal_profile(processed_path, site, sensor_choice, param_config):
    name = param_config["name"]
    column = param_config["column"]
    unit = param_config["unit"]
    valid_column = param_config.get("valid_column")

    site_path = processed_path / site
    all_sensor_files = sorted(site_path.glob(f"*/*{sensor_choice}"))

    if not all_sensor_files:
        print(f"No files found for sensor: {sensor_choice}")
        return

    all_data = []

    for file in all_sensor_files:
        temp_df = pd.read_csv(file, low_memory=False)

        if column not in temp_df.columns:
            continue

        temp_df["ts"] = pd.to_datetime(temp_df["ts"], errors="coerce")
        temp_df = temp_df.dropna(subset=["ts"])

        if valid_column and valid_column in temp_df.columns:
            temp_df = temp_df[temp_df[valid_column] == 1]

        temp_df = temp_df[["ts", column]].dropna()
        all_data.append(temp_df)

    if not all_data:
        print(f"No valid data found for {name}.")
        return

    combined_df = pd.concat(all_data, ignore_index=True)

    combined_df["hour"] = combined_df["ts"].dt.hour

    hourly_stats = combined_df.groupby("hour")[column].agg(
        mean="mean",
        std="std",
        count="count"
    ).reset_index()

    hourly_stats["ci95"] = 1.96 * hourly_stats["std"] / (hourly_stats["count"] ** 0.5)

    # Confidence interval lower and upper bounds
    hourly_stats["ci_lower"] = hourly_stats["mean"] - hourly_stats["ci95"]
    hourly_stats["ci_upper"] = hourly_stats["mean"] + hourly_stats["ci95"]

    # Smooth only for visual presentation
    hourly_stats["mean_smooth"] = hourly_stats["mean"].rolling(
        window=3,
        center=True,
        min_periods=1
    ).mean()

    hourly_stats["ci_lower_smooth"] = hourly_stats["ci_lower"].rolling(
        window=3,
        center=True,
        min_periods=1
    ).mean()

    hourly_stats["ci_upper_smooth"] = hourly_stats["ci_upper"].rolling(
        window=3,
        center=True,
        min_periods=1
    ).mean()

    plt.figure(figsize=(10, 5))

    # Plot confidence interval FIRST so it stays behind the mean line
    plt.fill_between(
        hourly_stats["hour"],
        hourly_stats["ci_lower_smooth"],
        hourly_stats["ci_upper_smooth"],
        color="black",
        alpha=0.5,
        label="95% confidence interval"
    )

    # Plot mean line AFTER confidence interval
    plt.plot(
        hourly_stats["hour"],
        hourly_stats["mean_smooth"],
        marker="o",
        markersize=5,
        color="red",
        linewidth=2.2,
        alpha=0.45,
        label=f"Mean {name}"
    )


    for threshold_value, threshold_label in param_config["thresholds"]:
        plt.axhline(
            threshold_value,
            linestyle="--",
            linewidth=1.3,
            label=threshold_label
    )

    plt.title(f"Mean Diurnal Profile of {name}\nSite {site} | Sensor {sensor_choice}")
    plt.xlabel("Hour of day")
    plt.ylabel(f"{name} concentration ({unit})")
    plt.xticks(range(0, 24))
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.show()


def plot_diurnal_profile_by_building_type(processed_path, param_config):
    # This function can be implemented similarly to plot_diurnal_profile but with an additional grouping by building type

    BUILDING_GROUPS = {

    "Apartment": [
        "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"
    ],

    "Household": [
        "H1", "H2", "H3", "H4", "H5", "H6", "H7", "H8", "H9", "H10", "H11", "H12", "H13"
    ],

    "Classroom": [
        "C1", "C2"
    ],

    "Food Canteen": [
        "F1", "F2"
    ],

    "Research Lab": [
        "R1", "R2", "R3", "R4", "R5"
    ]
}

    name = param_config["name"]
    column = param_config["column"]
    unit = param_config["unit"]
    valid_column = param_config.get("valid_column")

    plt.figure(figsize=(10, 5))

    for building_type, sites in BUILDING_GROUPS.items():

        all_data = []

        for site in sites:
            site_path = processed_path / site

            if not site_path.exists():
                continue

            all_files = sorted(site_path.glob("*/*.csv"))

            for file in all_files:
                temp_df = pd.read_csv(file, low_memory=False)

                if column not in temp_df.columns:
                    continue

                temp_df["ts"] = pd.to_datetime(temp_df["ts"], errors="coerce")
                temp_df = temp_df.dropna(subset=["ts"])

                if valid_column and valid_column in temp_df.columns:
                    temp_df = temp_df[temp_df[valid_column] == 1]

                temp_df = temp_df[["ts", column]].dropna()
                all_data.append(temp_df)

        if not all_data:
            print(f"No data found for {building_type}")
            continue

        combined_df = pd.concat(all_data, ignore_index=True)
        combined_df["hour"] = combined_df["ts"].dt.hour

        hourly_stats = combined_df.groupby("hour")[column].agg(
            mean="mean",
            std="std",
            count="count"
        ).reset_index()

        hourly_stats["ci95"] = 1.96 * hourly_stats["std"] / (hourly_stats["count"] ** 0.5)

        hourly_stats["mean_smooth"] = hourly_stats["mean"].rolling(
            window=3,
            center=True,
            min_periods=1
        ).mean()

        plt.plot(
            hourly_stats["hour"],
            hourly_stats["mean_smooth"],
            marker="o",
            linewidth=2,
            label=building_type
        )

        plt.fill_between(
            hourly_stats["hour"],
            hourly_stats["mean"] - hourly_stats["ci95"],
            hourly_stats["mean"] + hourly_stats["ci95"],
            alpha=0.15
        )

    for threshold_value, threshold_label in param_config["thresholds"]:
        plt.axhline(
            threshold_value,
            linestyle="--",
            linewidth=1.3,
            label=threshold_label
    )

    plt.title(f"Mean Diurnal Profile of {name} by Building Type")
    plt.xlabel("Hour of day")
    plt.ylabel(f"{name} concentration ({unit})")
    plt.xticks(range(0, 24))
    plt.grid(True, alpha=0.35)
    plt.legend()
    plt.tight_layout()
    plt.show()
    

# PSD (Power Spectral Density)
def plot_psd(processed_path, site, sensor_choice, param_config):
    name = param_config["name"]
    column = param_config["column"]
    valid_column = param_config.get("valid_column")

    site_path = processed_path / site
    all_sensor_files = sorted(site_path.glob(f"*/*{sensor_choice}"))

    all_data = []

    for file in all_sensor_files:
        temp_df = pd.read_csv(file, low_memory=False)

        if column not in temp_df.columns:
            continue

        temp_df["ts"] = pd.to_datetime(temp_df["ts"], errors="coerce")
        temp_df = temp_df.dropna(subset=["ts"])

        if valid_column and valid_column in temp_df.columns:
            temp_df = temp_df[temp_df[valid_column] == 1]

        temp_df = temp_df[["ts", column]].dropna()
        all_data.append(temp_df)

    if not all_data:
        print(f"No valid data found for PSD of {name}.")
        return

    combined_df = pd.concat(all_data, ignore_index=True).sort_values("ts")

    ts_df = combined_df.set_index("ts")[[column]].resample("1min").mean()
    ts_df[column] = ts_df[column].interpolate(limit=5)
    ts_df = ts_df.dropna()

    values = ts_df[column].values
    values = values - np.mean(values)

    fs = 1 / 60  # 1 sample per minute

    frequencies, power = welch(
        values,
        fs=fs,
        #nperseg=min(1024, len(values))
        nperseg=min(1536, len(values))
    )

    nonzero = frequencies > 0
    frequencies = frequencies[nonzero]
    power = power[nonzero]

    period_hours = 1 / frequencies / 3600

    valid_periods = (period_hours > 0) & (period_hours <= 72)

    plt.figure(figsize=(10, 5))
    plt.plot(period_hours[valid_periods], power[valid_periods], linewidth=1.8)

    plt.xlabel("Period (hours)")
    plt.ylabel("Power")
    plt.title(f"Power Spectral Density of {name}\nSite {site} | Sensor {sensor_choice}")

    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

    peak_idx = np.argmax(power)
    dominant_period_hours = 1 / frequencies[peak_idx] / 3600

    print(f"\nPSD result for {name}:")
    print(f"Dominant repeating period: {dominant_period_hours:.2f} hours")

    if 20 <= dominant_period_hours <= 28:
        print("Interpretation: clear daily periodicity, likely linked to occupancy cycles.")
    else:
        print("Interpretation: no strong daily periodicity; signal may be more random/event-driven.")


def plot_stl_decomposition(processed_path, site, sensor_choice, param_config):
    name = param_config["name"]
    column = param_config["column"]
    valid_column = param_config.get("valid_column")

    site_path = processed_path / site
    all_sensor_files = sorted(site_path.glob(f"*/*{sensor_choice}"))

    all_data = []

    for file in all_sensor_files:
        temp_df = pd.read_csv(file, low_memory=False)

        if column not in temp_df.columns:
            continue

        temp_df["ts"] = pd.to_datetime(temp_df["ts"], errors="coerce")
        temp_df = temp_df.dropna(subset=["ts"])

        if valid_column and valid_column in temp_df.columns:
            temp_df = temp_df[temp_df[valid_column] == 1]

        temp_df = temp_df[["ts", column]].dropna()
        all_data.append(temp_df)

    if not all_data:
        print(f"No valid data found for STL decomposition of {name}.")
        return

    combined_df = pd.concat(all_data, ignore_index=True).sort_values("ts")

    ts_df = (
        combined_df
        .set_index("ts")[[column]]
        .resample("1min")
        .mean()
        .interpolate(limit=5)
        .dropna()
    )

    # Use only first 7 days to keep STL fast and readable
    #ts_df = ts_df.iloc[:7 * 24 * 60]

    if len(ts_df) < 1440 * 2:
        print("Not enough data for STL decomposition.")
        return

    stl = STL(
        ts_df[column],
        period=1440,   # 1440 minutes = 24 hours
        robust=True
    )

    result = stl.fit()

    seasonal_strength = max(
        0,
        1 - (result.resid.var() / (result.resid + result.seasonal).var())
    )

    fig = result.plot()
    fig.set_size_inches(10, 7)
    fig.suptitle(
        f"STL Decomposition of {name}\nSite {site} | Sensor {sensor_choice}",
        fontsize=12,
        fontweight="bold"
    )
    plt.tight_layout()
    plt.show()

    print(f"\nSTL result for {name}:")
    print(f"Seasonal strength: {seasonal_strength:.3f}")

    if seasonal_strength >= 0.6:
        print("Interpretation: strong repeating daily pattern.")
    elif seasonal_strength >= 0.3:
        print("Interpretation: moderate repeating pattern.")
    else:
        print("Interpretation: weak seasonality; signal is more random or event-driven.")

    
    print("Start:", ts_df.index.min())
    print("End:", ts_df.index.max())
    print("Total days:", ts_df.index.normalize().nunique())


def plot_acf_analysis(processed_path, site, sensor_choice, param_config, max_lags=72):
    name = param_config["name"]
    column = param_config["column"]
    valid_column = param_config.get("valid_column")

    site_path = processed_path / site
    all_sensor_files = sorted(site_path.glob(f"*/*{sensor_choice}"))

    all_data = []

    for file in all_sensor_files:
        temp_df = pd.read_csv(file, low_memory=False)

        if column not in temp_df.columns:
            continue

        temp_df["ts"] = pd.to_datetime(temp_df["ts"], errors="coerce")
        temp_df = temp_df.dropna(subset=["ts"])

        if valid_column and valid_column in temp_df.columns:
            temp_df = temp_df[temp_df[valid_column] == 1]

        temp_df = temp_df[["ts", column]].dropna()
        all_data.append(temp_df)

    if not all_data:
        print(f"No valid data found for ACF analysis of {name}.")
        return

    combined_df = pd.concat(all_data, ignore_index=True).sort_values("ts")

    hourly_df = (
        combined_df
        .set_index("ts")[[column]]
        .resample("1h")
        .mean()
        .interpolate(limit=3)
        .dropna()
    )

    values = hourly_df[column].values

    if len(values) < max_lags + 2:
        print("Not enough hourly data for ACF analysis.")
        return

    acf_values = acf(values, nlags=max_lags, fft=True)

    significance_threshold = 1.96 / (len(values) ** 0.5)

    below_threshold_lag = None
    for lag in range(1, len(acf_values)):
        if abs(acf_values[lag]) < significance_threshold:
            below_threshold_lag = lag
            break

    lags = range(len(acf_values))

    plt.figure(figsize=(10, 5))
    plt.stem(lags, acf_values)
    plt.axhline(significance_threshold, linestyle="--", label="Significance threshold")
    plt.axhline(-significance_threshold, linestyle="--")
    plt.axhline(0, linewidth=1)

    plt.title(f"ACF of {name}\nSite {site} | Sensor {sensor_choice}")
    plt.xlabel("Lag (hours)")
    plt.ylabel("Autocorrelation")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.show()

    print(f"\nACF result for {name}:")
    print(f"Data used: {hourly_df.index.min()} to {hourly_df.index.max()}")
    print(f"Number of hourly samples: {len(values)}")
    print(f"Significance threshold: ±{significance_threshold:.3f}")

    if below_threshold_lag is not None:
        print(f"Autocorrelation first drops below threshold at lag: {below_threshold_lag} hours")
    else:
        print(f"Autocorrelation remains significant up to {max_lags} hours")