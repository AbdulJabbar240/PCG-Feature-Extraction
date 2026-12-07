from pcg_features import PCGFeatureExtractor


# ============================================================
# USER SETTINGS
# ============================================================

# Original MATLAB repository
REPO = r"C:\research\Heart-and-Lung-Signal-Quality-Estimation"

# One PCG recording
PCG = r"C:\research\pcg\10034_PV.wav"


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

# To extract ALL available feature groups, use:
# selected_features = None


# ============================================================
# FEATURE EXTRACTION
# ============================================================

with PCGFeatureExtractor(REPO) as extractor:

    # Display available feature groups
    print("\nAvailable feature groups:")
    print("=" * 60)

    for i, name in enumerate(
        extractor.available_features(), 1
    ):
        print(f"{i:3d}. {name}")

    # Extract selected features
    features = extractor.extract_single(
        PCG,
        selected_features=selected_features
    )

    # Display results
    print("\nExtracted features:")
    print("=" * 60)

    for name, value in features.items():
        print(f"{name}: {value}")

    print(
        f"\nTotal numerical features: "
        f"{len(features)}"
    )