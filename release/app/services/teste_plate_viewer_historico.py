"""
Compatibilidade com testes que carregam `services/teste_plate_viewer_historico.py`.

Reexporta PlateModel e constantes de status a partir de services.plate_viewer.
"""

from services.plate_viewer import (
    PlateModel,
    NEGATIVE,
    POSITIVE,
    INDETERMINADO,
    INVALID,
    CONTROL_CN,
    CONTROL_CP,
    EMPTY,
)

# Alias esperado pelos testes legados
INCONCLUSIVE = INDETERMINADO

__all__ = [
    "PlateModel",
    "NEGATIVE",
    "POSITIVE",
    "INCONCLUSIVE",
    "INVALID",
    "CONTROL_CN",
    "CONTROL_CP",
    "EMPTY",
]
