"""Run and plot PCG segmentation for one recording."""

from pathlib import Path
from pcg_segmentation import PCGSegmentationExtractor

# Change these two paths for your computer.
REPO = r"C:\Users\ajab0006\Downloads\PCG_Features\Heart-and-Lung-Signal-Quality-Estimation"
PCG = r"C:\path\to\your\10034_PV.wav"

OUTPUT_DIR = Path("segmentation_output")
OUTPUT_DIR.mkdir(exist_ok=True)

with PCGSegmentationExtractor(REPO) as extractor:
    result = extractor.plot_single(
        PCG,
        output_png=OUTPUT_DIR / "springer_segmentation.png",
        method="Springer",
        max_seconds=8,
    )

    extractor.plot_single(
        PCG,
        output_png=OUTPUT_DIR / "schmidt_segmentation.png",
        method="Schmidt",
        max_seconds=8,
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
