aprobados = 0
reprobados = 0
condicionados = 0

for i in range(1, 6):
    nota = int(input(f"Inserte la nota del alumno no. {i}: "))

    while nota < 0 or nota > 10:
        print("La nota debe estar entre 0 y 10.")
        nota = int(input(f"Inserte la nota del alumno no. {i} nuevamente: "))

    if nota > 4:
        aprobados += 1
    elif nota == 4:
        condicionados += 1
    else:
        reprobados += 1

print(f"\nCantidad de alumnos aprobados: {aprobados}")
print(f"Cantidad de alumnos condicionados: {condicionados}")
print(f"Cantidad de alumnos reprobados: {reprobados}")
