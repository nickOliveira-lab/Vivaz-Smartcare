from typing import Optional

def avaliar_evento(tipo:str, payload: dict) -> Optional[dict]:
    """
    Analisa um evento e decide se deve gerar um alerta.
    Retorna None se não há alerta, ou um dict com {"nivel":...} se há
    """

    if tipo == "sos":
        return {"nivel": "critico"}

    if tipo == "queda":
        return {"nivel":"critico"}

    if tipo == "batimento":
        bpm = payload.get('bpm')
        if bpm is None:
            return None
        if bpm < 50 or bpm >130:
            return {"nivel":"critico"}
        if bpm < 60 or bpm > 100:
            return {"nivel":"atencao"}
        return None

    if tipo == "gps":
        return None # Poe enquanto, GPS não gera alerta sozinho

    return None