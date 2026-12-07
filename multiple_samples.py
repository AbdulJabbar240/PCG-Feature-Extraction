from pathlib import Path

import pandas as pd

from pcg_features import PCGFeatureExtractor


# ============================================================
# USER SETTINGS
# ============================================================

# Original MATLAB repository
REPO = r"C:\research\Heart-and-Lung-Signal-Quality-Estimation"

# Folder containing PCG WAV recordings
FOLDER = r"C:\research\pcg"

# Temporary recording-level output
TEMP_OUTPUT = "pcg_features_temp.csv"

# Final output
OUTPUT = "pcg_features_with_patient_id.csv"


# ============================================================
# FEATURE SELECTION
# ============================================================

# Select the feature groups you want
selected_features = [
    "audio_var",
    "audio_zcr",
    "audio_skew",
    "power_freq_centroid",
    "power_hn"
]

# To extract ALL available feature groups:
# selected_features = None


# ============================================================
# EXTRACT FEATURES FROM ALL WAV FILES
# ============================================================

with PCGFeatureExtractor(REPO) as extractor:

    print("\nAvailable feature groups:")
    print("=" * 60)

    for i, name in enumerate(
        extractor.available_features(), 1
    ):
        print(f"{i:3d}. {name}")

    print("\nStarting feature extraction...")
    print("=" * 60)

    extractor.extract_batch(
        folder_path=FOLDER,
        selected_features=selected_features,
        output_csv=TEMP_OUTPUT,
        recursive=True
    )


# ============================================================
# LOAD EXTRACTED FEATURES
# ============================================================

df = pd.read_csv(TEMP_OUTPUT)


# ============================================================
# PATIENT ID
# ============================================================

# First five characters of filename are the patient ID.
#
# Example:
# 10034_AV.wav
# 10034_MV.wav
# 10034_PV.wav
#
# All become patient ID 10034.

df["patient_id"] = (
    df["filename"]
    .astype(str)
    .str[:5]
)


# ============================================================
# RECORDING / AUSCULTATION LOCATION
# ============================================================

# Example:
#
# 10034_AV.wav -> AV
# 10034_MV.wav -> MV
# 10034_PV.wav -> PV
# 10034_TV.wav -> TV

df["location"] = (
    df["filename"]
    .astype(str)
    .str.replace(".wav", "", regex=False)
    .str.split("_")
    .str[-1]
)


# ============================================================
# REORDER COLUMNS
# ============================================================

first_columns = [
    "patient_id",
    "location",
    "filename"
]

remaining_columns = [
    column
    for column in df.columns
    if column not in first_columns
]

df = df[
    first_columns + remaining_columns
]


# ============================================================
# SAVE FINAL FEATURE DATASET
# ============================================================

df.to_csv(
    OUTPUT,
    index=False
)


# ============================================================
# DATASET SUMMARY
# ============================================================

print("\nFeature extraction completed.")
print("=" * 60)

print(
    f"Total recordings: {len(df)}"
)

print(
    f"Total patients: "
    f"{df['patient_id'].nunique()}"
)

print(
    f"Total columns: {df.shape[1]}"
)


print("\nRecordings per patient:")
print("=" * 60)

recordings_per_patient = (
    df.groupby("patient_id")
    .size()
    .sort_index()
)

print(recordings_per_patient)


print("\nRecordings by location:")
print("=" * 60)

print(
    df["location"].value_counts()
)


print("\nFinal dataset:")
print("=" * 60)

print(df.head())


print(
    f"\nResults saved to: {OUTPUT}"
)


# ============================================================
# REMOVE TEMPORARY FILE
# ============================================================

temp_file = Path(TEMP_OUTPUT)

if temp_file.exists():
    temp_file.unlink()