# BioSim-MCP

Servidor MCP propio que permite a Claude cargar, simular y analizar
modelos bioquimicos (SBML/COPASI) usando BASICO como motor de calculo.

## Estado actual

- [x] Modulo COPASI/BASICO (simulacion, steady state, sensibilidad)
- [ ] Modulo NEURON (biofisica de neuronas individuales) - proximo
- [ ] Modulo Brian2/NEST (redes de neuronas)

## Herramientas expuestas

- load_model, model_summary, run_time_course, run_steady_state,
  set_parameter, run_sensitivities

## Instalacion

pip install -r requirements.txt
