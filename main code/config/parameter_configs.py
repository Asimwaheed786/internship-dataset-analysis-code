# ============================================================
# Indoor Environmental Quality (IEQ) parameter configurations
# ============================================================
#
# This file contains reusable configuration settings
# for all environmental variables used in the DALTON analysis.
#
# Each parameter contains:
#
# - name:
#   Display name used in graphs and reports.
#
# - column:
#   Original DALTON dataset column name.
#
# - plot_column:
#   Temporary cleaned column used for plotting
#   after handling missing data and gaps.
#
# - unit:
#   Measurement unit displayed in figures.
#
# - valid_column:
#   Dataset validity flag column used to filter
#   unreliable sensor values.
#
# - gap_threshold_minutes:
#   Maximum allowed time gap before breaking
#   the plotted line.
#
# - missing_marker_value:
#   Fallback value used for plotting annotations
#   when nearby sensor data is missing.
#
# - thresholds:
#   Indoor air quality guideline thresholds used
#   for horizontal reference lines in graphs.
#
# - interpretation:
#   Human-readable explanations used in notebook
#   summaries and analysis interpretation.
#
# ============================================================

PARAMETERS = {

    # ========================================================
    # Carbon dioxide (CO₂)
    # ========================================================
    "CO2": {

        # Display name
        "name": "CO₂",

        # Original dataset column
        "column": "CO2",

        # Clean plotting column
        "plot_column": "CO2_plot",

        # Measurement unit
        "unit": "ppm",

        # Validity column for filtering invalid CO₂ readings
        "valid_column": "Valid_CO2",

        # Maximum acceptable gap before breaking graph line
        "gap_threshold_minutes": 5,

        # Marker value used if nearby data is missing
        "missing_marker_value": 80,

        # IEQ thresholds
        "thresholds": [
            (1000, "Acceptable limit: 1000 ppm"),
            (1400, "Alert threshold: 1400 ppm"),
        ],

        # Text interpretation used in summaries
        "interpretation": [
            "CO₂ above 1000 ppm may indicate poor ventilation or high occupancy.",
            "CO₂ above 1400 ppm is treated here as an alert-level condition.",
            "High CO₂ is often linked to occupancy, poor ventilation, or closed windows.",
        ],
    },

    # ========================================================
    # Fine particulate matter (PM2.5)
    # ========================================================
    "PM25": {

        "name": "PM2.5",
        "column": "PMS2_5",
        "plot_column": "PM25_plot",
        "unit": "µg/m³",

        # General validity flag
        "valid_column": "Valid",

        "gap_threshold_minutes": 5,
        "missing_marker_value": 5,

        "thresholds": [
            (10, "Good target: 10 µg/m³"),
            (25, "Acceptable limit: 25 µg/m³"),
            (35, "Alert threshold: 35 µg/m³"),
        ],

        "interpretation": [
            "PM2.5 above 25 µg/m³ may indicate unhealthy indoor air conditions.",
            "PM2.5 above 35 µg/m³ is treated here as an alert-level condition.",
            "High PM2.5 is often linked to cooking, smoke, dust, cleaning activities, or poor ventilation.",
        ],
    },

    # ========================================================
    # Coarse particulate matter (PM10)
    # ========================================================
    "PM10": {

        "name": "PM10",
        "column": "PMS10",
        "plot_column": "PM10_plot",
        "unit": "µg/m³",
        "valid_column": "Valid",

        "gap_threshold_minutes": 5,
        "missing_marker_value": 5,

        "thresholds": [
            (20, "Good target: 20 µg/m³"),
            (50, "Acceptable limit: 50 µg/m³"),
            (100, "Alert threshold: 100 µg/m³"),
        ],

        "interpretation": [
            "PM10 represents larger airborne particles such as dust and smoke.",
            "PM10 above 50 µg/m³ may indicate degraded indoor air quality.",
            "High PM10 is often linked to dust, cleaning, sweeping, or outdoor pollution infiltration.",
        ],
    },

    # ========================================================
    # Volatile organic compounds (VoC / TVOC-like)
    # ========================================================
    "VOC": {

        "name": "VoC / TVOC-like",

        # DALTON dataset VOC column
        "column": "VoC",

        "plot_column": "VOC_plot",

        # VOC concentration unit
        "unit": "ppb",

        "valid_column": "Valid",

        "gap_threshold_minutes": 5,

        "missing_marker_value": 50,

        "thresholds": [
            (220, "Good target: 220 ppb"),
            (660, "Acceptable limit: 660 ppb"),
            (2200, "Alert threshold: 2200 ppb"),
        ],

        "interpretation": [
            "VoC represents volatile organic compound pollution in indoor air.",
            "The DALTON VoC variable is treated as a TVOC-like aggregate VOC measurement.",
            "High VoC levels may originate from cooking, cleaning products, perfumes, chemicals, or food residuals.",
        ],
    },

    # ========================================================
    # Indoor temperature
    # ========================================================
    "TEMP": {

        "name": "Temperature",

        # Temperature column in DALTON dataset
        "column": "T",

        "plot_column": "TEMP_plot",

        "unit": "°C",

        "valid_column": "Valid",

        "gap_threshold_minutes": 5,

        "missing_marker_value": 20,

        "thresholds": [
            (18, "Lower acceptable limit: 18°C"),
            (28, "Upper acceptable limit: 28°C"),
            (30, "Alert threshold: >30°C"),
        ],

        "interpretation": [
            "Temperature affects thermal comfort and occupant productivity.",
            "Temperatures outside 18–28°C may indicate uncomfortable indoor conditions.",
            "Temperature patterns are influenced by weather, ventilation, occupancy, and air conditioning.",
        ],
    },

    # ========================================================
    # Relative humidity (RH)
    # ========================================================
    "RH": {

        "name": "Relative Humidity",

        # Humidity column in DALTON dataset
        "column": "H",

        "plot_column": "RH_plot",

        "unit": "%",

        "valid_column": "Valid",

        "gap_threshold_minutes": 5,

        "missing_marker_value": 30,

        "thresholds": [
            (30, "Lower good comfort limit: 30%"),
            (60, "Upper good comfort limit: 60%"),
            (70, "Acceptable upper limit: 70%"),
            (80, "Alert threshold: >80%"),
        ],

        "interpretation": [
            "Relative humidity affects comfort, respiratory health, and mold risk.",
            "Humidity between 30–60% is generally considered comfortable.",
            "Very high humidity may be linked to poor ventilation, cleaning activities, or moisture accumulation.",
        ],
    },
}