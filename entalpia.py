#!/usr/bin/env python3
import math
import argparse

# Constante de Pressão Padrão (Nível do mar).
# Mude isto se estiver em altitude! (Ex: Curitiba = 91.0, SP = 92.5)
PRESSAO_ATM_LOCAL = 101.325  # kPa

def calcular_psat(temp_c):
    return 0.61121 * math.exp((17.67 * temp_c) / (temp_c + 243.5))

def calcular_dados_psicrometricos(temp_c, ur):
    # Proteção contra log(0)
    ur = max(0.001, ur)
    
    psat = calcular_psat(temp_c)
    pv = (ur / 100.0) * psat
    
    # Proteção contra divisão por zero se pv igualar a pressão atm (impossível na Terra, mas seguro p/ código)
    denom = PRESSAO_ATM_LOCAL - pv
    if denom <= 0:
        w = 0.0
    else:
        w = 0.622 * (pv / denom)
    
    h = (1.006 * temp_c) + w * (2501.0 + 1.86 * temp_c)
    
    # Cálculo do Ponto de Orvalho
    b, c = 17.67, 243.5
    gamma = math.log(ur/100.0) + (b * temp_c) / (c + temp_c)
    dew_point = (c * gamma) / (b - gamma)
    
    return h, dew_point

def avaliar_conforto(temp, ur, dp):
    msgs = []
    
    # ASHRAE 55 simplificado
    if not (20 <= temp <= 26):
        msgs.append(f"Temp Ruim ({temp}°C)")
    
    if not (30 <= ur <= 70):
        msgs.append(f"Umidade Ruim ({ur}%)")
        
    if dp > 20: # 18 é limiar, 20 é opressivo, 24 é insuportável
        msgs.append(f"Abafado (DP {dp:.1f}°C)")
    
    if not msgs:
        return "CONFORTO IDEAL"
    
    return " | ".join(msgs)

def main():
    parser = argparse.ArgumentParser(description="Otimizador de Climatização: Entalpia + Conforto")
    parser.add_argument("-ti", "--temp-interna", type=float, required=True)
    parser.add_argument("-ui", "--umi-interna", type=float, required=True)
    parser.add_argument("-te", "--temp-externa", type=float, required=True)
    parser.add_argument("-ue", "--umi-externa", type=float, required=True)
    # Adicionado argumento opcional para pressão/altitude
    parser.add_argument("-p", "--pressao", type=float, default=101.325, help="Pressão atm local em kPa (Padrão: 101.325)")
    
    args = parser.parse_args()
    
    global PRESSAO_ATM_LOCAL
    PRESSAO_ATM_LOCAL = args.pressao

    h_int, dp_int = calcular_dados_psicrometricos(args.temp_interna, args.umi_interna)
    h_ext, dp_ext = calcular_dados_psicrometricos(args.temp_externa, args.umi_externa)
    
    status_conforto = avaliar_conforto(args.temp_externa, args.umi_externa, dp_ext)

    print(f"\n{'PARÂMETRO':<15} | {'INTERNO':<15} | {'EXTERNO'}")
    print("-" * 55)
    print(f"{'Entalpia':<15} | {h_int:>6.2f} kJ/kg    | {h_ext:>6.2f} kJ/kg")
    print(f"{'Ponto Orvalho':<15} | {dp_int:>6.1f} °C       | {dp_ext:>6.1f} °C")
    print(f"{'Status':<15} | {'Reference':^15} | {status_conforto}")
    print("-" * 55)

    delta_h = h_int - h_ext

    # Lógica de Decisão Híbrida Refinada
    if delta_h > 2.0: # Histerese mínima de 2kJ/kg para valer a pena
        if status_conforto == "CONFORTO IDEAL":
             print(f"\033[92m[DECISÃO] ABRA A JANELA: Ar externo retira calor e é agradável (Delta H: {delta_h:.2f}).\033[0m")
        else:
             print(f"\033[93m[DECISÃO] TROCA TÉRMICA EFICIENTE, MAS DESCONFORTÁVEL.\033[0m")
             print(f"O ar externo resfria o ambiente (Delta H: {delta_h:.2f}), mas vai introduzir desconforto: {status_conforto}.")
    elif abs(delta_h) <= 2.0:
        print(f"\033[94m[DECISÃO] NEUTRO: Diferença de entalpia insignificante. Mantenha janelas fechadas.\033[0m")
    else:
        print(f"\033[91m[DECISÃO] MANTENHA FECHADO: Ar externo adiciona carga térmica (Delta H: {delta_h:.2f}).\033[0m")

if __name__ == "__main__":
    main()
