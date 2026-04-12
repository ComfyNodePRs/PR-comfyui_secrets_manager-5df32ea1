"""ComfyUI Secrets Manager - V3 Custom Node Extension."""

__all__ = ["comfy_entrypoint", "WEB_DIRECTORY"]

__author__ = """Perzeuss"""
__email__ = "hi@perzeuss.me"
__version__ = "0.0.1"

try:
    from .src.comfyui_secrets_manager.nodes import comfy_entrypoint  # noqa: F401
except ImportError:
    comfy_entrypoint = None  # type: ignore[assignment]

WEB_DIRECTORY = "./web"
