from photogrammetry import run_pipeline
import time

try:
    inicio = time.time()

    run_pipeline('scan_reenvio')

    print(f"Finalizado em {time.time() - inicio:.2f} segundos")
except Exception as e:
    print(f"Erro: {e}")