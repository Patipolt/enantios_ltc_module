#ifndef COMPORT_H
#define COMPORT_H

#ifdef __cplusplus
extern "C" {
#endif

// Sends a string of data over the UART (implemented in your ComPort.cpp)
void ComPort_Send(const char* data);

#ifdef __cplusplus
}
#endif

#endif // COMPORT_H
