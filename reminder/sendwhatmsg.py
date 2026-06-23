from datetime import datetime
import pywhatkit

# Configurar número
phone_no = "+51984161890"

# Obtener hora actual
now = datetime.now()
hora = now.hour
minuto = now.minute

# Seleccionar mensaje según la hora
if hora == 9 and minuto < 45:  # margen de 15 min por seguridad
    mensaje = (
        "Buenos días Santi. Me podrías compartir por favor, respecto a este mes vigente, la siguiente información para cada agencia:\n"
        "- la cantidad de colocaciones meta\n"
        "- el monto de colocaciones meta\n"
        "- el número de asesores de crédito"
    )

elif hora == 12 and minuto <= 45:  # margen para 11:30
    mensaje = (
        "No te olvides por favor de compartir *respecto a este mes vigente*, la siguiente información para cada agencia:\n"
        "- la cantidad de colocaciones meta\n"
        "- el monto de colocaciones meta\n"
        "- el número de asesores de crédito"
    )

else:
    print("No es hora programada para ningún mensaje.")
    exit()

# Enviar el mensaje
pywhatkit.sendwhatmsg_instantly(
    phone_no=phone_no, message=mensaje, wait_time=10, tab_close=True, close_time=3
)
