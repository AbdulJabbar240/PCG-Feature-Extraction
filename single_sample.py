from pathlib import Path

from pcg_features import PCGFeatureExtractor
from pcg_segmentation import PCGSegmentationExtractor


# ============================================================
# USER SETTINGS
# ============================================================

REPO = r"C:\research\Heart-and-Lung-Signal-Quality-Estimation"
PCG = r"C:\research\pcg\10034_PV.wav"

# Set True to run the cardiac-cycle segmentation example.
RUN_SEGMENTATION = True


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
# FEATURE EXTRACTION
# ============================================================

with PCGFeatureExtractor(REPO) as extractor:
    print("\nAvailable feature groups:")
    print("=" * 60)

    for i, name in enumerate(extractor.available_features(), 1):
        print(f"{i:3d}. {name}")

    features = extractor.extract_single(
        PCG,
        selected_features=selected_features,
    )

    print("\nExtracted features:")
    print("=" * 60)

    for name, value in features.items():
        print(f"{name}: {value}")

    print(f"\nTotal numerical features: {len(features)}")


# ============================================================
# OPTIONAL SEGMENTATION
# ============================================================

if RUN_SEGMENTATION:
    output_dir = Path("segmentation_output")
    output_dir.mkdir(exist_ok=True)

    with PCGSegmentationExtractor(REPO) as segmenter:
        result = segmenter.plot_single(
            PCG,
            output_png=output_dir / "springer_segmentation.png",
            method="Springer",
            max_seconds=8,
        )

        segmenter.plot_single(
            PCG,
            output_png=output_dir / "schmidt_segmentation.png",
            method="Schmidt",
            max_seconds=8,
        )

        segmenter.save_boundaries(
            result,
            output_dir / "segmentation_boundaries.csv",
            filename=Path(PCG).name,
        )

    print("\nSegmentation completed.")
    print(f"Estimated heart rate: {result['heart_rate']:.2f} bpm")
    print(f"Segmentation output: {output_dir.resolve()}")
