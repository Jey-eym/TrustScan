"""TrustScan core package."""
__version__ = "1.5.0"


def _guard_pandas() -> None:
    """On PCs where Windows blocks pandas' compiled files, the first import fails cleanly (ImportError) but later
    attempts, including scikit-learn's own, die with a confusing AttributeError. Detect that once, clean up, and make
    every later `import pandas` fail cleanly so that code which treats pandas as optional keeps working."""
    import importlib.abc
    import sys
    try:
        import pandas  # noqa: F401
    except Exception:
        for name in [k for k in sys.modules if k == "pandas" or k.startswith("pandas.")]:
            del sys.modules[name]

        class _BlockPandas(importlib.abc.MetaPathFinder):
            def find_spec(self, name, path, target=None):
                if name == "pandas" or name.startswith("pandas."):
                    raise ImportError("pandas is not usable on this computer")

        sys.meta_path.insert(0, _BlockPandas())


_guard_pandas()
