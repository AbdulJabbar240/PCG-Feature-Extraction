
from __future__ import annotations

from pathlib import Path
import csv
import json
import re

import numpy as np
import soundfile as sf


class PCGFeatureExtractor:

    def __init__(self, repo_path: str | Path):

        self.repo_path = Path(repo_path).expanduser().resolve()
        self._engine = None

        if not (self.repo_path / "get_all_SQIs.m").is_file():
            raise FileNotFoundError(
                f"Missing get_all_SQIs.m in {self.repo_path}"
            )

        try:
            import matlab.engine
        except ImportError as exc:
            raise RuntimeError(
                "MATLAB Engine is not installed."
            ) from exc

        # Start MATLAB Engine
        print("Starting MATLAB Engine...")

        self._engine = matlab.engine.start_matlab()

        try:

            # Add main repository
            self._engine.addpath(
                str(self.repo_path),
                nargout=0
            )

            # Main MATLAB folders
            main_folders = [
                "Get Signal Quality Features",
                "Heart Rate and Segmentation",
                "Breathing Rate and Segmentation"
            ]

            for folder in main_folders:

                folder_path = self.repo_path / folder

                if not folder_path.is_dir():
                    raise FileNotFoundError(folder_path)

                self._engine.addpath(
                    self._engine.genpath(str(folder_path)),
                    nargout=0
                )

            # Additional dependencies from previous work
            dependency_folders = [

                self.repo_path
                / "Past Work Code"
                / "signal-quality-assessment-of-heart-sound-signal-master"
                / "sampen",

                self.repo_path
                / "Past Work Code"
                / "Signal-Quality-Classification-master",

                self.repo_path
                / "Past Work Code"
                / "signal-quality-assessment-of-heart-sound-signal-master"
            ]

            for folder_path in dependency_folders:

                if folder_path.is_dir():

                    self._engine.addpath(
                        str(folder_path),
                        "-end",
                        nargout=0
                    )

                    print(f"Added: {folder_path.name}")

                else:

                    print(f"Missing folder: {folder_path}")

            self._engine.rehash(nargout=0)

            # Verify required MATLAB functions
            required_functions = [
                "get_all_SQIs",
                "get_entropy_modified",
                "sampen",
                "sampenc",
                "get_variance_score",
                "get_skewness_score",
                "get_kurtosis_score"
            ]

            missing_functions = []

            print("\nChecking MATLAB dependencies:")

            for function_name in required_functions:

                location = self._engine.which(
                    function_name,
                    nargout=1
                )

                if location:

                    print(f"[OK] {function_name}")
                    print(f"     {location}")

                else:

                    print(f"[MISSING] {function_name}")

                    missing_functions.append(function_name)

            if missing_functions:

                raise RuntimeError(
                    f"Missing MATLAB functions: "
                    f"{missing_functions}"
                )

            # Identify available features
            self._names = self._source_features()

            print(
                f"\nAvailable feature groups: "
                f"{len(self._names)}"
            )

            print("MATLAB Engine ready.\n")

        except Exception:

            self.close()
            raise

    # --------------------------------------------------
    # Get all available MATLAB feature names
    # --------------------------------------------------

    def _source_features(self) -> list[str]:

        source = (
            self.repo_path / "get_all_SQIs.m"
        ).read_text(errors="replace")

        # Remove MATLAB comments
        source = "\n".join(
            line.split("%", 1)[0]
            for line in source.splitlines()
        )

        names = re.findall(
            r"\bSQI\.([a-zA-Z]\w*)\b",
            source
        )

        # Remove duplicate names
        return list(dict.fromkeys(names))

    def available_features(self) -> list[str]:

        return self._names.copy()

    def print_available_features(self):

        print("\nAvailable MATLAB features:")

        for i, name in enumerate(self._names, 1):

            print(f"{i:3d}. {name}")

        print(f"\nTotal feature groups: {len(self._names)}")

    # --------------------------------------------------
    # Calculate original MATLAB features
    # --------------------------------------------------

    def _all(
        self,
        samples: np.ndarray,
        sample_rate: int
    ) -> dict:

        import matlab

        samples = np.asarray(
            samples,
            dtype=np.float64
        ).reshape(-1)

        if len(samples) < 2:

            raise ValueError(
                "PCG must contain at least two samples."
            )

        if not np.all(np.isfinite(samples)):

            raise ValueError(
                "PCG contains NaN or infinite values."
            )

        if not np.any(samples):

            raise ValueError(
                "PCG signal contains only zeros."
            )

        if sample_rate <= 0:

            raise ValueError(
                "Sampling frequency must be positive."
            )

        # Transfer PCG signal to MATLAB
        self._engine.workspace["py_pcg"] = matlab.double(
            samples.reshape(-1, 1).tolist()
        )

        self._engine.workspace["py_fs"] = float(
            sample_rate
        )

        try:

            # Call the original MATLAB function
            json_text = self._engine.eval(
                "jsonencode(table2struct("
                "get_all_SQIs(py_pcg, py_fs)))",
                nargout=1
            )

        finally:

            self._engine.eval(
                "clear py_pcg py_fs",
                nargout=0
            )

        data = json.loads(json_text)

        if not isinstance(data, dict):

            raise ValueError(
                "MATLAB did not return a one-row feature table."
            )

        return data

    # --------------------------------------------------
    # Convert MATLAB vectors into individual features
    # --------------------------------------------------

    @staticmethod
    def _flatten(obj, prefix="") -> dict:

        if isinstance(obj, dict):

            result = {}

            for key, value in obj.items():

                result.update(
                    PCGFeatureExtractor._flatten(
                        value,
                        f"{prefix}{key}"
                    )
                )

            return result

        if isinstance(obj, list):

            result = {}

            for i, value in enumerate(obj, 1):

                result.update(
                    PCGFeatureExtractor._flatten(
                        value,
                        f"{prefix}_{i}"
                    )
                )

            return result

        if obj is None:

            return {prefix: float("nan")}

        return {prefix: obj}

    # --------------------------------------------------
    # Extract features directly from a signal array
    # --------------------------------------------------

    def extract_array(
        self,
        samples,
        sample_rate: int,
        selected_features=None
    ) -> dict:

        if selected_features is None:

            names = self.available_features()

        else:

            names = list(selected_features)

        # Check selected feature names
        unknown = sorted(
            set(names) - set(self._names)
        )

        if unknown:

            raise ValueError(
                f"Unknown MATLAB features: {unknown}. "
                "Use available_features()."
            )

        if not names:

            return {}

        # Calculate original MATLAB feature table
        complete = self._all(
            np.asarray(samples),
            sample_rate
        )

        # Check whether MATLAB returned selected features
        absent = [
            name for name in names
            if name not in complete
        ]

        if absent:

            raise RuntimeError(
                f"MATLAB did not return features: {absent}"
            )

        # Retain selected features
        output = {}

        for name in names:

            output.update(
                self._flatten(
                    complete[name],
                    name
                )
            )

        return output

    # --------------------------------------------------
    # Extract features from one WAV recording
    # --------------------------------------------------

    def extract_single(
        self,
        file_path,
        selected_features=None
    ) -> dict:

        file_path = Path(file_path)

        if not file_path.is_file():

            raise FileNotFoundError(file_path)

        samples, fs = sf.read(
            str(file_path),
            always_2d=False
        )

        if np.asarray(samples).ndim != 1:

            raise ValueError(
                f"Expected a mono WAV: {file_path}"
            )

        print(f"\nRecording: {file_path.name}")
        print(f"Sampling frequency: {fs} Hz")
        print(f"Number of samples: {len(samples)}")
        print(f"Duration: {len(samples) / fs:.2f} seconds")

        return self.extract_array(
            samples,
            fs,
            selected_features
        )

    # --------------------------------------------------
    # Extract features from multiple WAV recordings
    # --------------------------------------------------

    def extract_batch(
        self,
        folder_path,
        selected_features=None,
        output_csv="pcg_features.csv",
        recursive=True
    ) -> list[dict]:

        folder = Path(folder_path)

        if not folder.is_dir():

            raise FileNotFoundError(folder)

        paths = (
            folder.rglob("*")
            if recursive
            else folder.glob("*")
        )

        paths = sorted(
            path for path in paths
            if path.is_file()
            and path.suffix.lower() == ".wav"
        )

        if not paths:

            raise FileNotFoundError(
                f"No WAV files found in {folder}"
            )

        print(f"\nTotal recordings: {len(paths)}")

        rows = []
        successful = 0
        failed = 0

        for i, path in enumerate(paths, 1):

            print(
                f"\n[{i}/{len(paths)}] {path.name}",
                flush=True
            )

            row = {
                "filename": path.name,
                "file_path": str(path),
                "error": ""
            }

            try:

                features = self.extract_single(
                    path,
                    selected_features
                )

                row.update(features)

                successful += 1

                print(
                    f"Extracted {len(features)} features"
                )

            except Exception as exc:

                failed += 1

                row["error"] = (
                    f"{type(exc).__name__}: {exc}"
                )

                print(f"Extraction failed: {exc}")

            rows.append(row)

        # Identify all CSV columns
        keys = [
            "filename",
            "file_path",
            "error"
        ] + sorted({
            key
            for row in rows
            for key in row
            if key not in (
                "filename",
                "file_path",
                "error"
            )
        })

        output_path = Path(output_csv)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Save features
        with output_path.open(
            "w",
            newline="",
            encoding="utf-8"
        ) as f:

            writer = csv.DictWriter(
                f,
                fieldnames=keys
            )

            writer.writeheader()
            writer.writerows(rows)

        print("\nExtraction summary")
        print(f"Total recordings: {len(paths)}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Saved to: {output_path}")

        return rows

    # --------------------------------------------------
    # Close MATLAB Engine
    # --------------------------------------------------

    def close(self):

        if self._engine is not None:

            self._engine.quit()
            self._engine = None

            print("MATLAB Engine closed.")

    def __enter__(self):

        return self

    def __exit__(self, *_):

        self.close()
