import random
import math  # Importar o módulo math
import pandas as pd
import pulp

# Etapa 1: Otimização Exata dos Intervalos ECj (CMR)
model_intervals = pulp.LpProblem("Otimizar_Intervalos_ECj", pulp.LpMaximize)

# Variáveis de decisão inteiras para EC1, EC2, EC3, EC4, EC5, EC6
EC1 = pulp.LpVariable('EC1', lowBound=1, upBound=720, cat='Integer')  # Intervalo máximo possível para EC1
EC2 = pulp.LpVariable('EC2', lowBound=1, upBound=360, cat='Integer')  # Intervalo máximo possível para EC2
EC3 = pulp.LpVariable('EC3', lowBound=1, upBound=360, cat='Integer')
EC4 = pulp.LpVariable('EC4', lowBound=1, upBound=360, cat='Integer')
EC5 = pulp.LpVariable('EC5', lowBound=1, upBound=360, cat='Integer')
EC6 = pulp.LpVariable('EC6', lowBound=1, upBound=360, cat='Integer')

# Função objetivo: maximizar a soma dos intervalos EC1, EC2, ..., EC6
model_intervals += EC1 + EC2 + EC3 + EC4 + EC5 + EC6, "Maximizar_Intervalos"

# Restrições para os intervalos (valores fictícios)
model_intervals += 9.22e-13 * EC1 + 1.86e-11 * EC2 + 5.66e-10 * EC3 + \
                   3.86e-11 * EC4 + 1.32e-10 * EC5 + 8.79e-15 * EC6 <= 1.1549e-6, "Restricao_Intervalos"

# Resolver o problema
model_intervals.solve()

# Recuperar os valores ótimos de EC1, EC2, EC3, EC4, EC5, EC6
EC1_value = pulp.value(EC1)
EC2_value = pulp.value(EC2)
EC3_value = pulp.value(EC3)
EC4_value = pulp.value(EC4)
EC5_value = pulp.value(EC5)
EC6_value = pulp.value(EC6)

# Definir os valores de ECj para o time tabling
ECj = [EC1_value, EC1_value, EC2_value, EC2_value, EC3_value, EC3_value, EC4_value, EC4_value, EC5_value, EC5_value, EC6_value, EC6_value]

print(f"Valores ótimos para ECj: {EC1_value}, {EC2_value}, {EC3_value}, {EC4_value}, {EC5_value}, {EC6_value}")

import random
import math  # Importar o módulo math
import pandas as pd

# Parâmetros do problema
D = 3600  # Número total de períodos
CD = 15000  # Custo do dia de indisponibilidade
FD = 50000  # Faturamento por dia disponível

# Definir as atividades AtvSk
AtvSk = ['AtvSVS', 'AtvSVR', 'AtvSC1', 'AtvSC2', 'AtvSP1', 'AtvSP2', 'AtvSF1', 'AtvSF2', 'AtvSH1', 'AtvSH2', 'AtvSA1', 'AtvSA2']
ESk = [720, 720, 720, 720, 360, 360, 360, 360, 360, 360, 360, 360]
CSk = [10000, 10000, 25000, 25000, 25000, 25000, 15000, 15000, 5000, 5000, 15000, 15000]
LSk = ['L3', 'L4', 'L3', 'L4', 'L1', 'L2', 'L1', 'L2', 'L1', 'L2', 'L1', 'L2']
QSk = [4, 4, 8, 8, 3, 3, 4, 4, 3, 3, 6, 6]

# Definir as atividades de manutenção CMR (AtvCj)
AtvCj = ['AtvCVS', 'AtvCVR', 'AtvCC1', 'AtvCC2', 'AtvCP1', 'AtvCP2', 'AtvCF1', 'AtvCF2', 'AtvCH1', 'AtvCH2', 'AtvCA1', 'AtvCA2']
ECj = [EC1_value, EC1_value, EC2_value, EC2_value, EC3_value, EC3_value, EC4_value, EC4_value, EC5_value, EC5_value, EC6_value, EC6_value]
CCj = [2000, 2000, 5000, 5000, 1000, 1000, 1000, 1000, 500, 500, 4000, 4000]  # Custos das manutenções
LCJ = ['L3', 'L4', 'L3', 'L4', 'L1', 'L2', 'L1', 'L2', 'L1', 'L2', 'L1', 'L2']  # Locais das manutenções
QCj = [2, 2, 4, 4, 2, 2, 3, 3, 2, 2, 3, 3]  # Número de trabalhadores necessários por manutenção

# Parâmetros para atividades preparatórias
AtvRm = ['AtvR1', 'AtvR2', 'AtvR3', 'AtvR4']
LRm = ['L1', 'L2', 'L3', 'L4']  # Locais das manutenções
CRm = [10000, 10000, 15000, 15000]  # Custos das atividades preparatórias
QRm = [10, 10, 8, 8]  # Trabalhadores necessários para cada atividade preparatória

# Quantidade total de trabalhadores disponíveis
Q = 36
QLL = [24, 24, 20, 20]  # Limitação por local (L1, L2, L3, L4)

# Definir os períodos bloqueados (calendário de indisponibilidade)

# Se D==1440 
"""
periodos_bloqueados = list(range(91, 121)) + \
                        list(range(211, 241)) + \
                        list(range(331, 361)) + \
                        list(range(451, 481)) + \
                        list(range(571, 601)) + \
                        list(range(691, 721)) + \
                        list(range(811, 841)) + \
                        list(range(931, 961)) + \
                        list(range(1051, 1081)) + \
                        list(range(1171, 1201)) + \
                        list(range(1291, 1321)) + \
                        list(range(1411, 1441))  
"""

# Se D==3600
periodos_bloqueados = list(range(91, 121)) + \
                        list(range(211, 241)) + \
                        list(range(331, 361)) + \
                        list(range(451, 481)) + \
                        list(range(571, 601)) + \
                        list(range(691, 721)) + \
                        list(range(811, 841)) + \
                        list(range(931, 961)) + \
                        list(range(1051, 1081)) + \
                        list(range(1171, 1201)) + \
                        list(range(1291, 1321)) + \
                        list(range(1411, 1441)) + \
                        list(range(1531, 1561)) + \
                        list(range(1651, 1681)) + \
                        list(range(1771, 1801)) + \
                        list(range(1891, 1921)) + \
                        list(range(2011, 2041)) + \
                        list(range(2131, 2161)) + \
                        list(range(2251, 2281)) + \
                        list(range(2371, 2401)) + \
                        list(range(2491, 2521)) + \
                        list(range(2611, 2641)) + \
                        list(range(2731, 2761)) + \
                        list(range(2851, 2881)) + \
                        list(range(2971, 3001)) + \
                        list(range(3091, 3121)) + \
                        list(range(3211, 3241)) + \
                        list(range(3331, 3361)) + \
                        list(range(3451, 3481)) + \
                        list(range(3571, 3601))


# Se D==5400
"""
periodos_bloqueados = list(range(91, 121)) + \
                        list(range(211, 241)) + \
                        list(range(331, 361)) + \
                        list(range(451, 481)) + \
                        list(range(571, 601)) + \
                        list(range(691, 721)) + \
                        list(range(811, 841)) + \
                        list(range(931, 961)) + \
                        list(range(1051, 1081)) + \
                        list(range(1171, 1201)) + \
                        list(range(1291, 1321)) + \
                        list(range(1411, 1441)) + \
                        list(range(1531, 1561)) + \
                        list(range(1651, 1681)) + \
                        list(range(1771, 1801)) + \
                        list(range(1891, 1921)) + \
                        list(range(2011, 2041)) + \
                        list(range(2131, 2161)) + \
                        list(range(2251, 2281)) + \
                        list(range(2371, 2401)) + \
                        list(range(2491, 2521)) + \
                        list(range(2611, 2641)) + \
                        list(range(2731, 2761)) + \
                        list(range(2851, 2881)) + \
                        list(range(2971, 3001)) + \
                        list(range(3091, 3121)) + \
                        list(range(3211, 3241)) + \
                        list(range(3331, 3361)) + \
                        list(range(3451, 3481)) + \
                        list(range(3571, 3601)) + \
                        list(range(3691, 3721)) + \
                        list(range(3811, 3841)) + \
                        list(range(3931, 3961)) + \
                        list(range(4051, 4081)) + \
                        list(range(4171, 4201)) + \
                        list(range(4291, 4321)) + \
                        list(range(4411, 4441)) + \
                        list(range(4531, 4561)) + \
                        list(range(4651, 4681)) + \
                        list(range(4771, 4801)) + \
                        list(range(4891, 4921)) + \
                        list(range(5011, 5041)) + \
                        list(range(5131, 5161)) + \
                        list(range(5251, 5281)) + \
                        list(range(5371, 5401))
"""

# Se D==10800
"""
periodos_bloqueados = list(range(91, 121)) + \
                        list(range(211, 241)) + \
                        list(range(331, 361)) + \
                        list(range(451, 481)) + \
                        list(range(571, 601)) + \
                        list(range(691, 721)) + \
                        list(range(811, 841)) + \
                        list(range(931, 961)) + \
                        list(range(1051, 1081)) + \
                        list(range(1171, 1201)) + \
                        list(range(1291, 1321)) + \
                        list(range(1411, 1441)) + \
                        list(range(1531, 1561)) + \
                        list(range(1651, 1681)) + \
                        list(range(1771, 1801)) + \
                        list(range(1891, 1921)) + \
                        list(range(2011, 2041)) + \
                        list(range(2131, 2161)) + \
                        list(range(2251, 2281)) + \
                        list(range(2371, 2401)) + \
                        list(range(2491, 2521)) + \
                        list(range(2611, 2641)) + \
                        list(range(2731, 2761)) + \
                        list(range(2851, 2881)) + \
                        list(range(2971, 3001)) + \
                        list(range(3091, 3121)) + \
                        list(range(3211, 3241)) + \
                        list(range(3331, 3361)) + \
                        list(range(3451, 3481)) + \
                        list(range(3571, 3601)) + \
                        list(range(3691, 3721)) + \
                        list(range(3811, 3841)) + \
                        list(range(3931, 3961)) + \
                        list(range(4051, 4081)) + \
                        list(range(4171, 4201)) + \
                        list(range(4291, 4321)) + \
                        list(range(4411, 4441)) + \
                        list(range(4531, 4561)) + \
                        list(range(4651, 4681)) + \
                        list(range(4771, 4801)) + \
                        list(range(4891, 4921)) + \
                        list(range(5011, 5041)) + \
                        list(range(5131, 5161)) + \
                        list(range(5251, 5281)) + \
                        list(range(5371, 5401)) + \
                        list(range(5491, 5521)) + \
                        list(range(5611, 5641)) + \
                        list(range(5731, 5761)) + \
                        list(range(5851, 5881)) + \
                        list(range(5971, 6001)) + \
                        list(range(6091, 6121)) + \
                        list(range(6211, 6241)) + \
                        list(range(6331, 6361)) + \
                        list(range(6451, 6481)) + \
                        list(range(6571, 6601)) + \
                        list(range(6691, 6721)) + \
                        list(range(6811, 6841)) + \
                        list(range(6931, 6961)) + \
                        list(range(7051, 7081)) + \
                        list(range(7171, 7201)) + \
                        list(range(7291, 7321)) + \
                        list(range(7411, 7441)) + \
                        list(range(7531, 7561)) + \
                        list(range(7651, 7681)) + \
                        list(range(7771, 7801)) + \
                        list(range(7891, 7921)) + \
                        list(range(8011, 8041)) + \
                        list(range(8131, 8161)) + \
                        list(range(8251, 8281)) + \
                        list(range(8371, 8401)) + \
                        list(range(8491, 8521)) + \
                        list(range(8611, 8641)) + \
                        list(range(8731, 8761)) + \
                        list(range(8851, 8881)) + \
                        list(range(8971, 9001)) + \
                        list(range(9091, 9121)) + \
                        list(range(9211, 9241)) + \
                        list(range(9331, 9361)) + \
                        list(range(9451, 9481)) + \
                        list(range(9571, 9601)) + \
                        list(range(9691, 9721)) + \
                        list(range(9811, 9841)) + \
                        list(range(9931, 9961)) + \
                        list(range(10051, 10081)) + \
                        list(range(10171, 10201)) + \
                        list(range(10291, 10321)) + \
                        list(range(10411, 10441)) + \
                        list(range(10531, 10561)) + \
                        list(range(10651, 10681)) + \
                        list(range(10771, 10801))
"""

# Função para gerar solução inicial
def gerar_solucao_inicial():
    Xdk = {(d, k): 0 for d in range(1, D + 1) for k in range(len(AtvSk))}
    Xcj = {(d, j): 0 for d in range(1, D + 1) for j in range(len(AtvCj))}

    # Colocar as atividades Sk em intervalos regulares com base em ESk
    for k in range(len(AtvSk)):
        for i in range(1, int(D // ESk[k]) + 1):
            d = i * ESk[k]
            # Se o período não estiver bloqueado, alocar atividade
            while d in periodos_bloqueados:
                d -= 1  # Procurar o próximo período disponível
                if d > D:  # Se passar do limite de períodos, parar
                    break
            if d <= D:
                Xdk[(d, k)] = 1

    # Colocar as atividades Cj em intervalos regulares com base em ECj
    for j in range(len(AtvCj)):
        for i in range(1, int(D // ECj[j]) + 1):
            d = i * ECj[j]
            while d in periodos_bloqueados:
                d -= 1  # Procurar o próximo período disponível
                if d > D:
                    break
            if d <= D:
                Xcj[(d, j)] = 1

    return Xdk, Xcj

# Função para determinar penalização em caso de violação dos intervalos máximos
def calcular_penalizacao_intervalo(Xdk, Xcj, ESk, ECj):
    penalizacao_total = 0
    penalizacao_por_violacao = 1e6  # Valor da penalização por violação

    # Verificar intervalos para AtvSk
    for k in range(len(AtvSk)):
        dias_atividade = [d for d in range(1, D + 1) if Xdk[(d, k)] == 1]

        # Penalização se não houver manutenção entre [D - ESk[k]] e D
        if not any(D - ESk[k] <= d <= D for d in dias_atividade):
            penalizacao_total += penalizacao_por_violacao
            print(f"[Penalização] AtvSk[{k}] sem manutenção entre [D-{int(ESk[k])}] e D.")

        # Penalizar intervalos que ultrapassam ESk[k]
        for i in range(1, len(dias_atividade)):
            intervalo = dias_atividade[i] - dias_atividade[i - 1]
            if intervalo > ESk[k]:
                # Penalizar apenas o número de dias que ultrapassou o intervalo
                excesso = intervalo - ESk[k]
                penalizacao_total += penalizacao_por_violacao #* excesso
                print(f"[Penalização] Intervalo inválido de {intervalo} dias para AtvSk[{k}]. Excesso: {excesso} dias.")

    # Verificar intervalos para AtvCj
    for j in range(len(AtvCj)):
        dias_atividade = [d for d in range(1, D + 1) if Xcj[(d, j)] == 1]

        # Penalização se não houver manutenção entre [D - ECj[j]] e D
        if not any(D - ECj[j] <= d <= D for d in dias_atividade):
            penalizacao_total += penalizacao_por_violacao
            print(f"[Penalização] AtvCj[{j}] sem manutenção entre [D-{int(ECj[j])}] e D.")

        # Penalizar intervalos que ultrapassam ECj[j]
        for i in range(1, len(dias_atividade)):
            intervalo = dias_atividade[i] - dias_atividade[i - 1]
            if intervalo > ECj[j]:
                # Penalizar apenas o número de dias que ultrapassou o intervalo
                excesso = intervalo - ECj[j]
                penalizacao_total += penalizacao_por_violacao #* excesso
                print(f"[Penalização] Intervalo inválido de {intervalo} dias para AtvCj[{j}]. Excesso: {excesso} dias.")

    return penalizacao_total

# Função para calcular penalizações por violações de quantidade de trabalhadores (total e por local)
def calcular_penalizacao_trabalhadores(Xdk, Xcj, Xrm):
    penalizacao_trabalhadores = 0

    # Criar um dicionário que mapeia locais para limites de trabalhadores
    limite_trabalhadores_por_local = {
        'L1': QLL[0],
        'L2': QLL[1],
        'L3': QLL[2],
        'L4': QLL[3]
    }

    # Iterar por cada período
    for d in range(1, D + 1):
        # Quantidade total de trabalhadores necessária neste período
        total_trabalhadores = sum(Xdk[(d, k)] * QSk[k] for k in range(len(AtvSk))) + \
                              sum(Xcj[(d, j)] * QCj[j] for j in range(len(AtvCj))) + \
                              sum(Xrm[(d, m)] * QRm[m] for m in range(len(AtvRm)))
        
        # Penalização por ultrapassar a quantidade total de trabalhadores disponíveis (Q)
        if total_trabalhadores > Q:
            penalizacao_trabalhadores += 10000000  # Penalização alta para exceder trabalhadores
            print(f"[Penalização] Excesso de trabalhadores no período {d}: {total_trabalhadores} > {Q}")

        # Quantidade de trabalhadores por local neste período
        trabalhadores_por_local = {local: 0 for local in limite_trabalhadores_por_local.keys()}  # Iniciar contagem de trabalhadores por local

        # Somar trabalhadores necessários por local para AtvSk
        for k in range(len(AtvSk)):
            if Xdk[(d, k)] == 1:
                local = LSk[k]  # Local associado à atividade Sk
                trabalhadores_por_local[local] += QSk[k]  # Adicionar a quantidade de trabalhadores dessa atividade ao local

        # Somar trabalhadores necessários por local para AtvCj
        for j in range(len(AtvCj)):
            if Xcj[(d, j)] == 1:
                local = LCJ[j]  # Local associado à atividade Cj
                trabalhadores_por_local[local] += QCj[j]  # Adicionar a quantidade de trabalhadores dessa atividade ao local
                
        # Somar trabalhadores necessários por local para AtvRm (atividades preparatórias)
        for m in range(len(AtvRm)):
            if Xrm[(d, m)] == 1:
                local = LRm[m]
                trabalhadores_por_local[local] += QRm[m]

        # Verificar se ultrapassou a quantidade de trabalhadores disponível por local
        for local, trabalhadores in trabalhadores_por_local.items():
            limite_local = limite_trabalhadores_por_local[local]  # Pegar o limite do local no dicionário
            if trabalhadores > limite_local:
                penalizacao_trabalhadores += 10000000  # Penalização alta para exceder trabalhadores por local
                print(f"[Penalização] Excesso de trabalhadores no local {local} no período {d}: {trabalhadores} > {limite_local}")

    return penalizacao_trabalhadores

# Função de avaliação (maximizando o lucro)
def avaliar_solucao(Xdk, Xcj, Xrm):
    custo_manutencao = (
                       sum(Xdk[(d, k)] * CSk[k] for d in range(1, D + 1) for k in range(len(AtvSk))) + \
                       sum(Xcj[(d, j)] * CCj[j] for d in range(1, D + 1) for j in range(len(AtvCj))) + \
                       sum(Xrm[(d, m)] * CRm[m] for d in range(1, D + 1) for m in range(len(AtvRm)))
                       ) 

    # Custo de indisponibilidade    
    indisponibilidade = sum(CD for d in range(1, D + 1) if any(Xdk[(d, k)] + Xcj[(d, j)] > 0 for k in range(len(AtvSk)) for j in range(len(AtvCj)) for m in range(len(AtvRm))))

    # Faturamento dos dias disponíveis    
    faturamento_disponibilidade = sum(FD for d in range(1, D + 1) if all(Xdk[(d, k)] + Xcj[(d, j)] == 0 for k in range(len(AtvSk)) for j in range(len(AtvCj)) for m in range(len(AtvRm))))

    # Calcular a penalização de intervalo
    penalizacao_intervalo = calcular_penalizacao_intervalo(Xdk, Xcj, ESk, ECj)

    # Calcular penalizações por violações de trabalhadores
    penalizacao_trabalhadores = calcular_penalizacao_trabalhadores(Xdk, Xcj, Xrm)

    # Exibir a penalização total (debug)
    print(f"Penalização total por violações de intervalo: {penalizacao_intervalo}")
    print(f"Penalização total por violações de trabalhadores: {penalizacao_trabalhadores}")

    lucro = faturamento_disponibilidade - custo_manutencao - indisponibilidade - penalizacao_intervalo - penalizacao_trabalhadores
    return lucro

def ajustar_solucao_para_restricoes(Xdk, Xcj, Xrm, ESk, ECj, Q, QLL, periodos_bloqueados):
    """
    Ajusta a solução inicial para remover violações de restrições.
    1) Restrições de intervalo: Adiantar atividades que excedem o intervalo permitido.
    2) Restrições de trabalhadores: Remover excessos de trabalhadores por local.
    """

    # Função para mover a atividade para o primeiro período disponível anterior
    def mover_para_periodo_disponivel(X, dia_atual, idx, tipo):
        novo_d = dia_atual
        while novo_d in periodos_bloqueados:
            novo_d -= 1
            if novo_d < 1:
                raise ValueError(f"Não há períodos disponíveis para mover a atividade {idx}!")
        X[(dia_atual, idx)] = 0
        X[(novo_d, idx)] = 1

    # Ajuste para restrições de intervalo (ESk, ECj e preparatórias)
    def ajustar_intervalos(X, E, tipo):
        for idx in range(len(E)):
            dias_atividade = [d for d in range(1, D + 1) if X[(d, idx)] == 1]
            for i in range(1, len(dias_atividade)):
                intervalo = dias_atividade[i] - dias_atividade[i - 1]
                if intervalo > E[idx]:  # Excede o intervalo permitido
                    # Adiantar a atividade no que excede o intervalo permitido
                    novo_d = dias_atividade[i] - (intervalo - E[idx])
                    mover_para_periodo_disponivel(X, dias_atividade[i], idx, tipo)

    # Ajustar os intervalos para as atividades Sk, Cj e preparatórias Rm
    ajustar_intervalos(Xdk, ESk, "Sk")
    ajustar_intervalos(Xcj, ECj, "Cj")

    # Ajuste para restrições de trabalhadores (quantidade máxima por local)
    def ajustar_trabalhadores(Xdk, Xcj, Xrm):
        for d in range(1, D + 1):
            trabalhadores_por_local = {local: 0 for local in QLL.keys()}  # Iniciar contagem de trabalhadores por local
            total_trabalhadores = 0

            # Contar trabalhadores em cada local (para AtvSk)
            for k in range(len(AtvSk)):
                if Xdk[(d, k)] == 1:
                    local = LSk[k]  # Local da atividade
                    trabalhadores_por_local[local] += QSk[k]
                    total_trabalhadores += QSk[k]

            # Contar trabalhadores em cada local (para AtvCj)
            for j in range(len(AtvCj)):
                if Xcj[(d, j)] == 1:
                    local = LCJ[j]  # Local da atividade
                    trabalhadores_por_local[local] += QCj[j]
                    total_trabalhadores += QCj[j]

            # Contar trabalhadores para atividades preparatórias (AtvRm)
            for m in range(len(AtvRm)):
                if Xrm[(d, m)] == 1:
                    local = LRm[m]  # Local da atividade preparatória
                    trabalhadores_por_local[local] += QRm[m]
                    total_trabalhadores += QRm[m]

            # Verificar se excede o número total de trabalhadores (Q)
            if total_trabalhadores > Q:
                atividades_ordenadas = sorted(
                    [(QSk[k], k) for k in range(len(AtvSk)) if Xdk[(d, k)] == 1] +
                    [(QCj[j], j + len(AtvSk)) for j in range(len(AtvCj)) if Xcj[(d, j)] == 1] +
                    [(QRm[m], m + len(AtvSk) + len(AtvCj)) for m in range(len(AtvRm)) if Xrm[(d, m)] == 1],
                    reverse=True
                )
                # Selecionar uma atividade aleatória para mover
                _, idx = random.choice(atividades_ordenadas)
                if idx < len(AtvSk):  # Se for atividade Sk
                    mover_para_periodo_disponivel(Xdk, d, idx, "Sk")
                elif idx < len(AtvSk) + len(AtvCj):  # Se for atividade Cj
                    mover_para_periodo_disponivel(Xcj, d, idx - len(AtvSk), "Cj")
                else:  # Se for atividade preparatória Rm
                    mover_para_periodo_disponivel(Xrm, d, idx - len(AtvSk) - len(AtvCj), "Rm")

            # Verificar se excede o número máximo de trabalhadores por local (QLL)
            for local, limite in QLL.items():
                if trabalhadores_por_local[local] > limite:
                    # Selecionar uma atividade aleatória nesse local e movê-la
                    atividades_no_local = (
                        [(QSk[k], k) for k in range(len(AtvSk)) if Xdk[(d, k)] == 1 and LSk[k] == local] +
                        [(QCj[j], j) for j in range(len(AtvCj)) if Xcj[(d, j)] == 1 and LCJ[j] == local] +
                        [(QRm[m], m) for m in range(len(AtvRm)) if Xrm[(d, m)] == 1 and LRm[m] == local]
                    )
                    if atividades_no_local:
                        _, idx = random.choice(atividades_no_local)
                        if idx < len(AtvSk):  # Se for atividade Sk
                            mover_para_periodo_disponivel(Xdk, d, idx, "Sk")
                        elif idx < len(AtvSk) + len(AtvCj):  # Se for atividade Cj
                            mover_para_periodo_disponivel(Xcj, d, idx - len(AtvSk), "Cj")
                        else:  # Se for atividade preparatória Rm
                            mover_para_periodo_disponivel(Xrm, d, idx - len(AtvSk) - len(AtvCj), "Rm")

    # Ajustar os trabalhadores
    ajustar_trabalhadores(Xdk, Xcj, Xrm)

    return Xdk, Xcj, Xrm               

def inserir_atividades_preparatorias(Xdk, Xcj, Xrm):
    """
    Insere atividades preparatórias para atividades principais (servicing e CMR), garantindo que
    estejam alocadas nos períodos corretos e que respeitem as restrições de trabalhadores por local e total.
    Se uma atividade preparatória estiver isolada, ela é removida.
    """
    # Passo 1: Inserir atividades preparatórias conforme necessidade
    for d in range(1, D + 1):
        # Identificar atividades principais (servicing e CMR) presentes no período atual
        atividades_principais = [(k, LSk[k], QSk[k]) for k in range(len(AtvSk)) if Xdk[(d, k)] == 1] + \
                                [(j, LCJ[j], QCj[j]) for j in range(len(AtvCj)) if Xcj[(d, j)] == 1]

        for idx, local, trabalhadores in atividades_principais:
            # Determinar o índice da atividade preparatória correspondente ao local
            idx_preparatoria = LRm.index(local)

            # Verificar se existe uma atividade preparatória no mesmo período ou nos sete períodos anteriores/posteriores
            preparatoria_existe = any(
                Xrm[(d_prox, idx_preparatoria)] == 1 for d_prox in range(max(1, d - 7), min(D + 1, d + 8))
            )

            # Se não houver uma atividade preparatória próxima, insira no período atual
            if not preparatoria_existe:
                Xrm[(d, idx_preparatoria)] = 1
                print(f"Atividade preparatória {AtvRm[idx_preparatoria]} inserida no período {d} para o local {local}")

    # Passo 2: Remover atividades preparatórias isoladas
    for d in range(1, D + 1):
        for m in range(len(AtvRm)):
            if Xrm[(d, m)] == 1:
                # Verificar se há uma atividade principal nos sete períodos subsequentes
                atividade_principal_existe = any(
                    Xdk[(d_prox, k)] == 1 or Xcj[(d_prox, j)] == 1
                    for d_prox in range(max(1, d - 7), min(D + 1, d + 8))
                    for k in range(len(AtvSk))
                    for j in range(len(AtvCj))
                )
                # Remover atividade preparatória isolada e registrar
                if not atividade_principal_existe:
                    Xrm[(d, m)] = 0
                    print(f"Atividade preparatória {AtvRm[m]} removida do período {d} por estar isolada")

    return Xdk, Xcj, Xrm


# Função para perturbar a solução e encontrar melhores resultados
def perturbar_solucao(Xdk, Xcj, Xrm):
    """
    Função para ajustar a solução inicial removendo restrições e verificando a cobertura até o final do planejamento,
    incluindo atividades preparatórias.
    """

    # Função auxiliar para corrigir violações de intervalo
    def corrigir_violacoes_intervalo(X, idx, tipo, dias_atividade, excedente):
        for i in range(1, len(dias_atividade)):
            intervalo = dias_atividade[i] - dias_atividade[i - 1]
            if intervalo > excedente:
                novo_d = dias_atividade[i] - (intervalo - excedente)
                while novo_d in periodos_bloqueados or novo_d <= 0:
                    novo_d -= 1  # Adiantar para o primeiro período disponível antes do bloqueio
                X[(dias_atividade[i], idx)] = 0
                X[(novo_d, idx)] = 1

    # Função auxiliar para corrigir violações de trabalhadores
    def corrigir_violacoes_trabalhadores(Xdk, Xcj, Xrm):
        """
        Corrige violações de restrições de trabalhadores, priorizando a remoção de atividades preparatórias
        e movendo atividades principais caso necessário.
        """
        for d in range(1, D + 1):
            # Calcular o total de trabalhadores no período, incluindo atividades preparatórias
            total_trabalhadores = (
                sum(Xdk[(d, k)] * QSk[k] for k in range(len(AtvSk))) +
                sum(Xcj[(d, j)] * QCj[j] for j in range(len(AtvCj))) +
                sum(Xrm[(d, m)] * QRm[m] for m in range(len(AtvRm)))
            )

            # Verificar se há violação no limite de trabalhadores
            if total_trabalhadores > Q:
                # Priorizar remoção de atividades preparatórias
                preparatorias_no_periodo = [(Xrm, m, QRm[m]) for m in range(len(AtvRm)) if Xrm[(d, m)] == 1]
                atividades_removidas = False

                for X_tipo, idx, trabalhadores in preparatorias_no_periodo:
                    # Mover a atividade preparatória para o período anterior
                    novo_d = d - 1
                    while novo_d in periodos_bloqueados or novo_d <= 0:
                        novo_d -= 1

                    # Executa o movimento
                    X_tipo[(d, idx)] = 0
                    X_tipo[(novo_d, idx)] = 1
                    print(f"Atividade preparatória {AtvRm[idx]} movida do período {d} para {novo_d} para ajuste de trabalhadores")

                    # Atualiza o total de trabalhadores
                    total_trabalhadores -= trabalhadores
                    atividades_removidas = True

                    # Interrompe a remoção se não houver mais violação
                    if total_trabalhadores <= Q:
                        break

                # Caso ainda haja violação após a remoção de preparatórias, mover atividades principais
                if total_trabalhadores > Q:
                    atividades_no_periodo = (
                        [(Xdk, k, QSk[k], "Sk") for k in range(len(AtvSk)) if Xdk[(d, k)] == 1] +
                        [(Xcj, j + len(AtvSk), QCj[j], "Cj") for j in range(len(AtvCj)) if Xcj[(d, j)] == 1]
                    )
                    
                    if atividades_no_periodo:
                        X_tipo, idx, trabalhadores, tipo_atividade = random.choice(atividades_no_periodo)
                        novo_d = d - 1
                        while novo_d in periodos_bloqueados or novo_d <= 0:
                            novo_d -= 1

                        # Executa o movimento
                        X_tipo[(d, idx)] = 0
                        X_tipo[(novo_d, idx)] = 1
                        print(f"Atividade {tipo_atividade} movida do período {d} para {novo_d} para ajuste de trabalhadores")

                        # Atualiza o total de trabalhadores
                        total_trabalhadores -= trabalhadores
                        atividades_removidas = True

                # Retorna verdadeiro apenas se alguma atividade foi movida
                if atividades_removidas:
                    return True

        # Retorna falso se nenhuma violação foi encontrada ou todas foram resolvidas
        return False

    # Correção de violações de intervalo para AtvSk e AtvCj
    for k in range(len(AtvSk)):
        dias_atividade = [d for d in range(1, D + 1) if Xdk[(d, k)] == 1]
        corrigir_violacoes_intervalo(Xdk, k, "Sk", dias_atividade, ESk[k])

    for j in range(len(AtvCj)):
        dias_atividade = [d for d in range(1, D + 1) if Xcj[(d, j)] == 1]
        corrigir_violacoes_intervalo(Xcj, j, "Cj", dias_atividade, int(ECj[j]))

    # Correção de trabalhadores, incluindo atividades preparatórias
    violacao_corrigida = True
    while violacao_corrigida:
        violacao_corrigida = corrigir_violacoes_trabalhadores(Xdk, Xcj, Xrm)

    # Verificação da cobertura até o final do horizonte de planejamento
    for k in range(len(AtvSk)):
        if not any(D - ESk[k] <= d <= D for d in range(1, D + 1) if Xdk[(d, k)] == 1):
            # Adicionar atividade para cobertura no intervalo final
            novo_d = random.randint(D - ESk[k], D)
            while novo_d in periodos_bloqueados:
                novo_d -= 1
            Xdk[(novo_d, k)] = 1

    for j in range(len(AtvCj)):
        if not any(D - int(ECj[j]) <= d <= D for d in range(1, D + 1) if Xcj[(d, j)] == 1):
            novo_d = random.randint(D - int(ECj[j]), D)
            while novo_d in periodos_bloqueados:
                novo_d -= 1
            Xcj[(novo_d, j)] = 1

    # Inserção de atividades preparatórias
    Xdk, Xcj, Xrm = inserir_atividades_preparatorias(Xdk, Xcj, Xrm)

    return Xdk, Xcj, Xrm



# Função de otimização Multistart
def multistart_timetabling(num_reinicios, iteracoes_perturbacao, penalizacao_intervalo):
    """
    Função para executar o algoritmo multistart para resolver o problema de alocação de atividades.
    """

    melhor_solucao_global = None
    melhor_valor_global = float('-inf')

    for restart in range(num_reinicios):
        print(f"\n### Reinício {restart + 1}/{num_reinicios} ###")

        # Gerar a solução inicial, incluindo atividades preparatórias (Xrm)
        Xdk, Xcj = gerar_solucao_inicial()
        Xrm = {(d, m): 0 for d in range(1, D + 1) for m in range(len(AtvRm))}  # Inicializar Xrm

        # Avaliar a solução inicial considerando Xrm
        valor_inicial = avaliar_solucao(Xdk, Xcj, Xrm)

        print(f"Valor da solução inicial: {valor_inicial}")

        # Iteração de correção e perturbação para cada reinício
        for _ in range(iteracoes_perturbacao):
            # Aplicar perturbação e ajustes, incluindo atividades preparatórias
            Xdk, Xcj, Xrm = perturbar_solucao(Xdk.copy(), Xcj.copy(), Xrm.copy())
            valor_corrigido = avaliar_solucao(Xdk, Xcj, Xrm)
            
            # Verificar se a nova solução é melhor
            if valor_corrigido > valor_inicial:
                valor_inicial = valor_corrigido
                print(f"Valor após correção: {valor_corrigido}")

        # Comparar com a melhor solução global
        if valor_inicial > melhor_valor_global:
            melhor_solucao_global = (Xdk, Xcj, Xrm)
            melhor_valor_global = valor_inicial
            print(f"-> Nova melhor solução global: {melhor_valor_global}")

    return melhor_solucao_global, melhor_valor_global


# Função para exportar a solução para Excel
def exportar_solucao_para_excel(solucao, nome_arquivo):
    Xdk, Xcj, Xrm = solucao  # Desempacotando Xdk, Xcj e Xrm

    # Inicializar listas para cada coluna do DataFrame
    periodos = list(range(1, D + 1))
    estados_sistema = []
    atividades_realizadas = []
    trabalhadores_L1 = []
    trabalhadores_L2 = []
    trabalhadores_L3 = []
    trabalhadores_L4 = []
    trabalhadores_totais = []
    custos_periodo = []
    faturamentos_periodo = []

    for d in periodos:
        # Identificar as atividades realizadas no período
        manutencoes_Sk = [AtvSk[k] for k in range(len(AtvSk)) if Xdk[(d, k)] == 1]
        manutencoes_Cj = [AtvCj[j] for j in range(len(AtvCj)) if Xcj[(d, j)] == 1]
        preparatorias_Rm = [AtvRm[m] for m in range(len(AtvRm)) if Xrm[(d, m)] == 1]

        atividades = ", ".join(manutencoes_Sk + manutencoes_Cj + preparatorias_Rm)
        estado_sistema = "Manutenção/Preparação" if atividades else "Disponível"

        # Armazenar o estado do sistema e atividades realizadas
        estados_sistema.append(estado_sistema)
        atividades_realizadas.append(atividades)

        # Calcular a quantidade de trabalhadores por local e total
        trabalhadores_por_local = {local: 0 for local in ["L1", "L2", "L3", "L4"]}
        total_trabalhadores = 0

        # Contagem de trabalhadores e custo para AtvSk
        custo_periodo = 0
        for k in range(len(AtvSk)):
            if Xdk[(d, k)] == 1:
                local = LSk[k]
                trabalhadores_por_local[local] += QSk[k]
                total_trabalhadores += QSk[k]
                custo_periodo += CSk[k]

        # Contagem de trabalhadores e custo para AtvCj
        for j in range(len(AtvCj)):
            if Xcj[(d, j)] == 1:
                local = LCJ[j]
                trabalhadores_por_local[local] += QCj[j]
                total_trabalhadores += QCj[j]
                custo_periodo += CCj[j]

        # Contagem de trabalhadores e custo para AtvRm
        for m in range(len(AtvRm)):
            if Xrm[(d, m)] == 1:
                local = LRm[m]
                trabalhadores_por_local[local] += QRm[m]
                total_trabalhadores += QRm[m]
                custo_periodo += CRm[m]

        # Definir faturamento do período: faturamento ocorre se não houver atividades
        faturamento_periodo = FD if estado_sistema == "Disponível" else 0

        # Armazenar a contagem de trabalhadores, custo e faturamento
        trabalhadores_L1.append(trabalhadores_por_local["L1"])
        trabalhadores_L2.append(trabalhadores_por_local["L2"])
        trabalhadores_L3.append(trabalhadores_por_local["L3"])
        trabalhadores_L4.append(trabalhadores_por_local["L4"])
        trabalhadores_totais.append(total_trabalhadores)
        custos_periodo.append(custo_periodo)
        faturamentos_periodo.append(faturamento_periodo)

    # Criar o DataFrame diretamente com as colunas
    tabela_resultados = pd.DataFrame({
        "Período": periodos,
        "Estado do Sistema": estados_sistema,
        "Atividades Realizadas": atividades_realizadas,
        "Trabalhadores L1": trabalhadores_L1,
        "Trabalhadores L2": trabalhadores_L2,
        "Trabalhadores L3": trabalhadores_L3,
        "Trabalhadores L4": trabalhadores_L4,
        "Trabalhadores Totais": trabalhadores_totais,
        "Custo por Período": custos_periodo,
        "Faturamento por Período": faturamentos_periodo
    })

    # Exportar para o Excel
    tabela_resultados.to_excel(nome_arquivo, index=False)
    print(f"Solução exportada para '{nome_arquivo}'")

# Parâmetros do Multistart
num_reinicios = 25  # Número de reinícios
iteracoes_perturbacao = 6
penalizacao_intervalo = 1000000  # Valor de penalização

# Rodar o Multistart
melhor_solucao_global, melhor_valor_global = multistart_timetabling(num_reinicios, iteracoes_perturbacao, penalizacao_intervalo)
print(f"Melhor valor global encontrado após {num_reinicios} reinícios: {melhor_valor_global}")

# Exportar a melhor solução encontrada para Excel
exportar_solucao_para_excel(melhor_solucao_global, "heuristic_solution_Xy.xlsx")
