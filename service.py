import win32serviceutil, win32service, win32event, servicemanager, time, main, sys

'''
Service.py

Este archivo se centra en crear la clase MyPythonService, donde se definirán las funciones que utilizará 
el Administrador de Control de Servicios de Windows (SCM). Estas funciones manejarán las acciones solicitadas por el servicio. 
Además, desde esta clase se llama al módulo main.py, que es donde comienza la lógica del programa.
'''

# Aqui se define la clase para el Administrador de Control de Servicios de windows "SCM"
class MyPythonService(win32serviceutil.ServiceFramework):

    # Estas lineas son para la configuracion del servicio, son necesarias para que el servicio inicie correctamente pero no se usaran pues el setup lo configurara por su cuenta
    _svc_name_ = "service"
    _svc_display_name_ = "My Python Service"
    _svc_description_ = "This is a sample Python service."

    # El SCM de windows lo usa para la inicialización del servicio
    def __init__(self, args):
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.hWaitStop = win32event.CreateEvent(None, 0, 0, None)
        self.running = True

    # El SCM de windows lo usa para la detención del servicio
    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        self.running = False
        win32event.SetEvent(self.hWaitStop)
        main.stop_program()

    # El SCM de windows lo usa para la ejecución del servicio
    def SvcDoRun(self):
        servicemanager.LogMsg(servicemanager.EVENTLOG_INFORMATION_TYPE,
                              servicemanager.PYS_SERVICE_STARTED,
                              (self._svc_name_, ''))
        self.main()

    # Esta es la función que llama al siguiente modulo "main.py"
    def main(self):
        try:
            servicemanager.LogInfoMsg("Entrando al modulo main.py")
            main.program(self)
        except Exception as e:
            servicemanager.LogErrorMsg(f"Error in service: {str(e)}")
            self.running = False

# Esta es una función con bucle simple para probar que el servicio funcione en modo debug.
def debug_main():
    while True:
        print("wisp")
        time.sleep(5)

# Esta es una verificación para que el programa sepa que se esta ejecutando el codigo desde este archivo
if __name__ == '__main__':
    
    # Aqui es donde se revisa si existen argumentos de linea de comandos y se actua en función de si la hay o no
    if len(sys.argv) == 1:
        servicemanager.Initialize()
        servicemanager.PrepareToHostSingle(MyPythonService)
        servicemanager.StartServiceCtrlDispatcher()
    elif sys.argv[1] == 'debug':
        debug_main()
    else:
        win32serviceutil.HandleCommandLine(MyPythonService)
