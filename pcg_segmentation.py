"""PCG cardiac-cycle segmentation using the original MATLAB implementation.

This module exposes the Springer and Schmidt state sequences already used by
Heart-and-Lung-Signal-Quality-Estimation. It does not recalculate the SQI
features returned by pcg_features.py.

States:
    1 = S1
    2 = Systole
    3 = S2
    4 = Diastole
"""

from pathlib import Path
import csv

import numpy as np
from scipy.io import wavfile


STATE_NAMES = {1: "S1", 2: "Systole", 3: "S2", 4: "Diastole"}

# Consistent colours for the four cardiac-cycle states.
STATE_COLORS = {
    1: "tab:red",
    2: "tab:orange",
    3: "tab:blue",
    4: "tab:green",
}


class PCGSegmentationExtractor:
    def __init__(self, repo_path):
        self.repo_path = Path(repo_path).resolve()
        self.engine = None

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def start(self):
        if self.engine is not None:
            return
        if not self.repo_path.exists():
            raise FileNotFoundError(f"MATLAB repository not found: {self.repo_path}")

        try:
            import matlab.engine
        except ImportError as exc:
            raise ImportError(
                "MATLAB Engine for Python is required. Install it from your "
                "MATLAB installation before running segmentation."
            ) from exc

        self.engine = matlab.engine.start_matlab()
        self.engine.addpath(
            self.engine.genpath(str(self.repo_path)),
            nargout=0,
        )

    def close(self):
        if self.engine is not None:
            self.engine.quit()
            self.engine = None

    @staticmethod
    def _prepare_audio(samples):
        x = np.asarray(samples)
        if x.ndim > 1:
            x = x[:, 0]
        if np.issubdtype(x.dtype, np.integer):
            info = np.iinfo(x.dtype)
            scale = float(max(abs(info.min), info.max))
            x = x.astype(np.float64) / scale
        else:
            x = x.astype(np.float64)

        x = np.nan_to_num(x)
        if x.size == 0:
            raise ValueError("Empty PCG signal.")
        return x

    @staticmethod
    def _matlab_vector(values):
        import matlab
        return matlab.double(np.asarray(values, dtype=float).reshape(-1, 1).tolist())

    @staticmethod
    def _to_numpy(values, dtype=float):
        return np.asarray(values, dtype=dtype).reshape(-1)

    @staticmethod
    def _segments_from_states(states, fs, method):
        states = np.asarray(states, dtype=int).reshape(-1)
        if states.size == 0:
            return []

        changes = np.flatnonzero(np.diff(states) != 0) + 1
        starts = np.r_[0, changes]
        ends = np.r_[changes, states.size]

        rows = []
        cycle = 0

        for index, (start, end) in enumerate(zip(starts, ends), start=1):
            state = int(states[start])
            if state == 1:
                cycle += 1

            rows.append({
                "method": method,
                "segment_index": index,
                "cycle": cycle,
                "state": state,
                "state_name": STATE_NAMES.get(state, f"State_{state}"),
                "start_sample": int(start),
                "end_sample": int(end - 1),
                "start_time_sec": float(start / fs),
                "end_time_sec": float(end / fs),
                "duration_sec": float((end - start) / fs),
            })

        return rows

    def extract_array(self, samples, sample_rate):
        self.start()
        x = self._prepare_audio(samples)

        # The original get_all_SQIs.m resamples the PCG to 4000 Hz and then
        # to 1000 Hz before heart-rate estimation and segmentation.
        self.engine.workspace["py_pcg"] = self._matlab_vector(x)
        self.engine.workspace["py_fs"] = float(sample_rate)

        self.engine.eval(
            "py_pcg_4000 = resample(py_pcg, 4000, py_fs);"
            "py_pcg_1000 = resample(py_pcg_4000, 1000, 4000);"
            "py_pcg_1000(py_pcg_1000 == 0) = eps;"
            "py_seg_fs = 1000;"
            "py_max_hr = 220;"
            "py_min_hr = 70;"
            "[py_hr, py_sys] = getHeartRateSchmidt_modified("
            "py_pcg_1000, py_max_hr, py_min_hr, py_seg_fs);"
            "[py_springer_peaks, py_springer_states] = "
            "get_springer_hmm_peakpos_modified("
            "py_pcg_1000, py_seg_fs, py_hr, py_sys);"
            "[py_schmidt_peaks, py_schmidt_states] = "
            "get_schmidt_hmm_peakpos_modified("
            "py_pcg_1000, py_hr, py_sys, py_seg_fs);",
            nargout=0,
        )

        springer_states = self._to_numpy(
            self.engine.workspace["py_springer_states"], int
        )
        schmidt_states = self._to_numpy(
            self.engine.workspace["py_schmidt_states"], int
        )
        springer_peaks = self._to_numpy(
            self.engine.workspace["py_springer_peaks"], int
        )
        schmidt_peaks = self._to_numpy(
            self.engine.workspace["py_schmidt_peaks"], int
        )

        fs = 1000
        segments = (
            self._segments_from_states(springer_states, fs, "Springer")
            + self._segments_from_states(schmidt_states, fs, "Schmidt")
        )

        return {
            "segmentation_fs": fs,
            "heart_rate": float(self.engine.workspace["py_hr"]),
            "systolic_time_interval": float(self.engine.workspace["py_sys"]),
            "springer_states": springer_states,
            "schmidt_states": schmidt_states,
            "springer_peaks": springer_peaks,
            "schmidt_peaks": schmidt_peaks,
            "segments": segments,
        }

    def extract_single(self, wav_path):
        fs, samples = wavfile.read(str(wav_path))
        return self.extract_array(samples, int(fs))

    @staticmethod
    def save_boundaries(result, output_csv, filename=None):
        fields = [
            "filename", "method", "segment_index", "cycle", "state",
            "state_name", "start_sample", "end_sample", "start_time_sec",
            "end_time_sec", "duration_sec",
        ]
        with open(output_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for row in result["segments"]:
                item = {"filename": filename or ""}
                item.update(row)
                writer.writerow(item)

    def plot_single(self, wav_path, output_png="segmentation_example.png",
                    method="Springer", start_time=0.0, end_time=8.0):
        import matplotlib.pyplot as plt
        from matplotlib.patches import Patch

        original_fs, samples = wavfile.read(str(wav_path))
        result = self.extract_array(samples, int(original_fs))

        x = self._prepare_audio(samples)
        recording_duration = len(x) / float(original_fs)

        start_time = max(0.0, float(start_time))
        if end_time is None:
            end_time = recording_duration
        else:
            end_time = min(float(end_time), recording_duration)

        if end_time <= start_time:
            raise ValueError("end_time must be greater than start_time.")

        start_sample = int(start_time * original_fs)
        end_sample = int(end_time * original_fs)
        t = np.arange(start_sample, end_sample) / float(original_fs)
        y = x[start_sample:end_sample]

        method_name = method.capitalize()
        rows = [
            r for r in result["segments"]
            if r["method"] == method_name
            and r["end_time_sec"] > start_time
            and r["start_time_sec"] < end_time
        ]

        fig, ax = plt.subplots(figsize=(14, 5))
        ax.plot(t, y, linewidth=0.9, color="black", label="PCG")

        y_min, y_max = ax.get_ylim()
        label_y = y_max - 0.06 * (y_max - y_min)

        for row in rows:
            start = max(row["start_time_sec"], start_time)
            end = min(row["end_time_sec"], end_time)
            state = row["state"]
            color = STATE_COLORS.get(state, "gray")

            ax.axvspan(start, end, color=color, alpha=0.20)
            if end > start:
                ax.text(
                    (start + end) / 2,
                    label_y,
                    row["state_name"],
                    ha="center",
                    va="top",
                    fontsize=8,
                    rotation=90,
                )

        legend_handles = [
            Patch(facecolor=STATE_COLORS[state], alpha=0.35,
                  label=STATE_NAMES[state])
            for state in (1, 2, 3, 4)
        ]
        ax.legend(handles=legend_handles, loc="upper right", ncol=4)

        ax.set_title(
            f"{method_name} PCG Segmentation | "
            f"{start_time:.2f}-{end_time:.2f} s | "
            f"HR = {result['heart_rate']:.1f} bpm"
        )
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Amplitude")
        ax.set_xlim(start_time, end_time)
        fig.tight_layout()
        fig.savefig(output_png, dpi=300, bbox_inches="tight")
        plt.close(fig)

        return result

    def extract_batch(self, folder_path, output_csv="segmentation_boundaries.csv",
                      recursive=True):
        folder = Path(folder_path)
        wav_files = sorted(
            folder.rglob("*.wav") if recursive else folder.glob("*.wav")
        )
        if not wav_files:
            raise FileNotFoundError(f"No WAV files found in: {folder}")

        fields = [
            "patient_id", "location", "filename", "method", "segment_index",
            "cycle", "state", "state_name", "start_sample", "end_sample",
            "start_time_sec", "end_time_sec", "duration_sec",
        ]

        with open(output_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()

            for wav_path in wav_files:
                print(f"Segmenting: {wav_path.name}")
                result = self.extract_single(wav_path)
                stem = wav_path.stem
                patient_id = stem[:5]
                location = stem.split("_")[-1] if "_" in stem else ""

                for row in result["segments"]:
                    item = {
                        "patient_id": patient_id,
                        "location": location,
                        "filename": wav_path.name,
                    }
                    item.update(row)
                    writer.writerow(item)

        print(f"Saved segmentation boundaries to: {output_csv}")
