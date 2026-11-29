import sys
from pathlib import Path

# Permite importar os módulos da API (app.py, model_service.py) nos testes.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
