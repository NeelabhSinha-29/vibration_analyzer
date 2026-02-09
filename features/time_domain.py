import numpy as np

def rms(x: np.ndarray) -> float:
    """Calculate the Root Mean Square (RMS) of a 1D signal."""
    x = np.asarray(x)
    return np.sqrt(np.mean(x**2))
                   
def peak_to_peak(x: np.ndarray) -> float:
    """Calculate the Peak-to-Peak (P2P) value of a 1D signal."""
    x = np.asarray(x)
    return np.max(x) - np.min(x)

def crest_factor(x: np.ndarray) -> float:
    """Calculate the Crest Factor (CF) of a 1D signal."""
    x = np.asarray(x)
    rms_value = rms(x)
    if rms_value == 0:
        return 0.0
    return np.max(np.abs(x)) / rms_value

def kurtosis_pearson(x: np.ndarray) -> float:
    """Calculate the Pearson's Kurtosis of a 1D signal."""
    x = np.asarray(x)
    mu = np.mean(x)
    var = np.mean((x - mu)**2)
    if var == 0:
        return 0.0
    kurt = np.mean((x - mu)**4) / (var**2)
    return kurt