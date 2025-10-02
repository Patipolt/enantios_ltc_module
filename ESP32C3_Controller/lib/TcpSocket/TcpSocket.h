#ifndef TCPSOCKET_H
#define TCPSOCKET_H

// Stub functions for TCP socket interface (not used in UART/ComPort mode)
static inline void Socket_Send(const char*) {}
static inline void Socket_Receive(char*, int) {}

#endif // TCPSOCKET_H
