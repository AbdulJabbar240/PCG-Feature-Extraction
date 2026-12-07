# Python wrapper for original Grooby MATLAB PCG SQIs

Source: https://github.com/egrooby/Heart-and-Lung-Signal-Quality-Estimation

The only feature calculator is the source MATLAB `get_all_SQIs.m`. Python passes waveform and sampling frequency, receives the MATLAB one-row table encoded as JSON, then selects/exports MATLAB-defined fields. **Selecting features does not skip the unselected MATLAB calculations.**

## Windows setup

1. Install MATLAB locally, including any MATLAB toolboxes and external dependencies required by the repository.
2. Clone the original MATLAB source:

   `git clone https://github.com/egrooby/Heart-and-Lung-Signal-Quality-Estimation.git`
3. Use a MATLAB-compatible Python release and install dependencies:

   `python -m pip install matlabengine numpy soundfile`
4. Edit `REPO`, `PCG`, `FOLDER` in the example scripts.
5. Run `python single_sample.py` or `python multiple_samples.py`.

## API

- `available_features()` returns exact `SQI.<field>` names found in `get_all_SQIs.m`, not generic HRV names.
- `extract_array(signal, sample_rate, selected_features=None)` handles one 1D numerical waveform.
- `extract_single(wav_path, selected_features=None)` handles one mono WAV.
- `extract_batch(folder, selected_features=None, output_csv=..., recursive=True)` processes multiple WAVs with a single persistent MATLAB session and records per-file errors.

MATLAB vector outputs are exported as `<MATLAB_name>_1`, `<MATLAB_name>_2`, etc. CSV rows are recording-wise, not patient-wise.

**Limitations:** MATLAB is required; MATLAB toolboxes/models required by the original source must be available. The source was written for 10-second chest sounds and hard-codes neonatal heart-rate limits (70–220 bpm). The existing source's own resampling and other preprocessing are retained. For the user's 15-second pediatric PCGs, verify these assumptions, and do not silently trim recordings or change mathematical definitions. The wrapper has been syntax-tested, but not end-to-end tested against MATLAB in this environment.
