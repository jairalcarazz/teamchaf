no_de_alumnos = 5
suma_edades = 0
suma_estatura = 0
mayores18 = 0
mayores175 = 0
for i in range (1,6):
    edad_alumno = (int(input(f"Introduzca la edad del alumno {i}: ")))
    estatura_alumno = (int(input(f"Introduzca la estatura del alumno {i}: ")))
    suma_edades += edad_alumno
    suma_estatura += estatura_alumno
    if edad_alumno >18:
        mayores18+=1
    if estatura_alumno>175:
        mayores175 +=1
    edad_media = suma_edades / 5
    estatura_media = suma_estatura / 5

print(f" La media de edad es de {edad_media} y los alumnos mayores a 18 años son {mayores18}")
print(f" La media de altura {estatura_media} y los alumnos que miden mas 175 son: {mayores175}")

      
