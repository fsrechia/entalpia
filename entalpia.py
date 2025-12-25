#!/usr/bin/env python3
import math
import argparse

def calcular_psat(temp_c):
    return 0.61121 * math.exp((17.67 * temp_c) / (temp_c + 243.5))

def calcular_dados_psicrometricos(temp_c, ur):
    psat = calcular_psat(temp_c)
    pv = (ur / 100.0) * psat
    w = 0.622 * (pv / (101.325 - pv))
    h = (1.006 * temp_c) + w * (2501.0 + 1.86 * temp_c)
    
    # Cálculo do Ponto de Orvalho (Dew Point) - Aproximação de Magnus
    b, c = 17.67, 243.5
    gamma = math.log(ur/100.0) + (b * temp_c) / (c + temp_c)
    dew_point = (c * gamma) / (b - gamma)
    
    return h, dew_point

def avaliar_conforto(temp, ur, dp):
    # Critérios baseados em ASHRAE 55 simplificado
    temp_ok = 20 <= temp <= 26
    ur_ok = 30 <= ur <= 70
    dp_ok = dp <= 18  # Acima de 18°C começa a ficar "abafado"
    
    if not temp_ok: return "Fora da faixa de temperatura (20-26°C)"
    if not ur_ok: return "Umidade extrema (Ideal: 30-70%)"
    if not dp_ok: return "Ponto de Orvalho muito alto (Ar muito pesado/úmido)"
    return "CONFORTO IDEAL"

def main():
    parser = argparse.ArgumentParser(description="Otimizador de Climatização: Entalpia + Conforto")
    parser.add_argument("-ti", "--temp-interna", type=float, required=True)
    parser.add_argument("-ui", "--umi-interna", type=float, required=True)
    parser.add_argument("-te", "--temp-externa", type=float, required=True)
    parser.add_argument("-ue", "--umi-externa", type=float, required=True)
    args = parser.parse_args()

    h_int, dp_int = calcular_dados_psicrometricos(args.temp_interna, args.umi_interna)
    h_ext, dp_ext = calcular_dados_psicrometricos(args.temp_externa, args.umi_externa)
    
    status_conforto = avaliar_conforto(args.temp_externa, args.umi_externa, dp_ext)

    print(f"\n{'PARÂMETRO':<15} | {'INTERNO':<12} | {'EXTERNO'}")
    print("-" * 45)
    print(f"{'Entalpia':<15} | {h_int:>6.2f} kJ/kg | {h_ext:>6.2f} kJ/kg")
    print(f"{'Ponto Orvalho':<15} | {dp_int:>6.1f} °C    | {dp_ext:>6.1f} °C")
    print(f"{'Status Conforto':<15} | {'-':^12} | {status_conforto}")
    print("-" * 45)

    # Lógica de Decisão Híbrida
    if h_ext < h_int and status_conforto == "CONFORTO IDEAL":
        print(f"\033[92m[DECISÃO] ABRA A JANELA: Economia + Conforto garantidos.\033[0m")
    elif h_ext < h_int:
        print(f"\033[93m[DECISÃO] ECONOMIA VS CONFORTO: Entalpia externa é menor, mas o ar é ruim ({status_conforto}).\033[0m")
        print("Sugestão: Use o AC Portátil fechado para desumidificar.")
    else:
        print(f"\033[91m[DECISÃO] MANTENHA TUDO FECHADO: Ar externo mais 'energético' que o interno.\033[0m")

if __name__ == "__main__":
    main()
