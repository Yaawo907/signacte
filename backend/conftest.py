# Désactive le plugin pytest de web3 qui conflicte avec eth_typing
collect_ignore = []


def pytest_configure(config):
    # Supprime le plugin web3 s'il est présent (conflit eth_typing)
    try:
        from _pytest.config import ExitCode  # noqa
        config.pluginmanager.set_blocked("web3")
    except Exception:
        pass
