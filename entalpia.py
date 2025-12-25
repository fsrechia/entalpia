#!/usr/bin/env python3
import math
import argparse
import sys

def calcular_entalpia(temp_c, umidade_rel):
    """Calcula a entalpia específica do ar úmido (kJ/kg)"""
    P_atm = 101.325  # kPa
    Cpa = 1.006      # kJ/kg·°C
    Cpv = 1.86       # kJ/kg·°C
    Lv = 2501.0      # kJ/kg
    
    # Pressão de Saturação (Magnus-Tetens)
    psat = 0.61121 * math.exp((17.67 * temp_c) / (temp_c + 243.5))
    # Pressão Parcial
    pv = (umidade_rel / 100.0) * psat
    # Razão de Mistura (w)
    w = 0.622 * (pv / (P_atm - pv))
    # Entalpia Específica
    h = (Cpa * temp_c) + w * (Lv + Cpv * temp_c)
    return h

def main():
    parser = argparse.ArgumentParser(
        description="Calculador de Entalpia para Otimização de Climatização",
        formatter_class=argparse.RawTextHelpFormatter
    )
    
    # Argumentos para condição interna
    parser.add_argument("-ti", "--temp-interna", type=float, required=True, help="Temperatura interna (°C)")
    parser.add_argument("-ui", "--umi-interna", type=float, required=True, help="Umidade interna (%)")
    
    # Argumentos para condição externa
    parser.add_argument("-te", "--temp-externa", type=float, required=True, help="Temperatura externa (°C)")
    parser.add_argument("-ue", "--umi-externa", type=float, required=True, help="Umidade externa (%)")

    args = parser.parse_args()

    h_int = calcular_entalpia(args.temp_interna, args.umi_interna)
    h_ext = calcular_entalpia(args.temp_externa, args.umi_externa)
    delta_h = h_int - h_ext

    # Formatação da saída no terminal
    print("-" * 45)
    print(f"{'CONDIÇÃO':<15} | {'TEMP':<7} | {'UMI':<5} | {'ENTALPIA':<10}")
    print("-" * 45)
    print(f"{'Interna (Casa)':<15} | {args.temp_interna:>5.1f}°C | {args.umi_interna:>3.0f}% | {h_int:>6.2f} kJ/kg")
    print(f"{'Externa (Rua)':<15} | {args.temp_externa:>5.1f}°C | {args.umi_externa:>3.0f}% | {h_ext:>6.2f} kJ/kg")
    print("-" * 45)

    if h_ext < h_int:
        print(f"\033[92m[DECISÃO] ABRA A JANELA!\033[0m")
        print(f"Ganho energético: {delta_h:.2f} kJ/kg de ar removido.")
    else:
        print(f"\033[91m[DECISÃO] MANTENHA FECHADO.\033[0m")
        print(f"Diferença desfavorável: {abs(delta_h):.2f} kJ/kg.")

if __name__ == "__main__":
    main()
