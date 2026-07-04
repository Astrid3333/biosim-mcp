from __future__ import annotations

import json
import os
from typing import Any, Optional

from mcp.server.fastmcp import FastMCP

import basico

mcp = FastMCP("biosim-mcp")

_STATE: dict[str, Any] = {
    "model_path": None,
    "model_name": None,
}


def _require_model() -> None:
    if _STATE["model_path"] is None:
        raise RuntimeError(
            "No hay ningun modelo cargado todavia. Usa la herramienta "
            "'load_model' primero con la ruta a un archivo SBML (.xml) o "
            "COPASI (.cps)."
        )


def _dataframe_to_records(df) -> list[dict[str, Any]]:
    df = df.reset_index()
    return json.loads(df.to_json(orient="records"))


@mcp.tool()
def load_model(path: str) -> dict[str, Any]:
    """Carga un modelo COPASI (.cps) o SBML (.xml) desde disco."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"No se encontro el archivo: {path}")
    basico.load_model(path)
    _STATE["model_path"] = path
    _STATE["model_name"] = os.path.basename(path)
    return {"status": "ok", "model": _STATE["model_name"], "path": path}


@mcp.tool()
def model_summary() -> dict[str, Any]:
    """Resumen del modelo activo: especies, reacciones, compartimentos, parametros."""
    _require_model()
    return {
        "model": _STATE["model_name"],
        "species": _dataframe_to_records(basico.get_species()),
        "reactions": _dataframe_to_records(basico.get_reactions()),
        "compartments": _dataframe_to_records(basico.get_compartments()),
        "global_parameters": _dataframe_to_records(basico.get_parameters()),
    }


@mcp.tool()
def run_time_course(duration: float = 10.0, steps: int = 100) -> dict[str, Any]:
    """Corre una simulacion determinista (time course)."""
    _require_model()
    result = basico.run_time_course(duration=duration, values=steps)
    return {
        "model": _STATE["model_name"],
        "duration": duration,
        "steps": steps,
        "data": _dataframe_to_records(result),
    }


@mcp.tool()
def run_steady_state() -> dict[str, Any]:
    """Calcula el estado estacionario."""
    _require_model()
    result = basico.task_steadystate.run_steadystate()
    return {
        "model": _STATE["model_name"],
        "steady_state_result_code": result,
        "species_concentrations": _dataframe_to_records(basico.get_species()),
    }


@mcp.tool()
def set_parameter(name: str, value: float) -> dict[str, Any]:
    """Cambia el valor inicial de un parametro/especie."""
    _require_model()
    basico.set_parameters(name=name, initial_value=value)
    return {"status": "ok", "parameter": name, "new_value": value}


@mcp.tool()
def run_sensitivities(target: Optional[str] = None) -> dict[str, Any]:
    """Analisis de sensibilidad."""
    _require_model()
    result = basico.run_sensitivities(target=target) if target else basico.run_sensitivities()
    return {"model": _STATE["model_name"], "target": target, "data": _dataframe_to_records(result)}


if __name__ == "__main__":
    mcp.run()
