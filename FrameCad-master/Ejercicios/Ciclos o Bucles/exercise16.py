numero = int(input("Ingresa un numero: "))

while  numero > 10:
    numero = int(input("mal numero ingrese uno nuevamente: "))
if numero >0 and numero <10:
    print("Numero correcto")
    for i in range (1,11):
        print(numero*i)


    