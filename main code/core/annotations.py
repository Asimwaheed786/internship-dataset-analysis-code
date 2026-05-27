import pandas as pd

def load_annotations(metadata_path, site):
    ann_file = metadata_path / "Annotations_cleaned.csv"

    if not ann_file.exists():
        ann_file = metadata_path / "Annotations.csv"

    ann = pd.read_csv(ann_file, low_memory=False)
    ann["ts"] = pd.to_datetime(ann["ts"], errors="coerce")
    ann = ann.dropna(subset=["ts"])

    site_col = "Site" if "Site" in ann.columns else "Customer"

    ann_site = ann[ann[site_col].astype(str).str.startswith(site)].sort_values("ts")

    label_col = None
    for col in ["Label", "label", "Activity", "activity"]:
        if col in ann_site.columns:
            label_col = col
            break

    if label_col is None:
        raise ValueError("No activity label column found in annotations.")

    return ann_site, site_col, label_col


def get_annotations_in_range(ann_site, label_col, start_time, end_time):
    ann_range = ann_site[
        (ann_site["ts"] >= start_time) &
        (ann_site["ts"] <= end_time)
    ].copy()

    print("\nAnnotations during selected sensor period:")
    print(ann_range[["ts", label_col]].head(20))

    return ann_range


def activities_near_event(ann_site, site_col, label_col, event_time, event_name, window_minutes=60):
    window_start = event_time - pd.Timedelta(minutes=window_minutes)
    window_end = event_time + pd.Timedelta(minutes=window_minutes)

    nearby = ann_site[
        (ann_site["ts"] >= window_start) &
        (ann_site["ts"] <= window_end)
    ].copy()

    print(f"\nActivities near {event_name} ±{window_minutes} minutes:")

    if nearby.empty:
        print("No activities found.")
    else:
        print(nearby[["ts", site_col, label_col]])

    return nearby