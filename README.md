# PCG Feature Extraction and Cardiac-Cycle Segmentation

A Python workflow for extracting handcrafted and signal-quality features and exposing cardiac-cycle segmentation from phonocardiogram (PCG) recordings using the MATLAB framework provided in the **Heart-and-Lung-Signal-Quality-Estimation** repository.

This repository provides a Python interface around the original MATLAB feature extraction functions, making it easier to process individual PCG recordings or complete folders of recordings, select specific feature groups, extract all available features, and organize the resulting features for subsequent statistical analysis or machine learning.

The repository also supports datasets containing **multiple PCG recordings from the same patient** by retaining recording-level features together with patient identifiers.

---

## Overview

Handcrafted signal features remain useful in PCG analysis for signal-quality assessment, conventional machine learning, model interpretation, and combination with deep representations.

The original MATLAB implementation provides a large collection of signal-quality and handcrafted feature calculations. However, processing large PCG datasets directly through MATLAB can require additional data handling and organization.

This repository provides a Python interface that:

- Connects Python to the original MATLAB implementation using the MATLAB Engine API
- Extracts handcrafted and signal-quality features from PCG recordings
- Supports individual WAV recordings
- Supports batch processing of folders containing multiple recordings
- Allows extraction of selected feature groups
- Allows extraction of all available feature groups
- Converts MATLAB outputs into Python-compatible numerical features
- Expands vector-valued features into individual numerical columns
- Preserves recording-level information
- Supports extraction of patient identifiers from filenames
- Supports multiple recordings belonging to the same patient
- Exports extracted features to CSV for subsequent analysis

The underlying feature definitions and MATLAB algorithms remain those of the original MATLAB implementation. This repository focuses on providing a convenient Python interface and dataset-level extraction workflow.

---

## Repository Structure

```text
PCG-Feature-Extraction/
│
├── Features_extraction.ipynb
├── pcg_features.py
├── single_sample.py
├── multiple_samples.py
├── README.md
└── .gitignore
```

### `Features_extraction.ipynb`

The main interactive notebook for demonstrating and running the feature extraction workflow.

This is the recommended starting point for users who want to explore the available features and test the extraction pipeline.

### `pcg_features.py`

The main Python backend.

It handles:

- MATLAB Engine initialization
- MATLAB repository path configuration
- PCG WAV loading
- Communication with the original MATLAB functions
- Execution of `get_all_SQIs`
- MATLAB-to-Python data conversion
- Feature selection
- Flattening of vector-valued features
- Single-recording extraction
- Batch feature extraction

Users normally do not need to modify this file.

### `single_sample.py`

A minimal example for extracting features from one PCG WAV recording.

### `multiple_samples.py`

An example for processing a folder containing multiple PCG recordings.

It can also preserve patient-level information when several recordings belong to the same patient.

---

## Original MATLAB Implementation

The feature calculations used by this project are based on the MATLAB implementation available in:

**Heart-and-Lung-Signal-Quality-Estimation**

Original repository:

```text
https://github.com/egrooby/Heart-and-Lung-Signal-Quality-Estimation
```

The original MATLAB repository should be downloaded separately and its location supplied to the Python interface.

This repository does **not** reimplement or claim authorship of the underlying MATLAB feature extraction algorithms. It provides a Python interface and data-processing workflow around the original implementation.

Users should review the original repository, its documentation, associated publications, and licensing conditions before using the feature extraction methods in their own work.

---

## Requirements

The workflow requires both **Python and MATLAB**.

### Python

A recent Python environment with the required packages installed.

Core Python dependencies include:

```text
numpy
pandas
soundfile
jupyter
```

Install them using:

```bash
pip install numpy pandas scipy matplotlib soundfile jupyter
```

### MATLAB

A working MATLAB installation is required because the feature calculations are executed using the original MATLAB functions.

The MATLAB Engine API for Python must be available in the same Python environment used to run this project.

The original MATLAB implementation uses functions from several MATLAB components and supporting source files. The exact requirements may depend on the features being extracted and the MATLAB version being used.

Users should ensure that all dependencies required by the original MATLAB repository are available before running large-scale extraction.

---

## Installation

### 1. Clone this Repository

```bash
git clone https://github.com/AbdulJabbar240/PCG-Feature-Extraction.git
```

Then enter the project directory:

```bash
cd PCG-Feature-Extraction
```

---

### 2. Obtain the Original MATLAB Repository

Clone the original implementation separately:

```bash
git clone https://github.com/egrooby/Heart-and-Lung-Signal-Quality-Estimation.git
```

For example, your local directory structure may be:

```text
research/
│
├── PCG-Feature-Extraction/
│
│   ├── pcg_features.py
│   ├── Features_extraction.ipynb
│   ├── single_sample.py
│   └── multiple_samples.py
│
└── Heart-and-Lung-Signal-Quality-Estimation/
```

The MATLAB repository does not need to be copied into this repository.

---

## Recommended Usage

The easiest way to start is with:

```text
Features_extraction.ipynb
```

Start Jupyter Notebook:

```bash
jupyter notebook
```

Open `Features_extraction.ipynb` and run the cells sequentially.

The Python scripts can also be used directly without Jupyter.

---

## Configure the MATLAB Repository

Set the path to the original MATLAB repository:

```python
REPO = r"C:\research\Heart-and-Lung-Signal-Quality-Estimation"
```

Replace the example path with the actual location on your computer.

---

## Viewing Available Feature Groups

The available feature groups can be inspected before extraction:

```python
from pcg_features import PCGFeatureExtractor

REPO = r"C:\research\Heart-and-Lung-Signal-Quality-Estimation"

with PCGFeatureExtractor(REPO) as extractor:

    available_features = extractor.available_features()

    for i, feature in enumerate(available_features, 1):
        print(f"{i:3d}. {feature}")
```

This allows users to identify the feature groups they want to extract.

---

## Selecting Features

Feature selection is controlled using `selected_features`.

For example:

```python
selected_features = [
    "audio_var",
    "audio_zcr",
    "audio_skew",
    "power_freq_centroid",
    "power_hn"
]
```

Only these feature groups will be returned.

### Using Fewer Features

Simply remove feature names:

```python
selected_features = [
    "audio_var",
    "audio_zcr"
]
```

### Adding More Features

Add the required feature names:

```python
selected_features = [
    "audio_var",
    "audio_zcr",
    "audio_skew",
    "audio_kurtosis",
    "audio_se",
    "audio_periodicity_heart",
    "power_freq_centroid",
    "power_hn",
    "power_max_freq",
    "wav_RMSSD"
]
```

### Extracting All Available Features

To request all available feature groups:

```python
selected_features = None
```

No changes to `pcg_features.py` are required when changing the feature selection.

---

## Single-Recording Feature Extraction

For one PCG recording:

```python
from pcg_features import PCGFeatureExtractor

REPO = r"C:\research\Heart-and-Lung-Signal-Quality-Estimation"
PCG = r"C:\research\pcg\10034_PV.wav"

selected_features = [
    "audio_var",
    "audio_zcr",
    "audio_skew",
    "power_freq_centroid",
    "power_hn"
]

with PCGFeatureExtractor(REPO) as extractor:

    features = extractor.extract_single(
        PCG,
        selected_features=selected_features
    )

    for name, value in features.items():
        print(f"{name}: {value}")
```

To extract all available features:

```python
with PCGFeatureExtractor(REPO) as extractor:

    features = extractor.extract_single(
        PCG,
        selected_features=None
    )
```

---

## Processing Multiple PCG Recordings

The batch workflow can process a directory containing multiple WAV recordings.

For example:

```text
pcg/
│
├── 10034_AV.wav
├── 10034_MV.wav
├── 10034_PV.wav
├── 10034_TV.wav
├── 10035_AV.wav
├── 10035_MV.wav
├── 10035_PV.wav
└── 10035_TV.wav
```

Feature extraction can then be performed using:

```python
from pcg_features import PCGFeatureExtractor

REPO = r"C:\research\Heart-and-Lung-Signal-Quality-Estimation"
FOLDER = r"C:\research\pcg"

selected_features = [
    "audio_var",
    "audio_zcr",
    "audio_skew",
    "power_freq_centroid",
    "power_hn"
]

with PCGFeatureExtractor(REPO) as extractor:

    extractor.extract_batch(
        folder_path=FOLDER,
        selected_features=selected_features,
        output_csv="pcg_features.csv",
        recursive=True
    )
```

Each WAV recording is processed independently and represented by its own feature vector.

---


## PCG Cardiac-Cycle Segmentation

The repository also exposes the cardiac-cycle segmentation already implemented in the original MATLAB repository. The Python wrapper does not introduce a new segmentation algorithm. It calls the original Springer and Schmidt implementations so the segmentation is consistent with the MATLAB SQI calculations.

The four states are:

| State | Cardiac phase |
|---:|---|
| 1 | S1 |
| 2 | Systole |
| 3 | S2 |
| 4 | Diastole |

The segmentation module returns contiguous state boundaries with the method, cycle number, state, start/end samples, start/end times and duration. Batch output also contains the patient ID, auscultation location and filename.

### Run One Segmentation Example

Edit the two paths at the top of `segmentation_example.ipynb`:

```python
REPO = r"C:\\research\\Heart-and-Lung-Signal-Quality-Estimation"
PCG = r"C:\\research\\pcg\\10034_PV.wav"
```

Then run:

```bash
python segmentation_example.ipynb
```

The script creates:

```text
segmentation_output/
├── segmentation_boundaries.csv
├── springer_segmentation.png
└── schmidt_segmentation.png
```

The PNG files overlay the state regions on the PCG waveform for visual inspection. By default the first 8 seconds are displayed.

### Run Segmentation Together With the Single-Sample Example

In `single_sample.py`, set:

```python
RUN_SEGMENTATION = True
```

Then run:

```bash
python single_sample.py
```

This keeps the existing feature extraction and additionally produces the segmentation CSV and example plots.

### Batch Segmentation

In `multiple_samples.py`, batch segmentation is disabled by default because it can take additional time. To enable it, set:

```python
RUN_SEGMENTATION = True
```

Then run:

```bash
python multiple_samples.py
```

The segmentation boundaries are saved to `segmentation_boundaries.csv`. Each WAV file remains recording-level and the filename convention is used to retain patient ID and auscultation location.

### Segmentation and SQI Features

`pcg_features.py` remains responsible for the numerical handcrafted and SQI features returned by `get_all_SQIs.m`, including segmentation-derived SQI fields already present in the MATLAB table. `pcg_segmentation.py` is intentionally separate and only exposes the actual Springer and Schmidt state sequences and their boundaries. This avoids calculating the same SQI features twice.

---

## Multiple Recordings From the Same Patient

Biomedical PCG datasets commonly contain multiple recordings from the same patient.

For example:

```text
10034_AV.wav
10034_MV.wav
10034_PV.wav
10034_TV.wav
```

All four recordings belong to patient:

```text
10034
```

In this example naming convention:

```text
10034_AV.wav
^^^^^
Patient ID
```

the first five characters represent the patient identifier.

The recording suffix may represent the auscultation location:

```text
AV = Aortic valve area
MV = Mitral valve area
PV = Pulmonary valve area
TV = Tricuspid valve area
```

The batch workflow can therefore organize the extracted data as:

| patient_id | location | filename | feature_1 | feature_2 | ... |
|---|---|---|---:|---:|---|
| 10034 | AV | 10034_AV.wav | value | value | ... |
| 10034 | MV | 10034_MV.wav | value | value | ... |
| 10034 | PV | 10034_PV.wav | value | value | ... |
| 10034 | TV | 10034_TV.wav | value | value | ... |
| 10035 | AV | 10035_AV.wav | value | value | ... |
| 10035 | MV | 10035_MV.wav | value | value | ... |

This preserves both the **patient identity** and the **individual recording identity**.

---

## Why Recording-Level Features Are Preserved

Multiple recordings from the same patient should not automatically be averaged during feature extraction.

Different recordings may contain complementary information because they can correspond to different auscultation locations or recording conditions.

The recommended workflow is therefore:

```text
Patient
   |
   +-- AV recording --> Feature vector
   |
   +-- MV recording --> Feature vector
   |
   +-- PV recording --> Feature vector
   |
   +-- TV recording --> Feature vector
```

Patient-level aggregation or fusion can then be performed later depending on the downstream task.

Possible strategies include:

- Mean feature aggregation
- Median aggregation
- Maximum/minimum aggregation
- Location-aware feature concatenation
- Probability-level aggregation
- Learned feature fusion

The extraction stage itself remains recording-level so that information is not unnecessarily discarded.

---

## Important Consideration for Machine Learning

When multiple recordings originate from the same patient, **patient identity must be considered during dataset splitting**.

Recordings from one patient should not be divided between training and testing sets.

For example, this should be avoided:

```text
Training:
10034_AV.wav
10034_MV.wav

Testing:
10034_PV.wav
10034_TV.wav
```

This would place recordings from the same patient in both training and testing data and could introduce patient-level data leakage.

Instead:

```text
Training:
10034_AV.wav
10034_MV.wav
10034_PV.wav
10034_TV.wav

Testing:
10035_AV.wav
10035_MV.wav
10035_PV.wav
10035_TV.wav
```

All recordings from a patient should remain within the same dataset partition.

---

## Patient ID Extraction

If the first five characters of each filename represent the patient identifier:

```python
df["patient_id"] = (
    df["filename"]
    .astype(str)
    .str[:5]
)
```

For:

```text
10034_AV.wav
10034_MV.wav
10034_PV.wav
10034_TV.wav
```

the resulting patient ID is:

```text
10034
```

---

## Recording Location Extraction

For filenames following:

```text
PATIENTID_LOCATION.wav
```

the recording location can be extracted using:

```python
df["location"] = (
    df["filename"]
    .astype(str)
    .str.replace(".wav", "", regex=False)
    .str.split("_")
    .str[-1]
)
```

For example:

```text
10034_AV.wav -> AV
10034_MV.wav -> MV
10034_PV.wav -> PV
10034_TV.wav -> TV
```

---

## Feature Groups and Numerical Features

An important distinction should be made between a **feature group** and an individual **numerical feature**.

Some MATLAB outputs contain a single numerical value.

For example:

```text
audio_var
audio_zcr
audio_skew
```

Other feature groups can contain vectors with multiple values.

For example, a feature group such as:

```text
mfcc_mean_coeffs
```

may contain several coefficients.

The Python interface automatically flattens these vector-valued outputs into separate numerical columns.

Conceptually:

```text
mfcc_mean_coeffs
        |
        +-- mfcc_mean_coeffs_1
        +-- mfcc_mean_coeffs_2
        +-- mfcc_mean_coeffs_3
        +-- ...
```

Therefore, selecting a certain number of MATLAB feature groups does **not necessarily produce the same number of numerical columns**.

The final number of numerical features may be larger because vector-valued feature groups are expanded.

---

## Output Format

For a single recording, features are returned as a Python dictionary:

```python
{
    "audio_var": value,
    "audio_zcr": value,
    "audio_skew": value,
    ...
}
```

For batch processing, the results can be stored in CSV format.

A typical dataset may look like:

```text
patient_id,location,filename,audio_var,audio_zcr,audio_skew,...
10034,AV,10034_AV.wav,...
10034,MV,10034_MV.wav,...
10034,PV,10034_PV.wav,...
10034,TV,10034_TV.wav,...
10035,AV,10035_AV.wav,...
```

The resulting table can then be used for:

- Statistical analysis
- Feature selection
- Conventional machine learning
- Signal-quality modelling
- Feature-level fusion
- Combination with deep-learning embeddings

---

## Supported Input

The current workflow is designed for PCG recordings stored as WAV files:

```text
.wav
```

For batch extraction, WAV files can be located in the specified directory and, when recursive processing is enabled, its subdirectories.

---

## Example End-to-End Workflow

```text
                         PCG Dataset
                              |
                              v
                 +-------------------------+
                 | Individual WAV files    |
                 +-------------------------+
                              |
                              v
                 +-------------------------+
                 | Python interface        |
                 | pcg_features.py         |
                 +-------------------------+
                              |
                              v
                 +-------------------------+
                 | MATLAB Engine           |
                 +-------------------------+
                              |
                              v
                 +-------------------------+
                 | Original MATLAB         |
                 | get_all_SQIs            |
                 +-------------------------+
                              |
                              v
                 +-------------------------+
                 | Handcrafted / SQI       |
                 | feature groups          |
                 +-------------------------+
                              |
                              v
                 +-------------------------+
                 | Flatten vector-valued   |
                 | feature outputs         |
                 +-------------------------+
                              |
                              v
                 +-------------------------+
                 | Recording-level feature |
                 | table                   |
                 +-------------------------+
                              |
                              v
                 +-------------------------+
                 | Patient ID + location   |
                 +-------------------------+
                              |
                              v
                 +-------------------------+
                 | CSV / downstream ML     |
                 +-------------------------+
```

---

## Example Dataset Organization

A recommended dataset structure is:

```text
dataset/
│
├── 10034_AV.wav
├── 10034_MV.wav
├── 10034_PV.wav
├── 10034_TV.wav
│
├── 10035_AV.wav
├── 10035_MV.wav
├── 10035_PV.wav
├── 10035_TV.wav
│
└── ...
```

The corresponding extracted feature table retains one row for each recording while using `patient_id` to identify recordings originating from the same patient.

---

## Notes and Limitations

1. MATLAB is required because the underlying feature calculations are performed using the original MATLAB implementation.

2. The MATLAB Engine API for Python must be correctly configured.

3. Some feature groups may depend on specific MATLAB toolboxes or supporting functions included with the original implementation.

4. Feature availability can depend on the original MATLAB source code and its dependencies.

5. Users should test the extraction pipeline on a small number of recordings before processing a large dataset.

6. This repository does not automatically determine clinical labels from PCG recordings.

7. Patient ID extraction assumes that the dataset follows the specified filename convention.

8. If a different filename convention is used, the patient-ID extraction logic should be modified accordingly.

9. Patient-level aggregation is intentionally kept separate from recording-level feature extraction.

10. The extracted features should be validated for the population and application in which they are used.

---

## Reproducibility

For reproducible experiments, users should document:

- MATLAB version
- Python version
- MATLAB toolbox versions
- Version or commit of the original MATLAB repository
- Sampling frequency of the PCG recordings
- Recording duration
- Preprocessing applied before feature extraction
- Selected feature groups
- Patient-ID convention
- Dataset splitting strategy
- Patient-level aggregation method, when applicable

This is particularly important when comparing feature-based models across datasets or patient populations.

---

## Data Privacy

No patient recordings or identifiable clinical data are included in this repository.

Users working with clinical PCG datasets are responsible for ensuring that data processing, storage, and sharing comply with the relevant institutional ethics approvals and data-governance requirements.

Generated feature files should also be reviewed before public sharing if they contain patient identifiers or other potentially identifiable information.

---

## Citation and Acknowledgement

The underlying PCG feature calculations are based on the original **Heart-and-Lung-Signal-Quality-Estimation** MATLAB implementation by Grooby and collaborators.

Original repository:

```text
https://github.com/egrooby/Heart-and-Lung-Signal-Quality-Estimation
```

If this Python workflow is used in research, users should review the original repository and cite the relevant publications associated with the original feature extraction and signal-quality methodology.

This repository provides a Python interface and dataset-processing workflow around the original MATLAB implementation. It does not claim authorship of the underlying MATLAB feature extraction algorithms.

---

## Author

**Abdul Jabbar**  
PhD Researcher  
Monash University, Australia

Research areas:

- Biomedical signal processing
- Phonocardiography
- Electrocardiography
- Deep learning
- Multimodal learning
- AI-assisted cardiovascular screening

---

## Intended Use

This repository is intended primarily for research and methodological development involving PCG signal analysis.

It can be used as a feature-extraction stage before:

```text
PCG
 |
 v
Handcrafted / SQI Features
 |
 +-------------------------+
 |                         |
 v                         v
Conventional ML       Deep Embeddings
 |                         |
 +------------+------------+
              |
              v
        Feature Fusion
              |
              v
      Classification /
      Quality Assessment
```

The repository should not be considered a clinical diagnostic system.
