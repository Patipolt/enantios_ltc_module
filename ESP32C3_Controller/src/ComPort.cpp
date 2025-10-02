// Created because of MeComAPI requirement for a C function to send data via UART

#include "UART.h"
#include <cstring>

// Extern UART instance from main.cpp
extern UART uart;

// This function is called by MeComAPI to send a complete message frame
void ComPort_Send(const char* data) {
    uart.send(data, strlen(data));
}
