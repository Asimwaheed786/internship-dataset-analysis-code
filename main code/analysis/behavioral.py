from unicodedata import name

from matplotlib import pyplot as plt
import pandas as pd
import matplotlib.dates as mdates
import tkinter as tk
from tkinter import ttk
import mplcursors
from IPython.display import display



def plot_parameter_with_activities(
    df,
    ann_range,
    label_col,
    param_config,
    site,
    date_choice,
    sensor_choice,
    peak_time,
    peak_value,
    low_time,
    low_value
):


    name = param_config["name"]
    column = param_config["column"]
    plot_column = param_config["plot_column"]
    unit = param_config["unit"]
    missing_marker_value = param_config["missing_marker_value"]

    plt.figure(figsize=(10, 5))


    plt.plot(df["ts"], df[plot_column], label=name, linewidth=1.8)   

    '''
    df["smooth_plot"] = (
    df[plot_column]
    .rolling(window=600, center=True, min_periods=1)
    .mean()
    )


    plt.plot(
        df["ts"],
        df["smooth_plot"],
        label=name,
        linewidth=1.8
    )
    '''

    for threshold_value, threshold_label in param_config["thresholds"]:
        plt.axhline(threshold_value, linestyle="--", linewidth=1.5, label=threshold_label)

    plt.scatter(peak_time, peak_value, s=80, label=f"{name} peak: {peak_value:.1f} {unit}")
    plt.scatter(low_time, low_value, s=80, label=f"{name} low: {low_value:.1f} {unit}")

    activity_table_data = []

    activity_points = []
    activity_tooltips = []



    ann_plot = ann_range.copy()
    ann_plot["cluster_time"] = ann_plot["ts"].dt.floor("2min")

    activity_counter = 1

    for cluster_time, group in ann_plot.groupby("cluster_time"):
        activity_time = group["ts"].min()

        closest_idx = (df["ts"] - activity_time).abs().idxmin()
        closest_time = df.loc[closest_idx, "ts"]

        time_gap_minutes = abs((closest_time - activity_time).total_seconds()) / 60

        if time_gap_minutes > 5:
            value_at_activity = missing_marker_value
            table_value = f"No nearby {name} data"
        else:
            value_at_activity = df.loc[closest_idx, column]
            table_value = round(value_at_activity, 2)

        activity_numbers = []

        for _, row in group.iterrows():
            activity_label = str(row[label_col]).replace("\n", " ").strip()

            activity_table_data.append([
                activity_counter,
                row["ts"].strftime("%H:%M:%S"),
                activity_label,
                table_value
            ])

            activity_numbers.append(str(activity_counter))
            activity_counter += 1

        label_text = ",".join(activity_numbers)


        point = plt.scatter(activity_time, value_at_activity, s=35, zorder=6)
        activity_points.append(point)
        activity_tooltips.append(f"No: {label_text}\nTime: {activity_time.strftime('%H:%M:%S')}")


        for point, tooltip in zip(activity_points, activity_tooltips):
            cursor = mplcursors.cursor(point, hover=mplcursors.HoverMode.Transient)

            @cursor.connect("add")
            def on_add(sel, tooltip=tooltip):
                sel.annotation.set_text(tooltip)
                sel.annotation.get_bbox_patch().set(fc="white", alpha=0.95)


        prev_values = df[df["ts"] < activity_time][column].tail(5)
        next_values = df[df["ts"] > activity_time][column].head(5)

        if not prev_values.empty and not next_values.empty:
            local_slope = next_values.mean() - prev_values.mean()
        else:
            local_slope = 0

        if local_slope > 10:
            label_offset = (-35, 28)
            horizontal_align = "right"
        elif local_slope < -10:
            label_offset = (35, 28)
            horizontal_align = "left"
        else:
            label_offset = (0, 32)
            horizontal_align = "center"

        vertical_align = "bottom" if label_offset[1] > 0 else "top"

        plt.annotate(
            label_text,
            (activity_time, value_at_activity),
            textcoords="offset points",
            xytext=label_offset,
            ha=horizontal_align,
            va=vertical_align,
            fontsize=8,
            fontweight="bold",
            bbox=dict(
                boxstyle="round,pad=0.25",
                fc="white",
                ec="black",
                alpha=0.9
            ),
            arrowprops=dict(
                arrowstyle="-",
                lw=0.6,
                alpha=0.7
            ),
            zorder=7
        )

    plt.title(f"{name} Trend with IEQ Thresholds and Activities\nSite {site} | {date_choice} | {sensor_choice}")
    plt.xlabel("Time")
    plt.ylabel(f"{name} concentration ({unit})")

    ax = plt.gca()
    ax.xaxis.set_major_locator(mdates.MinuteLocator(interval=180))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))

    day_start = pd.to_datetime(date_choice.replace("_", "-"))
    day_end = day_start + pd.Timedelta(days=1)
    ax.set_xlim(day_start, day_end)

    plt.xticks(rotation=45)
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

    return activity_table_data



'''
def show_activity_table(activity_table_data, param_config, site, date_choice, sensor_choice):
    if not activity_table_data:
        print("No activities found during selected graph period, so no activity table was generated.")
        plt.show()
        return

    name = param_config["name"]
    unit = param_config["unit"]


    table_df = pd.DataFrame(
        activity_table_data,
        columns=["No.", "Time", "Activity", f"{name} at activity time ({unit})"]
    )
    

    root = tk.Tk()
    root.title(f"Activity List - {site} | {date_choice} | {sensor_choice}")
    root.geometry("900x350")

    title = tk.Label(
        root,
        text=f"Activity List for {site} | {date_choice} | {sensor_choice}",
        font=("Arial", 13, "bold")
    )
    title.pack(pady=10)

    frame = tk.Frame(root)
    frame.pack(fill="both", expand=True, padx=10, pady=10)

    columns = list(table_df.columns)
    tree = ttk.Treeview(frame, columns=columns, show="headings") #####################

    for col in columns:
        tree.heading(col, text=col)

    tree.column("No.", width=60, anchor="center")
    tree.column("Time", width=120, anchor="center")
    tree.column("Activity", width=420, anchor="w")
    tree.column(f"{name} at activity time ({unit})", width=240, anchor="center")

    for _, row in table_df.iterrows():
        tree.insert("", "end", values=list(row))

    y_scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview) ##################""
    tree.configure(yscrollcommand=y_scroll.set)

    tree.pack(side="left", fill="both", expand=True)
    y_scroll.pack(side="right", fill="y")


    #root.mainloop()
'''
    
def show_activity_table(activity_table_data, param_config, site, date_choice, sensor_choice):
    if not activity_table_data:
        print("No activities found during selected graph period, so no activity table was generated.")
        return

    name = param_config["name"]
    unit = param_config["unit"]

    table_df = pd.DataFrame(
        activity_table_data,
        columns=["No.", "Time", "Activity", f"{name} at activity time ({unit})"]
    )

    # Create table as a matplotlib figure
    fig_height = max(2.5, min(8, len(table_df) * 0.45))
    fig, ax = plt.subplots(figsize=(10, fig_height))

    ax.axis("off")

    table = ax.table(
        cellText=table_df.values,
        colLabels=table_df.columns,
        cellLoc="left",
        colLoc="left",
        loc="upper center"
    )

    table.auto_set_font_size(False)
    table.set_fontsize(8)
    table.scale(1, 1.4)

    ax.set_title(
        f"Activity List for {site} | {date_choice} | {sensor_choice}",
        fontsize=11,
        fontweight="bold",
        pad=10
    )

    plt.subplots_adjust(top=0.80)
    plt.tight_layout()
    plt.show()

    return table_df