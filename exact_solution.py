#!pip install pulp

#!pip install openpyxl

#!pip install memory_profiler

#import memory_profiler

#load_ext memory_profiler

import pulp
import pandas as pd
#from google.colab import files


# Etapa 1: Otimização dos intervalos ECj (Certificate Maintenance Requirement)
model_intervals = pulp.LpProblem("Otimizar_Intervalos_ECj", pulp.LpMaximize)

# Variáveis de decisão inteiras para EC1 e EC2 (upBound representa o intervalos das atividades servicing 
# para o componentes equivalentes, uma vez que já existe intervenção no sistema)
EC1 = pulp.LpVariable('EC1', lowBound=1, upBound=720, cat='Integer')  # Intervalo máximo possível para EC1
EC2 = pulp.LpVariable('EC2', lowBound=1, upBound=360, cat='Integer')  # Intervalo máximo possível para EC2
EC3 = pulp.LpVariable('EC3', lowBound=1, upBound=360, cat='Integer')  # Intervalo máximo possível para EC3
EC4 = pulp.LpVariable('EC4', lowBound=1, upBound=360, cat='Integer')  # Intervalo máximo possível para EC4
EC5 = pulp.LpVariable('EC5', lowBound=1, upBound=360, cat='Integer')  # Intervalo máximo possível para EC5
EC6 = pulp.LpVariable('EC6', lowBound=1, upBound=360, cat='Integer')  # Intervalo máximo possível para EC6

# Função objetivo: maximizar a soma dos intervalos
model_intervals += EC1 + EC2 + EC3 + EC4 + EC5 + EC6, "Maximizar_Intervalos"

# Restrição para intervalos de manutenção
model_intervals += 9.22e-13 * EC1 + 1.86e-11 * EC2 + 5.66e-10 * EC3 + 3.86e-11 * EC4 + 1.32e-10 * EC5 + 8.79e-15 * EC6 <= 1.1549e-6, "Restricao_Intervalos"

# Resolver o problema
model_intervals.solve()

# Recuperar os valores ótimos de EC1 e EC2
EC1_value = pulp.value(EC1)
EC2_value = pulp.value(EC2)
EC3_value = pulp.value(EC3)
EC4_value = pulp.value(EC4)
EC5_value = pulp.value(EC5)
EC6_value = pulp.value(EC6)

print(f"Valores ótimos para EC1: {EC1_value}, EC2: {EC2_value}, EC3: {EC3_value}, EC4: {EC4_value}, EC5: {EC5_value}, EC6: {EC6_value}")

# Definir os valores de ECj para o time tabling
ECj = [EC1_value, EC1_value, EC2_value, EC2_value, EC3_value, EC3_value, EC4_value, EC4_value, EC5_value, EC5_value, EC6_value, EC6_value]

# Etapa 2: Time Tabling com os intervalos ECj otimizados
D = 1440  # Número total de períodos
CD = 15000  # Custo do dia de indisponibilidade
FD = 50000  # Faturamento por dia disponível

# Definir as atividades AtvSk
AtvSk = ['AtvSVS', 'AtvSVR', 'AtvSC1', 'AtvSC2', 'AtvSP1', 'AtvSP2', 'AtvSF1', 'AtvSF2', 'AtvSH1', 'AtvSH2', 'AtvSA1', 'AtvSA2']
ESk = [720, 720, 720, 720, 360, 360, 360, 360, 360, 360, 360, 360]
CSk =   [10000,       10000,    25000,    25000,    25000,    25000,    15000,    15000,     5000,     5000,    15000,    15000]
LSk = ['L3', 'L4', 'L3', 'L4', 'L1', 'L2', 'L1', 'L2', 'L1', 'L2', 'L1', 'L2']
QSk = [4, 4, 8, 8, 3, 3, 4, 4, 3, 3, 6, 6]

# Definir as atividades de manutenção CMR (AtvCj)
AtvCj = ['AtvCVS', 'AtvCVR', 'AtvCC1', 'AtvCC2', 'AtvCP1', 'AtvCP2', 'AtvCF1', 'AtvCF2', 'AtvCH1', 'AtvCH2', 'AtvCA1', 'AtvCA2']
CCj =   [    2000,     2000,     5000,     5000,     1000,     1000,     1000,     1000,      500,      500,     4000,     4000]  # Custos das manutenções
LCJ = ['L3', 'L4', 'L3', 'L4', 'L1', 'L2', 'L1', 'L2', 'L1', 'L2', 'L1', 'L2']  # Locais das manutenções
QCj = [2, 2, 4, 4, 2, 2, 3, 3, 2, 2, 3, 3]  # Número de trabalhadores necessários por manutenção

# Parâmetros para atividades preparatórias
AtvRm = ['AtvR1', 'AtvR2', 'AtvR3', 'AtvR4']
LRm = ['L1', 'L2', 'L3', 'L4'] # Locais das manutenções
CRm = [10000, 10000, 15000, 15000]  # Custos das atividades preparatórias
QRm = [10, 10, 8, 8]  # Trabalhadores necessários para cada atividade preparatória

# Quantidade total de trabalhadores disponíveis
Q = 36
QLL = [24, 24, 20, 20]  # Limitação por local (L1, L2, L3, L4)

# Modelagem do problema
model_timetable = pulp.LpProblem("TimeTabling_Otimizacao", pulp.LpMaximize)

# Variáveis de decisão
Xdk = pulp.LpVariable.dicts("Execucao_Sk", [(d, k) for d in range(1, D + 1) for k in range(len(AtvSk))], cat="Binary")
Xcj = pulp.LpVariable.dicts("Execucao_Cj", [(d, j) for d in range(1, D + 1) for j in range(len(AtvCj))], cat="Binary")
Xrm = pulp.LpVariable.dicts("Preparacao", [(d, m) for d in range(1, D + 1) for m in range(len(AtvRm))], cat="Binary")

# Id = 1 se o sistema estiver indisponível no dia d (alguma tarefa Sk ou Cj em execução)
# Tarefas preparatórias (Rm) sozinhas não causam indisponibilidade
Id = pulp.LpVariable.dicts("Indisponivel", [d for d in range(1, D + 1)], cat="Binary")

# Função objetivo
C = pulp.lpSum([Xdk[(d, k)] * CSk[k] for d in range(1, D + 1) for k in range(len(AtvSk))]) + \
    pulp.lpSum([Xcj[(d, j)] * CCj[j] for d in range(1, D + 1) for j in range(len(AtvCj))]) + \
    pulp.lpSum([Xrm[(d, m)] * CRm[m] for d in range(1, D + 1) for m in range(len(AtvRm))]) + \
    pulp.lpSum([CD * Id[d] for d in range(1, D + 1)])

F = pulp.lpSum([FD * (1 - Id[d]) for d in range(1, D + 1)])

# Maximizar o lucro: faturamento menos custos, incluindo o custo de indisponibilidade
model_timetable += F - C, "Maximizar_Lucro"

# Restrições de calendário operacional: garantir que certos períodos estejam indisponíveis para manutenção
calendario_disponivel = list(range(91, 121)) + \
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
                        
for d in calendario_disponivel:
    model_timetable += pulp.lpSum([Xdk[(d, k)] for k in range(len(AtvSk))]) == 0
    model_timetable += pulp.lpSum([Xcj[(d, j)] for j in range(len(AtvCj))]) == 0
    model_timetable += pulp.lpSum([Xrm[(d, m)] for m in range(len(AtvRm))]) == 0

# Restrições de ligação para Id: Id >= Xdk e Id >= Xcj (Rm sozinho não causa indisponibilidade)
# O solver minimizará Id naturalmente (aparece negativamente no objetivo), então
# Id = 1 sse alguma tarefa Sk ou Cj estiver agendada no dia d.
for d in range(1, D + 1):
    for k in range(len(AtvSk)):
        model_timetable += Id[d] >= Xdk[(d, k)]
    for j in range(len(AtvCj)):
        model_timetable += Id[d] >= Xcj[(d, j)]

# Restrições para garantir a execução dentro do intervalo máximo para AtvSk
for k in range(len(AtvSk)):
    for d in range(1, D + 1 - ESk[k]):
        model_timetable += pulp.lpSum([Xdk[(d_prime, k)] for d_prime in range(d, d + ESk[k] + 1)]) >= 1
    
    for d in range(1, D + 1):
        if d > ESk[k]:
            model_timetable += Xdk[(d, k)] <= pulp.lpSum([Xdk[(d_prime, k)] for d_prime in range(d - ESk[k], d)])

# Restrições para garantir a execução dentro do intervalo máximo para AtvCj
for j in range(len(AtvCj)):
    for d in range(1, D + 1 - int(ECj[j])):  # Usando os valores otimizados de ECj
        model_timetable += pulp.lpSum([Xcj[(d_prime, j)] for d_prime in range(d, d + int(ECj[j]) + 1)]) >= 1
    
    for d in range(1, D + 1):
        if d > int(ECj[j]):
            model_timetable += Xcj[(d, j)] <= pulp.lpSum([Xcj[(d_prime, j)] for d_prime in range(d - int(ECj[j]), d)])

# Restrições de atividades preparatórias: garantir que uma AtvRm ocorra antes de AtvSk ou AtvCj
for k in range(len(AtvSk)):
    m = LRm.index(LSk[k])  # Atividade preparatória correspondente ao local da AtvSk
    for d in range(1, D + 1):
        # Garantir que AtvRm ocorreu nos cinco períodos anteriores ou no mesmo período
        model_timetable += Xdk[(d, k)] <= pulp.lpSum([Xrm[(d_prime, m)] for d_prime in range(max(1, d - 7), d + 1)])

for j in range(len(AtvCj)):
    m = LRm.index(LCJ[j])  # Atividade preparatória correspondente ao local da AtvCj
    for d in range(1, D + 1):
        # Garantir que AtvRm ocorreu nos cinco períodos anteriores ou no mesmo período
        model_timetable += Xcj[(d, j)] <= pulp.lpSum([Xrm[(d_prime, m)] for d_prime in range(max(1, d - 7), d + 1)])

# Restrições de mão de obra por local
for l in range(4):  # Para cada local (L1, L2, L3, L4)
    for d in range(1, D + 1):
        model_timetable += pulp.lpSum([Xdk[(d, k)] * QSk[k] for k in range(len(AtvSk)) if LSk[k] == 'L' + str(l + 1)]) + \
                           pulp.lpSum([Xcj[(d, j)] * QCj[j] for j in range(len(AtvCj)) if LCJ[j] == 'L' + str(l + 1)]) + \
                           pulp.lpSum([Xrm[(d, m)] * QRm[m] for m in range(len(AtvRm)) if LRm[m] == 'L' + str(l + 1)]) <= QLL[l]

# Restrição de trabalhadores totais disponíveis
for d in range(1, D + 1):
    model_timetable += pulp.lpSum([Xdk[(d, k)] * QSk[k] for k in range(len(AtvSk))]) + \
                       pulp.lpSum([Xcj[(d, j)] * QCj[j] for j in range(len(AtvCj))]) + \
                       pulp.lpSum([Xrm[(d, m)] * QRm[m] for m in range(len(AtvRm))]) <= Q

# Definindo do gap tolerável entre soluções
solver = pulp.PULP_CBC_CMD(options=["ratio 0.15"]) # 15% de tolerância 
    
# Resolvendo o problema
model_timetable.solve(solver)

# Mostrar o valor da função objetivo
lucro_maximo = pulp.value(model_timetable.objective)
print(f"Lucro máximo: {lucro_maximo}")

# Organizando a saída em formato de tabela
resultados = []
for d in range(1, D + 1):
    manutencoes_Sk = [AtvSk[k] for k in range(len(AtvSk)) if Xdk[(d, k)].varValue == 1]
    manutencoes_Cj = [AtvCj[j] for j in range(len(AtvCj)) if Xcj[(d, j)].varValue == 1]
    preparacoes = [AtvRm[m] for m in range(len(AtvRm)) if Xrm[(d, m)].varValue == 1]
    
    atividades = ", ".join(manutencoes_Sk + manutencoes_Cj + preparacoes)
    if atividades:
        resultados.append([d, "Manutenção/Preparação", atividades])
    else:
        resultados.append([d, "Disponível", "-"])

# Criando um DataFrame pandas
tabela_resultados = pd.DataFrame(resultados, columns=["Período", "Estado do Sistema", "Atividades Realizadas"])

# Exibindo a tabela
print(tabela_resultados)

# Exportando para Excel
tabela_resultados.to_excel("solucao_manutencao.xlsx", index=False)
print("Solução exportada para 'solucao_manutencao.xlsx'")

# Baixar o arquivo Excel (caso esteja usando Google Colab)
#files.download("solucao_manutencao.xlsx")

