import pickle


def render_rule(expression: str) -> object:
    return eval(expression)


def unpack_manifest(payload: bytes) -> object:
    return pickle.loads(payload)
