from types import SimpleNamespace


def new_response(model):
    """Return a fresh object for one request's response.

    The routes validate it against `model` (their response_model) by reading its attributes,
    the same way they read the model class before, but each request now gets its own object.
    """
    return SimpleNamespace()
