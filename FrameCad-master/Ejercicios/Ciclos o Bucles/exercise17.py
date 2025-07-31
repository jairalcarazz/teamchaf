importes = 0
facturacion_total = 0
masde600 = 0
litrosart1 = 0
for i in range (1,6):
    codigo = int(input(f"Inserte el codigo de la factura {i}: "))
    litros = int(input("Inserte la cantidad de Litros: "))
    importe = int(input(f"Ingrese el monto de la primera factura {i}: "))
    
    importe_total = importe*litros
    facturacion_total += importe_total
    if codigo == 1:
        litrosart1 += litros
    if importe_total > 600:
        masde600 = masde600+1


    

print ("La facturacion total es de: ",facturacion_total)
print(f"se vendieron un total de {litrosart1}")
print(f"Hubo un numero de facturas {masde600} que superaron los 600 usd")
print (importe_total)
