
import random
from fila import Fila

FIM = 14400  # 4 horas = 14.400 segundos
NUM_GUICHES = 3 # guichês A, B e C


def cliente_chegou():
   #saber se o cliente chegou de uma maneira mais natural. 
    return random.randrange(30) == 0
    # = A random(30) = 0


def transacao():
   #Saber o que o cliente vai fazer de uma maneira mais natural = cliente_chegou()

    codigo = random.randrange(3)
    if codigo == 0:
        return 60   # saque
    elif codigo == 1:
        return 90   # depósito
    else:
        return 120  # pagament


def simular(fim=FIM, num_guiches=NUM_GUICHES, cliente_chegou=cliente_chegou, transacao=transacao):
    

    c = 0      # cronômetro
    t = 0      # total de clientes
    e = 0.0    # total de espera (em minutos)
    fila = Fila()
    guiches = [0] * num_guiches

    # Depois do fim do expediente ninguém mais entra,
    # mas quem já está na fila ainda é atendido.
    while c < fim or not fila.vazia():

        
        if c < fim and cliente_chegou():
            fila.enfileirar(c)
           # se um cliente chegou, então entra na fila

        
        for i in range(num_guiches):
           # guichês livres chamam o próximo da fila
            if guiches[i] == 0 and not fila.vazia():
                e += (c - fila.desenfileirar()) / 60 
               #total de espera += (cronômetro - chamar o próximo) ) / 60
                guiches[i] = transacao()
                t += 1

       
        for i in range(num_guiches):
            # decrementa o tempo de uso de cada guichê ocupado
            if guiches[i] > 0:
                guiches[i] -= 1

        
        c += 1

    return t, e


def espera_media(total_clientes, espera_total):
 #tempo médio que cada cliente esperou na fila até ser chamado.
    if total_clientes == 0:
        return 0.0
    return espera_total / total_clientes


if __name__ == "__main__":
   #é apenas para ter um teste diferente
    random.seed()  # Embaralha o sorteio, equivale ao randomize do Turbo Pascal 
    t, e = simular()
    print(f"Clientes atendidos: {t}")
    print(f"Tempo médio de espera: {espera_media(t, e):.2f} minutos")
