from pathlib import Path

import pandas as pd

from pcg_features import PCGFeatureExtractor
from pcg_segmentation import PCGSegmentationExtractor


# ============================================================
# USER SETTINGS
# ============================================================

REPO = r"C:\research\Heart-and-Lung-Signal-Quality-Estimation"
FOLDER = r"C:\research\pcg"

TEMP_OUTPUT = "pcg_features_temp.csv"
OUTPUT = "pcg_features_with_patient_id.csv"
SEGMENTATION_OUTPUT = "segmentation_boundaries.csv"

# Set True if you also want segmentation boundaries for every WAV file.
RUN_SEGMENTATION = False


# ============================================================
# FEATURE SELECTION
# ============================================================

selected_features = [
    "audio_var",
    "audio_zcr",
    "audio_skew",
    "power_freq_centroid",
    "power_hn",
]

# To extract ALL available feature groups:
# selected_features = None


# ============================================================
# EXTRACT FEATURES FROM ALL WAV FILES
# ============================================================

with PCGFeatureExtractor(REPO) as extractor:
    print("\nAvailable feature groups:")
    print("=" * 60)

    for i, name in enumerate(extractor.available_features(), 1):
        print(f"{i:3d}. {name}")

    print("\nStarting feature extraction...")
    print("=" * 60)

    extractor.extract_batch(
        folder_path=FOLDER,
        selected_features=selected_features,
        output_csv=TEMP_OUTPUT,
        recursive=True,
    )


# ============================================================
# ADD PATIENT ID AND AUSCULTATION LOCATION
# ============================================================

df = pd.read_csv(TEMP_OUTPUT)

df["patient_id"] = df["filename"].astype(str).str[:5]

df["location"] = (
    df["filename"]
    .astype(str)
    .str.replace(".wav", "", regex=False)
    .str.split("_")
    .str[-1]
)

first_columns = ["patient_id", "location", "filename"]
remaining_columns = [c for c in df.columns if c not in first_columns]
df = df[first_columns + remaining_columns]

df.to_csv(OUTPUT, index=False)


# ============================================================
# SUMMARY
# ============================================================

print("\nFeature extraction completed.")
print("=" * 60)
print(f"Total recordings: {len(df)}")
print(f"Total patients: {df['patient_id'].nunique()}")
print(f"Total columns: {df.shape[1]}")
print(f"Results saved to: {OUTPUT}")


# ============================================================
# OPTIONAL BATCH SEGMENTATION
# ============================================================

if RUN_SEGMENTATION:
    print("\nStarting PCG segmentation...")
    print("=" * 60)

    with PCGSegmentationExtractor(REPO) as segmenter:
        segmenter.extract_batch(
            FOLDER,
            output_csv=SEGMENTATION_OUTPUT,
            recursive=True,
        )


# ============================================================
# REMOVE TEMPORARY FILE
# ============================================================

temp_file = Path(TEMP_OUTPUT)
if temp_file.exists():
    temp_file.unlink()
