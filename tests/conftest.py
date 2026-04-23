import pytest

@pytest.fixture(autouse=True)
def reset_import_cache():
    """Reset module import cache between tests to avoid state pollution."""
    import sys
    # Clear any previously imported state module
    mods_to_remove = [k for k in sys.modules if k.startswith('recall_agent')]
    for mod in mods_to_remove:
        del sys.modules[mod]
    yield
