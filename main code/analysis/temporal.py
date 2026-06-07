# Diurnal Profile
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import welch, detrend, find_peaks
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

'''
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
'''



'''
def plot_diurnal_profile_by_building_type(processed_path, param_config):
    BUILDING_GROUPS = {
        "Apartment": [
            "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"
        ],

        "Household": [
            "H1", "H2", "H3", "H4", "H5", "H6", "H7", "H8",
            "H9", "H10", "H11", "H12", "H13"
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

    plt.figure(figsize=(15, 9))                                        ################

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

                if "ts" not in temp_df.columns:
                    continue

                temp_df["ts"] = pd.to_datetime(temp_df["ts"], errors="coerce")
                temp_df = temp_df.dropna(subset=["ts"])

                if valid_column and valid_column in temp_df.columns:
                    temp_df = temp_df[temp_df[valid_column] == 1]

                temp_df = temp_df[["ts", column]].dropna()

                if temp_df.empty:
                    continue

                # Add grouping information
                temp_df["building_type"] = building_type
                temp_df["site"] = site

                # Sensor name from CSV filename
                temp_df["sensor"] = file.stem

                # Date and hour extracted from timestamp
                temp_df["date"] = temp_df["ts"].dt.date
                temp_df["hour"] = temp_df["ts"].dt.hour

                all_data.append(temp_df)

        if not all_data:
            print(f"No data found for {building_type}")
            continue

        combined_df = pd.concat(all_data, ignore_index=True)

        # ----------------------------------------------------
        # LEVEL 1:
        # Average readings for each sensor, each day, each hour
        # ----------------------------------------------------
        sensor_day_hour = (
            combined_df
            .groupby(["site", "sensor", "date", "hour"])[column]
            .mean()
            .reset_index(name="sensor_day_hour_mean")
        )

        # ----------------------------------------------------
        # LEVEL 2:
        # Average sensor-day-hour values inside each site
        # This gives one hourly profile per site
        # ----------------------------------------------------
        site_hour = (
            sensor_day_hour
            .groupby(["site", "hour"])["sensor_day_hour_mean"]
            .mean()
            .reset_index(name="site_hour_mean")
        )

        # ----------------------------------------------------
        # LEVEL 3:
        # Average site-hour values inside the building type
        # This gives one fair building-type hourly profile
        # ----------------------------------------------------
        hourly_stats = (
            site_hour
            .groupby("hour")["site_hour_mean"]
            .agg(
                mean="mean",
                std="std",
                count="count"
            )
            .reset_index()
        )

        # 95% confidence interval across sites
        hourly_stats["ci95"] = (
            1.96 * hourly_stats["std"] / (hourly_stats["count"] ** 0.5)
        )

        # If only one site exists for an hour, std and ci95 can become NaN
        hourly_stats["ci95"] = hourly_stats["ci95"].fillna(0)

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

        plt.plot(
            hourly_stats["hour"],
            hourly_stats["mean_smooth"],
            marker="o",
            linewidth=2,
            label=building_type
        )

        plt.fill_between(
            hourly_stats["hour"],
            hourly_stats["ci_lower_smooth"],
            hourly_stats["ci_upper_smooth"],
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
    #plt.legend()

    plt.legend(
    loc="center left",
    bbox_to_anchor=(1.02, 0.5),
    borderaxespad=0
    )

    plt.tight_layout(rect=[0, 0, 0.78, 1])
    plt.show()

    plt.tight_layout()
    plt.show()
'''



def plot_diurnal_profile_by_building_type(processed_path, param_config):
    """
    This function plots separate mean diurnal profiles for each building type.

    Important:
    - It does NOT mix all building types into one average.
    - It creates one separate figure per building type.
    - It calculates hourly mean concentration with a 95% confidence interval.
    """

    # ----------------------------------------------------
    # Define which sites belong to each building type
    # ----------------------------------------------------
    BUILDING_GROUPS = {
        "Apartment": ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"],

        "Household": [
            "H1", "H2", "H3", "H4", "H5", "H6", "H7", "H8",
            "H9", "H10", "H11", "H12", "H13"
        ],

        "Classroom": ["C1", "C2"],

        "Food Canteen": ["F1", "F2"],

        "Research Lab": ["R1", "R2", "R3", "R4", "R5"]
    }

    # ----------------------------------------------------
    # Read parameter information from config
    # Example:
    # name = CO2
    # column = CO2 column name in CSV
    # unit = ppm
    # ----------------------------------------------------
    name = param_config["name"]
    column = param_config["column"]
    unit = param_config["unit"]
    valid_column = param_config.get("valid_column")

    # ----------------------------------------------------
    # Loop through each building type separately
    # This creates separate plots for Apartment, Household,
    # Classroom, Food Canteen, and Research Lab
    # ----------------------------------------------------
    for building_type, sites in BUILDING_GROUPS.items():

        all_data = []

        # ----------------------------------------------------
        # Loop through all sites belonging to the current building type
        # Example: Research Lab = R1, R2, R3, R4, R5
        # ----------------------------------------------------
        for site in sites:
            site_path = processed_path / site

            # Skip site if folder does not exist
            if not site_path.exists():
                continue

            # Read all CSV files inside all date folders of this site
            # Example: R1/2023_05_28/51_Desk1.csv
            all_files = sorted(site_path.glob("*/*.csv"))

            for file in all_files:
                temp_df = pd.read_csv(file, low_memory=False)

                # Skip file if selected parameter column does not exist
                if column not in temp_df.columns:
                    continue

                # Skip file if timestamp column does not exist
                if "ts" not in temp_df.columns:
                    continue

                # Convert timestamp column to datetime format
                temp_df["ts"] = pd.to_datetime(temp_df["ts"], errors="coerce")

                # Remove rows with invalid timestamps
                temp_df = temp_df.dropna(subset=["ts"])

                # Apply valid-data filtering if a valid column exists
                # Example: Valid_CO2 == 1 for CO2
                if valid_column and valid_column in temp_df.columns:
                    temp_df = temp_df[temp_df[valid_column] == 1]


                # Remove physically unrealistic CO2 values
                # CO2 = 0 or very low values are treated as invalid sensor/dropout readings
                if name == "CO2":
                    temp_df.loc[temp_df[column] < 350, column] = pd.NA

                # Keep only timestamp and selected parameter column
                temp_df = temp_df[["ts", column]].dropna()


                # Skip empty files after filtering
                if temp_df.empty:
                    continue

                # Add metadata columns for grouping
                temp_df["site"] = site
                temp_df["sensor"] = file.stem
                temp_df["date"] = temp_df["ts"].dt.date
                temp_df["hour"] = temp_df["ts"].dt.hour

                all_data.append(temp_df)

        # If no data found for this building type, skip it
        if not all_data:
            print(f"No data found for {building_type}")
            continue

        # Combine all available data for this building type
        combined_df = pd.concat(all_data, ignore_index=True)

        # ----------------------------------------------------
        # LEVEL 1:
        # Average readings for each sensor, each day, each hour.
        #
        # Purpose:
        # This prevents raw second-level/minute-level readings
        # from dominating the result.
        # ----------------------------------------------------
        sensor_day_hour = (
            combined_df
            .groupby(["site", "sensor", "date", "hour"])[column]
            .mean()
            .reset_index(name="sensor_day_hour_mean")
        )

        # ----------------------------------------------------
        # LEVEL 2:
        # Average sensor-day-hour values inside each site.
        #
        # Purpose:
        # This creates one hourly profile per site.
        # ----------------------------------------------------
        site_hour = (
            sensor_day_hour
            .groupby(["site", "hour"])["sensor_day_hour_mean"]
            .mean()
            .reset_index(name="site_hour_mean")
        )

        # ----------------------------------------------------
        # LEVEL 3:
        # Average site-hour profiles within the building type.
        #
        # Purpose:
        # This gives a fair building-type profile instead of
        # allowing sites with more sensors/days to dominate.
        # ----------------------------------------------------
        hourly_stats = (
            site_hour
            .groupby("hour")["site_hour_mean"]
            .agg(
                mean="mean",
                std="std",
                count="count"
            )
            .reset_index()
        )

        # ----------------------------------------------------
        # Calculate 95% confidence interval across sites
        #
        # CI = 1.96 * standard deviation / sqrt(number of sites)
        # ----------------------------------------------------
        hourly_stats["ci95"] = (
            1.96 * hourly_stats["std"] / (hourly_stats["count"] ** 0.5)
        )

        # If only one site exists, std can be NaN, so replace it with 0
        hourly_stats["ci95"] = hourly_stats["ci95"].fillna(0)

        # Lower and upper confidence interval bounds
        hourly_stats["ci_lower"] = hourly_stats["mean"] - hourly_stats["ci95"]
        hourly_stats["ci_upper"] = hourly_stats["mean"] + hourly_stats["ci95"]

        # ----------------------------------------------------
        # Create a separate figure for this building type
        # ----------------------------------------------------
        #plt.figure(figsize=(9, 4.5))
        plt.figure(figsize=(14, 6))

        # Plot mean hourly diurnal profile
        plt.plot(
            hourly_stats["hour"],
            hourly_stats["mean"],
            marker="o",
            linewidth=2,
            label=f"Mean {name}"
        )

        # Plot 95% confidence interval as shaded area
        plt.fill_between(
            hourly_stats["hour"],
            hourly_stats["ci_lower"],
            hourly_stats["ci_upper"],
            alpha=0.2,
            label="95% confidence interval"
        )

        # Add IEQ threshold lines if available in parameter config
        for threshold_value, threshold_label in param_config["thresholds"]:
            plt.axhline(
                threshold_value,
                linestyle="--",
                linewidth=1.3,
                label=threshold_label
            )

        # Plot labels and styling
        plt.title(f"Mean Diurnal Profile of {name} - {building_type}")
        plt.xlabel("Hour of day")
        plt.ylabel(f"{name} concentration ({unit})")
        plt.xticks(range(0, 24))
        plt.grid(True, alpha=0.35)
        plt.legend(
        loc="upper left",
        bbox_to_anchor=(1.02, 1),
        borderaxespad=0
        )
        plt.tight_layout(rect=[0, 0, 0.80, 1])
        plt.show()
       


'''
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
'''

# PSD (Power Spectral Density)
def plot_psd(processed_path, site, sensor_choice, param_config):
    """
    Compute and plot the Power Spectral Density (PSD) for one representative sensor.

    Scope of this function:
    - One selected site, for example R1
    - One selected sensor file, for example 51_Desk1.csv
    - All available dates where this same sensor file exists

    Example:
    If sensor_choice = "51_Desk1.csv" and site = "R1",
    the function loads:
        R1/2023_05_28/51_Desk1.csv
        R1/2023_05_29/51_Desk1.csv
        R1/2023_05_30/51_Desk1.csv
        ...

    It does NOT combine all sensors of R1.
    It only analyzes the selected representative sensor over multiple days.
    """

    # ----------------------------------------------------
    # 1. Read parameter information from config
    # ----------------------------------------------------
    name = param_config["name"]          # Display name, e.g. CO2, PM2.5
    column = param_config["column"]      # CSV column name for selected variable
    valid_column = param_config.get("valid_column")  # Optional validity column

    # ----------------------------------------------------
    # 2. Find all files for the selected sensor across all date folders
    # ----------------------------------------------------
    site_path = processed_path / site

    # Example pattern:
    # R1/*/51_Desk1.csv
    # This means: all dates inside R1 where 51_Desk1.csv exists
    all_sensor_files = sorted(site_path.glob(f"*/*{sensor_choice}"))

    all_data = []

    # ----------------------------------------------------
    # 3. Load and clean each matching sensor file
    # ----------------------------------------------------
    for file in all_sensor_files:
        temp_df = pd.read_csv(file, low_memory=False)

        # Skip files without selected variable or timestamp column
        if column not in temp_df.columns or "ts" not in temp_df.columns:
            continue

        # Convert timestamp column to datetime
        temp_df["ts"] = pd.to_datetime(temp_df["ts"], errors="coerce")

        # Remove invalid timestamps
        temp_df = temp_df.dropna(subset=["ts"])

        # Apply validity filtering if available
        # Example: keep only rows where Valid_CO2 == 1
        if valid_column and valid_column in temp_df.columns:
            temp_df = temp_df[temp_df[valid_column] == 1]

        # Keep only timestamp and selected variable
        temp_df = temp_df[["ts", column]].dropna()

        if not temp_df.empty:
            all_data.append(temp_df)

    # Stop if no data found
    if not all_data:
        print(f"No valid data found for PSD of {name}.")
        return

    # ----------------------------------------------------
    # 4. Combine all dates into one long time series
    # ----------------------------------------------------
    combined_df = pd.concat(all_data, ignore_index=True).sort_values("ts")

    # ----------------------------------------------------
    # 5. Resample to regular 1-minute intervals
    # ----------------------------------------------------
    ts_df = (
        combined_df
        .set_index("ts")[[column]]
        .resample("1min")
        .mean()
    )

    # Fill only small gaps up to 5 minutes
    ts_df[column] = ts_df[column].interpolate(limit=5)

    # Remove remaining missing values
    ts_df = ts_df.dropna()

    # Convert to NumPy array
    values = ts_df[column].values

    if len(values) < 100:
        print(f"Not enough data for PSD of {name}.")
        return

    # ----------------------------------------------------
    # 6. Remove mean and linear trend
    #
    # This is important because strong long-term trends can dominate
    # the PSD and create artificial increasing curves.
    # ----------------------------------------------------
    values = values - np.mean(values)
    values = detrend(values)

    # ----------------------------------------------------
    # 7. Define sampling frequency
    #
    # Data is resampled every 1 minute.
    # Therefore:
    # 60 samples per hour.
    #
    # Unit of frequency becomes cycles/hour.
    # ----------------------------------------------------
    fs = 60

    # ----------------------------------------------------
    # 8. Compute PSD using Welch's method
    #
    # Welch divides the signal into segments and averages spectra.
    # This gives a more stable PSD estimate than a raw FFT.
    # ----------------------------------------------------
    frequencies, power = welch(
        values,
        fs=fs,
        nperseg=min(4096, len(values)),
        scaling="density"
    )

    # ----------------------------------------------------
    # 9. Remove zero frequency
    #
    # Zero frequency represents the constant/DC component.
    # It is not useful for periodicity analysis.
    # ----------------------------------------------------
    nonzero = frequencies > 0
    frequencies = frequencies[nonzero]
    power = power[nonzero]

    # ----------------------------------------------------
    # 10. Select professor-requested frequency band
    #
    # 0.03 to 0.5 cycles/hour
    #
    # 0.03 cycles/hour ≈ 33.3-hour period
    # 0.5 cycles/hour = 2-hour period
    #
    # This keeps daily and sub-daily periodic behavior.
    # ----------------------------------------------------
    freq_mask = (frequencies >= 0.03) & (frequencies <= 0.5)

    freq_band = frequencies[freq_mask]
    power_band = power[freq_mask]

    if len(freq_band) == 0:
        print(f"No frequencies found in target range for {name}.")
        return

    # ----------------------------------------------------
    # 11. Find true dominant peak
    #
    # Important:
    # We find the peak in frequency space first.
    # Only after finding the frequency peak,
    # we convert frequency to period.
    # ----------------------------------------------------
    peaks, _ = find_peaks(power_band)

    if len(peaks) > 0:
        dominant_peak = peaks[np.argmax(power_band[peaks])]
    else:
        dominant_peak = np.argmax(power_band)

    dominant_frequency = freq_band[dominant_peak]
    dominant_period_hours = 1 / dominant_frequency

    # ----------------------------------------------------
    # 12. Plot PSD against frequency
    #
    # This avoids the misleading monotonic period plot problem.
    # ----------------------------------------------------
    plt.figure(figsize=(10, 5))

    plt.plot(
        freq_band,
        power_band,
        linewidth=1.8,
        label="PSD"
    )

    plt.scatter(
        dominant_frequency,
        power_band[dominant_peak],
        s=80,
        label=f"Dominant peak: {dominant_period_hours:.2f} h"
    )

    plt.xlabel("Frequency (cycles/hour)")
    plt.ylabel("Power spectral density")
    plt.title(f"Power Spectral Density of {name}\nSite {site} | Sensor {sensor_choice}")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.show()

    # ----------------------------------------------------
    # 13. Print numerical result
    # ----------------------------------------------------
    print(f"\nPSD result for {name}:")
    print(f"Data start: {ts_df.index.min()}")
    print(f"Data end: {ts_df.index.max()}")
    print(f"Number of samples: {len(values)}")
    print(f"Dominant frequency: {dominant_frequency:.4f} cycles/hour")
    print(f"Dominant period: {dominant_period_hours:.2f} hours")

    # ----------------------------------------------------
    # 14. Simple interpretation
    # ----------------------------------------------------
    if 20 <= dominant_period_hours <= 28:
        print("Interpretation: clear daily periodicity, likely linked to occupancy cycles.")
    else:
        print("Interpretation: no clear daily periodicity in the selected frequency range.")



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


'''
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
    print("Note: Data was resampled hourly; short gaps up to 3 hours were interpolated.")

    if below_threshold_lag is not None:
        print(f"Autocorrelation first drops below threshold at lag: {below_threshold_lag} hours")
    else:
        print(f"Autocorrelation remains significant up to {max_lags} hours")
    
    daily_lags = [24, 48, 72]

    print("\nDaily-lag autocorrelation check:")
    for lag in daily_lags:
        if lag < len(acf_values):
            status = "significant" if abs(acf_values[lag]) >= significance_threshold else "not significant"
            print(f"Lag {lag} hours: ACF = {acf_values[lag]:.3f} ({status})")
'''


def plot_acf_analysis(processed_path, site, sensor_choice, param_config, max_lags=72):
    """
    Compute and plot the Autocorrelation Function (ACF) for one selected sensor and one variable.

    Purpose:
    - ACF checks how strongly the current value of a variable is related to its past values.
    - max_lags=72 means we check up to 72 hours = 3 days, because data is resampled hourly.
    - This helps decide how many past hours may be useful as input for predictive models.
    """

    # Extract variable information from parameter configuration
    name = param_config["name"]              # Display name, e.g., CO2, PM2.5, Temperature
    column = param_config["column"]          # Actual column name in the CSV file
    valid_column = param_config.get("valid_column")  # Optional validity flag column, if available

    # Build path for the selected site, e.g., Processed/R1
    site_path = processed_path / site

    # Find all CSV files for the selected sensor across all date folders inside the site
    # Example: R1/*/51_Desk1.csv
    all_sensor_files = sorted(site_path.glob(f"*/*{sensor_choice}"))

    # This list will store cleaned data from all matching files
    all_data = []

    # Read each daily sensor file
    for file in all_sensor_files:
        temp_df = pd.read_csv(file, low_memory=False)

        # Skip this file if the selected variable is not present
        if column not in temp_df.columns:
            continue

        # Convert timestamp column to datetime format
        # Invalid timestamps are converted to NaT and then removed
        temp_df["ts"] = pd.to_datetime(temp_df["ts"], errors="coerce")
        temp_df = temp_df.dropna(subset=["ts"])

        # If a validity flag column exists, keep only valid sensor readings
        # Example: if valid_column == "CO2_valid", keep rows where CO2_valid == 1
        if valid_column and valid_column in temp_df.columns:
            temp_df = temp_df[temp_df[valid_column] == 1]

        # Keep only timestamp and selected variable
        # Remove missing values before combining files
        temp_df = temp_df[["ts", column]].dropna()

        # Add cleaned data from this file to the list
        all_data.append(temp_df)

    # Stop if no valid data was found for this variable/sensor
    if not all_data:
        print(f"No valid data found for ACF analysis of {name}.")
        return

    # Combine all daily files into one continuous dataframe and sort by timestamp
    combined_df = pd.concat(all_data, ignore_index=True).sort_values("ts")

    # Resample data to hourly mean
    # Reason:
    # - Original data is 1-minute resolution.
    # - ACF up to 72 lags becomes easier to interpret as 72 hours = 3 days.
    # - Short missing gaps up to 3 hours are interpolated.
    hourly_df = (
        combined_df
        .set_index("ts")[[column]]
        .resample("1h")
        .mean()
        .interpolate(limit=3)
        .dropna()
    )

    # Convert the hourly series into a NumPy array for ACF calculation
    values = hourly_df[column].values

    # ACF needs enough data points.
    # We need at least more than 72 hourly values to calculate 72 lags.
    if len(values) < max_lags + 2:
        print("Not enough hourly data for ACF analysis.")
        return

    # Compute ACF up to max_lags.
    # Lag 0 is always 1 because the signal is perfectly correlated with itself.
    acf_values = acf(values, nlags=max_lags, fft=True)

    # Approximate 95% significance threshold
    # If ACF is outside ±threshold, it is considered statistically significant.
    significance_threshold = 1.96 / (len(values) ** 0.5)

    # Find the first lag where autocorrelation becomes non-significant
    # This tells us how long the variable remains strongly related to its past values.
    below_threshold_lag = None
    for lag in range(1, len(acf_values)):
        if abs(acf_values[lag]) < significance_threshold:
            below_threshold_lag = lag
            break

    # Create lag values for x-axis
    # Since data is hourly, lag 1 = 1 hour, lag 24 = 24 hours, lag 72 = 3 days
    lags = range(len(acf_values))

    # Plot ACF values
    plt.figure(figsize=(10, 5))
    plt.stem(lags, acf_values)

    # Add positive and negative significance threshold lines
    plt.axhline(significance_threshold, linestyle="--", label="Significance threshold")
    plt.axhline(-significance_threshold, linestyle="--")

    # Add zero line for reference
    plt.axhline(0, linewidth=1)

    # Add title and axis labels
    plt.title(f"ACF of {name}\nSite {site} | Sensor {sensor_choice}")
    plt.xlabel("Lag (hours)")
    plt.ylabel("Autocorrelation")

    # Add grid and legend
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.show()

    # Print summary results
    print(f"\nACF result for {name}:")
    print(f"Data used: {hourly_df.index.min()} to {hourly_df.index.max()}")
    print(f"Number of hourly samples: {len(values)}")
    print(f"Significance threshold: ±{significance_threshold:.3f}")
    print("Note: Data was resampled hourly; short gaps up to 3 hours were interpolated.")

    # Report first lag where ACF drops below significance threshold
    # This is useful for selecting model input window size.
    if below_threshold_lag is not None:
        print(f"Autocorrelation first drops below threshold at lag: {below_threshold_lag} hours")
    else:
        print(f"Autocorrelation remains significant up to {max_lags} hours")

    # Check daily repeating memory at 24, 48, and 72 hours
    # These lags help identify whether there is daily periodic behaviour.
    daily_lags = [24, 48, 72]

    print("\nDaily-lag autocorrelation check:")
    for lag in daily_lags:
        if lag < len(acf_values):
            status = "significant" if abs(acf_values[lag]) >= significance_threshold else "not significant"
            print(f"Lag {lag} hours: ACF = {acf_values[lag]:.3f} ({status})")