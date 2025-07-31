numero_negativo = False
for i in range (1,11):
    numero = int(input("Ingrese un numero: "))
    if numero < 0:
        numero_negativo = True

if numero_negativo == True:
    print ("Ingresaste un numero negativo")
else:
    print("No hay numero negativo")

