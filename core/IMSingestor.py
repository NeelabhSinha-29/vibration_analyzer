import numpy as np
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime
from typing import Iterator, Optional

SET_DIR_MAP = {
    1 : "1st_test/1st_test",
    2 : "2nd_test/2nd_test",
    3 : "3rd_test/4th_test/txt",
}

SET_CHANNEL = {1 : 8, 2 : 4, 3 : 4}

@dataclass
class Snapshot:
    """One 1-second vibration snapshot."""
    path: Path
    timestamp: Optional[datetime]
    data: np.ndarray
    
class IMSingestor:
    def __init__(self, root_dir : str | Path, set_num : int):
        self.set_num = set_num
        self.root_dir = Path(root_dir)
        self.data_file_path = self.root_dir / SET_DIR_MAP[set_num]
        self.expected_channels = SET_CHANNEL[set_num]

    def iter_files(self) -> Iterator[Path]:
        """
        Iterate over all vibration data files for the selected dataset
        in correct chronological order.

        Responsibility:
        - Discover raw data files on disk
        - Ignore non-data or hidden files
        - Ensure files are processed in time order
        - Yield file paths one at a time (streaming, not loading all data)

        Returns:
        - An iterator of Path objects, each pointing to one snapshot file
        """
        # Look inside the dataset directory
        files = [f for f in self.data_file_path.iterdir() if f.is_file()]
        # Keep only real files (ignore subfolders, junk, metadata)
        files = [f for f in files if not f.name.startswith(".")]

        # Parse the timestamp from each filename
        #    Filenames encode time like: YYYY.MM.DD.HH.MM.SS
        def parse_timestamp(p: Path) -> datetime:
            return datetime.strptime(p.name, "%Y.%m.%d.%H.%M.%S")

        files.sort(key=parse_timestamp)

        yield from files
            
    def load_array(self, path: Path) -> np.ndarray:
        """
        Load the vibration data from a single file into a 2D NumPy array.
        Parameters:
        - path: Path to a single vibration data file

        Returns:
        - A 2D array with shape (time_samples, channels)
        """

        arr = np.loadtxt(path)
        return arr
        
    def load_snapshot(self, path: Path) -> Snapshot:
        """
        Load a single snapshot from disk, including its timestamp and data array.

        Parameters: path: Path to a single vibration data file
        Returns: Snapshot object containing: timestamp (parsed from filename) and data (2D array)
        """
        timestamp = datetime.strptime(path.name, "%Y.%m.%d.%H.%M.%S")
        data = self.load_array(path)
        return Snapshot(path=path, timestamp=timestamp, data=data)


