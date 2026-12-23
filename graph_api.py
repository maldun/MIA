"""The v1 routes of IF-104 under their old name (G-V4.KOKORO.FOLDER T-17): the routes are mia_kokoro/web/graph_api.py; this is MIA's use of them, under her guard
(mia_graph_web). Unlike the stand-ins of the other moved modules it is not the core's module object: the core's routes take the agent's access check."""
try:
    from .mia_graph_web import create_graph_blueprint  # noqa: F401  the old name
except ImportError:
    from mia_graph_web import create_graph_blueprint  # noqa: F401
