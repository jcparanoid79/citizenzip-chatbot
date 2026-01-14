import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
import src.main as sm

if sm.initialize_qa_system():
    res = sm.handle_query("¿Cómo solicito la Constancia de No Inhabilitado?", sm.qa_chain)
    print("\n--- RESPONSE ---")
    print(res.get("result"))
else:
    print("Init failed")
