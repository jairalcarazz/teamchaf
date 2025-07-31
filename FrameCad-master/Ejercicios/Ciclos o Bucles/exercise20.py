#pedir un numero N, introducir N sueldos y mostrar el sueldo maximo.
nsueldos = (int(input("Inserte el no de sueldos: ")))
sueldomaximo = 0

for i in range (0,nsueldos):
    sueldo = int(input("Inserte el sueldo: "))
    if sueldo > sueldomaximo:
        sueldomaximo = sueldo


print("El sueldo maximo es de ",sueldomaximo)