"""Run and plot PCG segmentation for one recording."""

from pathlib import Path
from pcg_segmentation import PCGSegmentationExtractor

# Change these two paths for your computer.
REPO = r"C:\Users\ajab0006\Downloads\PCG_Features\Heart-and-Lung-Signal-Quality-Estimation"
PCG = r"C:\path\to\your\10034_PV.wav"

# Choose the exact time interval to display in the plots.
# Examples:
#   0 to 3 seconds: START_TIME = 0; END_TIME = 3
#   4 to 7 seconds: START_TIME = 4; END_TIME = 7
START_TIME = 0
END_TIME = 5

OUTPUT_DIR = Path("segmentation_output")
OUTPUT_DIR.mkdir(exist_ok=True)

with PCGSegmentationExtractor(REPO) as extractor:
    result = extractor.plot_single(
        PCG,
        output_png=OUTPUT_DIR / "springer_segmentation.png",
        method="Springer",
        start_time=START_TIME,
        end_time=END_TIME,
    )

    extractor.plot_single(
        PCG,
        output_png=OUTPUT_DIR / "schmidt_segmentation.png",
        method="Schmidt",
        start_time=START_TIME,
        end_time=END_TIME,
    )

    extractor.save_boundaries(
        result,
        OUTPUT_DIR / "segmentation_boundaries.csv",
        filename=Path(PCG).name,
    )

print("\nSegmentation completed.")
print(f"Estimated heart rate: {result['heart_rate']:.2f} bpm")
print(f"Springer states: {len(result['springer_states'])}")
print(f"Schmidt states: {len(result['schmidt_states'])}")
print(f"Boundary rows: {len(result['segments'])}")
print(f"Results saved in: {OUTPUT_DIR.resolve()}")
