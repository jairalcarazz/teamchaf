milista = []
suma_de_positivos = 0
numeros_positivos = 0
suma_de_negativos = 0
numeros_negativos = 0
suma_ceros = 0

for i in range (1,6):
    dato = (int(input("Ingrese los datos: ")))
    milista.append(milista)

    if dato > 0:
        numeros_positivos += dato
        suma_de_positivos += 1
    elif dato < 0:
        numeros_negativos += dato
        suma_de_negativos +=1
    elif dato == 0:
        suma_ceros += 1

print("la suma de numeros positivos es de: ",numeros_positivos)
print("la suma de negativos es de: ", numeros_negativos)
print("la suma de ceros es de ", suma_ceros)
print("la suma de los positivos es de ",suma_de_positivos)
print("la suma de negativos es de: ",suma_de_negativos)
