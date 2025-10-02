#include "ComPort.h"
#include "UART.h"
#include <cstring>

extern UART uart_TECController;

extern "C" void ComPort_Send(const char* data) {
    uart_TECController.send(data, strlen(data));
}
