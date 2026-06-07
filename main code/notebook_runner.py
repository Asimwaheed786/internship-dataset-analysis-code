from pathlib import Path
from config.parameter_configs import PARAMETERS
from core.selection import choose_from_list
from core.data_loader import load_sensor_data, find_peak_low
from analysis.behavioral import plot_parameter_with_activities, show_activity_table
from analysis.temporal import plot_diurnal_profile, plot_psd, plot_diurnal_profile_by_building_type, plot_stl_decomposition, plot_acf_analysis
from core.annotations import activities_near_event, get_annotations_in_range, load_annotations

def run_single_day_analysis(parameter_key="CO2"):

    # =========================
    # 1. Dataset path
    # =========================
    BASE_PATH = Path(r"C:\Users\wahee\Desktop\stage 2026\dalton dataset cloned directory\dalton-dataset")

    processed_path = BASE_PATH / "Processed"
    metadata_path = BASE_PATH / "Metadata"

    # =========================
    # 2. Parameter config
    # =========================
    PARAM_CONFIG = PARAMETERS[parameter_key]

    # =========================
    # 3. Dynamic selection
    # =========================
    '''
    sites = sorted([p.name for p in processed_path.iterdir() if p.is_dir()])
    site = choose_from_list(sites, "Available sites:")

    date_folders = sorted([p.name for p in (processed_path / site).iterdir() if p.is_dir()])
    date_choice = choose_from_list(date_folders, f"Available dates for {site}:")
    date_folder = processed_path / site / date_choice

    sensor_files = sorted([p.name for p in date_folder.glob("*.csv")])
    sensor_choice = choose_from_list(sensor_files, f"Available sensors for {site} on {date_choice}:")
    file_path = date_folder / sensor_choice
    '''

    #site = "R1"
    #site = "H1"
    site = "H8"
    date_choice = "2023_05_04"
    #sensor_choice = "51_Desk1.csv"
    #sensor_choice = "42_Bedroom_beside.csv"
    sensor_choice = "81_Kitchen.csv"
    date_folder = processed_path / site / date_choice

    file_path = date_folder / sensor_choice

    print("\nSelected:")
    print("Site:", site)
    print("Date:", date_choice)
    print("Sensor:", sensor_choice)
    print("File:", file_path)

    # =========================
    # 4. Load data
    # =========================
    df = load_sensor_data(file_path, PARAM_CONFIG)

    ann_site, site_col, label_col = load_annotations(metadata_path, site)

    start_time = df["ts"].min()
    end_time = df["ts"].max()

    ann_range = get_annotations_in_range(ann_site, label_col, start_time, end_time)

    # =========================
    # 5. Peak/low
    # =========================
    peak_time, peak_value, low_time, low_value = find_peak_low(df, PARAM_CONFIG)

    print("\n==============================")
    print(f"{PARAM_CONFIG['name']} PEAK INFORMATION")
    print("==============================")
    print("Peak time:", peak_time)
    print(f"Peak value: {peak_value} {PARAM_CONFIG['unit']}")

    print("\n==============================")
    print(f"{PARAM_CONFIG['name']} LOW INFORMATION")
    print("==============================")
    print("Low time:", low_time)
    print(f"Low value: {low_value} {PARAM_CONFIG['unit']}")

    activities_near_event(
        ann_site, site_col, label_col, peak_time, f"{PARAM_CONFIG['name']} peak", 60
    )

    activities_near_event(
        ann_site, site_col, label_col, low_time, f"{PARAM_CONFIG['name']} low", 60
    )

    activity_table_data = plot_parameter_with_activities(
        df=df,
        ann_range=ann_range,
        label_col=label_col,
        param_config=PARAM_CONFIG,
        site=site,
        date_choice=date_choice,
        sensor_choice=sensor_choice,
        peak_time=peak_time,
        peak_value=peak_value,
        low_time=low_time,
        low_value=low_value
    )

    
    show_activity_table(
        activity_table_data=activity_table_data,
        param_config=PARAM_CONFIG,
        site=site,
        date_choice=date_choice,
        sensor_choice=sensor_choice
    )
    

    print("\nSimple interpretation:")
    print(f"1. Site analyzed: {site}")
    print(f"2. Sensor analyzed: {sensor_choice}")
    print(f"3. {PARAM_CONFIG['name']} peak occurred at {peak_time} with value {peak_value:.2f} {PARAM_CONFIG['unit']}.")
    print(f"4. {PARAM_CONFIG['name']} lowest value occurred at {low_time} with value {low_value:.2f} {PARAM_CONFIG['unit']}.")
    print(f"5. Activities near the peak/low can help explain why {PARAM_CONFIG['name']} increased or decreased.")

    for i, text in enumerate(PARAM_CONFIG["interpretation"], start=6):
        print(f"{i}. {text}")
    

    return {
    "processed_path": processed_path,
    "metadata_path": metadata_path,
    "site": site,
    "date_choice": date_choice,
    "sensor_choice": sensor_choice,
    "file_path": file_path,
    "param_config": PARAM_CONFIG,
    "df": df,
    "ann_range": ann_range,
    "activity_table_data": activity_table_data,
    "peak_time": peak_time,
    "peak_value": peak_value,
    "low_time": low_time,
    "low_value": low_value,
}


def run_diurnal_profile_analysis(context):
    plot_diurnal_profile(
        processed_path=context["processed_path"],
        site=context["site"],
        sensor_choice=context["sensor_choice"],
        param_config=context["param_config"]
    )


def run_psd_analysis(context):
    plot_psd(
        processed_path=context["processed_path"],
        site=context["site"],
        sensor_choice=context["sensor_choice"],
        param_config=context["param_config"]
    )


def run_diurnal_profile_by_building_type_analysis(context):
    plot_diurnal_profile_by_building_type(
        processed_path=context["processed_path"],
        param_config=context["param_config"]
    )


def run_stl_decomposition_analysis(context):
    plot_stl_decomposition(
        processed_path=context["processed_path"],
        site=context["site"],
        sensor_choice=context["sensor_choice"],
        param_config=context["param_config"]
    )



def run_acf_analysis(context):
    plot_acf_analysis(
        processed_path=context["processed_path"],
        site=context["site"],
        sensor_choice=context["sensor_choice"],
        param_config=context["param_config"]
    )