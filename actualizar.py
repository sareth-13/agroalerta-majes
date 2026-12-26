import json
import urllib.request
from datetime import datetime

# Coordenadas de Majes, Arequipa (Perú)
LAT = -16.36
LON = -72.19
URL = (
    f"https://api.open-meteo.com/v1/forecast?"
    f"latitude={LAT}&longitude={LON}"
    f"&daily=temperature_2m_max,temperature_2m_min,precipitation_sum"
    f"&hourly=relative_humidity_2m"
    f"&timezone=America%2FLima&forecast_days=7"
)

def obtener_clima():
    with urllib.request.urlopen(URL, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    daily = data["daily"]
    hourly = data["hourly"]
    temp_max = round(sum(daily["temperature_2m_max"]) / len(daily["temperature_2m_max"]), 1)
    temp_min = round(sum(daily["temperature_2m_min"]) / len(daily["temperature_2m_min"]), 1)
    lluvia_7d = round(sum(daily["precipitation_sum"]), 1)
    humedad = round(sum(hourly["relative_humidity_2m"]) / len(hourly["relative_humidity_2m"]))
    return {
        "temp_max_prom_c": temp_max,
        "temp_min_prom_c": temp_min,
        "lluvia_7d_mm": lluvia_7d,
        "humedad_rel_pct": humedad,
        "anomalia_lluvia": lluvia_7d >= 10.0,
        "anomalia_calor": temp_max >= 30.0,
    }

def main():
    with open("datos.json", "r", encoding="utf-8") as f:
        datos = json.load(f)

    try:
        clima = obtener_clima()
        datos["clima_actual"] = clima
        if clima["anomalia_lluvia"] and clima["anomalia_calor"]:
            datos["estado_enfen"] = "Alerta El Niño (Simulada por clima)"
        elif clima["anomalia_calor"]:
            datos["estado_enfen"] = "Vigilancia Calor"
        elif clima["anomalia_lluvia"]:
            datos["estado_enfen"] = "Vigilancia Lluvias"
        else:
            datos["estado_enfen"] = "Normal"
        print("Clima actualizado:", clima)
    except Exception as e:
        print("No se pudo actualizar el clima:", e)

    datos["ultima_actualizacion"] = datetime.now().strftime("%Y-%m-%d")

    with open("datos.json", "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
