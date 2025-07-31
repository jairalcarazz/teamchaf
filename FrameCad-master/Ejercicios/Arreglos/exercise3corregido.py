milista = []
suma_de_positivos = 0
cantidad_positivos = 0
suma_de_negativos = 0
cantidad_negativos = 0
cantidad_ceros = 0

for i in range(1, 6):
    dato = int(input("Ingrese un número: "))
    milista.append(dato)

    if dato > 0:
        suma_de_positivos += dato
        cantidad_positivos += 1
    elif dato < 0:
        suma_de_negativos += dato  # Aquí se suma directamente el número negativo
        cantidad_negativos += 1
    else:
        cantidad_ceros += 1

print("Cantidad de positivos:", cantidad_positivos)
print("Suma de positivos:", suma_de_positivos)

print("Cantidad de negativos:", cantidad_negativos)
print("Suma de negativos:", suma_de_negativos)

print("Cantidad de ceros:", cantidad_ceros)
