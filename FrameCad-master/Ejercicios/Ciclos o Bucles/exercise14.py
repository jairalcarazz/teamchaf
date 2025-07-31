total_sueldos = 0
sueldos_mayores = 0
for i in range (1,11):
    sueldo = int(input(f"Ingrese el sueldo no {i}  :"))
    if sueldo > 1000:
        sueldos_mayores +=1
    total_sueldos += sueldo

print(f"la casuma de los sueldos es de {total_sueldos} y la cantidad de suelos mayores es de {sueldos_mayores}")