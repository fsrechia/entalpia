#!/usr/bin/env python3
import math
import argparse

def calcular_dados(temp_c, ur):
    """Calcula Entalpia (kJ/kg) e Ponto de Orvalho (°C)"""
    P_atm = 101.325 # kPa
    
    # Pressão de Saturação (Magnus-Tetens)
    psat = 0.61121 * math.exp((17.67 * temp_c) / (temp_c + 243.5))
    pv = (ur / 100.0) * psat
    
    # Razão de Mistura (w)
    w = 0.622 * (pv / (P_atm - pv))
    
    # Entalpia (h)
    h = (1.006 * temp_c) + w * (2501.0 + 1.86 * temp_c)
    
    # Ponto de Orvalho (Dew Point)
    b, c = 17.67, 243.5
    gamma = math.log(ur/100.0) + (b * temp_c) / (c + temp_c)
    dp = (c * gamma) / (b - gamma)
    
    return h, dp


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
    parser = argparse.ArgumentParser(description="Análise Psicrométrica CLI")
    parser.add_argument("-ti", "--temp-interna", type=float, required=True)
    parser.add_argument("-ui", "--umi-interna", type=float, required=True)
    parser.add_argument("-te", "--temp-externa", type=float, required=True)
    parser.add_argument("-ue", "--umi-externa", type=float, required=True)
    args = parser.parse_args()

    h_int, dp_int = calcular_dados(args.temp_interna, args.umi_interna)
    h_ext, dp_ext = calcular_dados(args.temp_externa, args.umi_externa)
    
    conf_int = avaliar_conforto(args.temp_interna, args.umi_interna, dp_int)
    conf_ext = avaliar_conforto(args.temp_externa, args.umi_externa, dp_ext)

    # Tabela Comparativa Estilizada
    print("\n" + "="*72)
    print(f"{'LOCAL':<12} | {'TEMP':<7} | {'UMI':<5} | {'ENTALPIA':<10} | {'P.ORVALHO':<10} | {'CONFORT'}")
    print("-" * 72)
    print(f"{'Casa (Int)':<12} | {args.temp_interna:>5.1f}°C | {args.umi_interna:>3.0f}% | {h_int:>6.2f} kJ/kg | {dp_int:>7.1f}°C | {conf_int}")
    print(f"{'Rua (Ext)':<12} | {args.temp_externa:>5.1f}°C | {args.umi_externa:>3.0f}% | {h_ext:>6.2f} kJ/kg | {dp_ext:>7.1f}°C | {conf_ext}")
    print("="*72)

    # Lógica de Decisão
    delta_h = h_int - h_ext
    if h_ext < h_int:
        if conf_ext == "Ideal":
            print(f"\033[92m[RECOMENDAÇÃO] ABRA A JANELA. Ganho de {delta_h:.2f} kJ/kg com ar de qualidade.\033[0m")
        else:
            print(f"\033[93m[AVISO] ECONOMIA VS CONFORTO. Ganho de {delta_h:.2f} kJ/kg, mas o ar externo está '{conf_ext}'.\033[0m")
    else:
        print(f"\033[91m[BLOQUEIO] MANTENHA FECHADO. O ar da rua tem {abs(delta_h):.2f} kJ/kg a MAIS de energia.\033[0m")
    print()

if __name__ == "__main__":
    main()
