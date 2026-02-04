import json
import traceback
try:
    from app.main import run_pipeline
except Exception:
    traceback.print_exc()
else:
    try:
        res = run_pipeline('Prueba diagnóstico', 'i2311822@continental.edu.pe')
        print(json.dumps(res, ensure_ascii=False, indent=2))
    except Exception:
        traceback.print_exc()
