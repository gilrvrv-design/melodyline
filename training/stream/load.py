"""Reads the data set's pickles without running their code: numpy arrays are built, every
other class becomes an empty holder of its state."""
import bz2, pickle, io, sys, glob
import numpy as np

class Holder:
    def __init__(self, *a, **k): self.args = a
    def __setstate__(self, state): self.state = state
    def __reduce__(self): raise TypeError
OK = {("numpy.core.multiarray", "_reconstruct"): np.core.multiarray._reconstruct,
      ("numpy", "ndarray"): np.ndarray, ("numpy", "dtype"): np.dtype,
      ("collections", "OrderedDict"): dict}
class Safe(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) in OK: return OK[(module, name)]
        return type(name, (Holder,), {"__module__": "held"})
def load(path):
    return Safe(io.BytesIO(bz2.open(path).read()), encoding="latin1").load()

if __name__ == "__main__":
    for f in sys.argv[1:]:
        x = load(f)
        print(type(x), len(x) if hasattr(x, "__len__") else "")
        for e in (x if isinstance(x, (tuple, list)) else [x]):
            if isinstance(e, np.ndarray): print(e.dtype, e.shape, e[:5])
            else: print(type(e).__name__, getattr(e, "state", None) if not isinstance(getattr(e,"state",None),dict) else list(e.state.items())[:12])
