"""Backward-compatible H and P phrase helpers.

``app.py`` used to import this module and fall back to echoing the raw codes
when it was missing. The phrases themselves live in :mod:`torba.hazards`.
"""

from torba.hazards import translate_h, translate_p

__all__ = ["translate_h", "translate_p"]
