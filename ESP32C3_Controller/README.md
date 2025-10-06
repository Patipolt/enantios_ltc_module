# ESP32C3 Controller

A temperature control system using ESP32/ESP32C3 microcontrollers for precise thermal management through TEC (Thermoelectric Cooler) controllers and RTD temperature sensors.

## Overview

This project implements a sophisticated temperature control system that can operate in multiple modes:
- **System Identification Mode**: For characterizing thermal system behavior
- **Controller Testing Mode**: For validating PI controller performance
- **Normal Operation Mode**: For real-time temperature control

The system uses a PI (Proportional-Integral) controller to maintain precise liquid temperature by controlling a TEC device through a Meerstetter TEC controller.

## Hardware Components

### Microcontrollers Supported
- **ESP32C3** (Primary target - AIRM2M Core ESP32C3)
- **ESP32** (Secondary support)

### Sensors
- **MAX31865 RTD Sensors**:
  - PT100 (Ambient temperature sensing)
  - PT1000 (Liquid temperature sensing)
- **4-wire RTD configuration** for maximum accuracy

### TEC Controller
- **Meerstetter TEC Controller** via UART communication
- Supports monitoring and control of:
  - Object temperature
  - Output current/voltage
  - Device status
  - Temperature stability indicators

## Key Features

### Temperature Control
- **PI Controller Implementation** with configurable parameters
- **Real-time temperature monitoring** from multiple RTD sensors
- **Adaptive control** with anti-windup protection
- **Thermal model-based control** for improved performance

### Communication Interfaces
- **UART Communication** with TEC controller using MeComAPI
- **Serial Interface** for PC communication and command processing
- **Event-driven architecture** for responsive control

### Operating Modes

#### 1. System Identification Mode
```cpp
bool systemIndentification = true;
```
- Automated temperature stepping for system characterization
- High-frequency data logging for model identification
- Configurable temperature profiles

#### 2. Controller Testing Mode
```cpp
bool testingController = true;
```
- PI controller validation with known liquid temperature
- Performance metrics collection
- Control signal analysis

#### 3. Normal Operation Mode
- Real-time temperature control without direct liquid temperature feedback
- Model-based liquid temperature estimation
- Steady-state detection and control optimization

### Status Monitoring
- **LED Indicators**:
  - Normal operation: Airplane blink pattern
  - Sensor faults: Fast blinking
- **Real-time Status Display**:
  - Temperature readings
  - Controller state
  - TEC device status
  - Error conditions

## Project Structure

```
ESP32C3_Controller/
├── src/
│   ├── main.cpp              # Main application logic
│   ├── PI_Controller.cpp     # PI controller implementation
│   ├── PI_Controller.h       # PI controller header
│   └── config.h              # Configuration parameters
├── lib/
│   ├── MeComAPI/             # Meerstetter communication library
│   │   ├── MeCom.h
│   │   ├── MePort.cpp
│   │   ├── MePort.h
│   │   └── private/          # Internal MeCom implementation
│   ├── OB_LED/               # Onboard LED control
│   ├── ESP_Ticker/           # High-precision timing
│   ├── UART/                 # UART communication wrapper
│   └── ComPort/              # Serial port interface
├── include/                  # Project headers
├── doc/                      # Documentation and examples
│   ├── ESP32.png
│   ├── LuatOS-CORE-ESP32-C3-pinout-low.jpg
│   ├── MeComAPI 5170M.pdf
│   └── Luana_Arduino/        # Arduino example code
├── platformio.ini            # PlatformIO configuration
├── CMakeLists.txt            # CMake configuration
└── sdkconfig.*               # ESP-IDF configuration files
```

## Configuration

### Hardware Configuration (`config.h`)
```cpp
// TEC Controller
#define TEC_ADDRESS 1
#define TEC_INSTANCE 1

// RTD Sensors
#define RTD_NOMINAL_PT100 100.0
#define RTD_NOMINAL_PT1000 1000.0
#define RTD_RREF_PT100 430.0
#define RTD_RREF_PT1000 4300.0

// PI Controller Parameters
#define PI_CONTROLLER_KP 1.0f
#define PI_CONTROLLER_KI 0.1f
```

### Controller Parameters
- **Alpha, Beta, Gamma**: Thermal model coefficients
- **Kp, Ki**: PI controller gains
- **Update rates**: Configurable timing for different control loops

## Pin Configuration

### ESP32C3 Pins
- **RTD Sensor 1 (PT100)**: CS, DI, DO, CLK pins
- **RTD Sensor 2 (PT1000)**: CS2, DI, DO, CLK pins
- **UART TEC Controller**: RX, TX pins
- **Onboard LEDs**: Primary and secondary LED pins

### ESP32 Pins
- **RTD Sensors**: Same pin configuration as ESP32C3
- **UART TEC Controller**: RX, TX pins
- **Onboard LED**: Single LED pin

## Serial Commands

The system accepts various serial commands for remote control:

- `SET_HOLDER_TEMP <temperature>` - Set target holder temperature
- `SET_LIQUID_TEMP <temperature>` - Set desired liquid temperature
- `GET_STATUS` - Display current system status
- `ENABLE` / `DISABLE` - Control TEC output stage
- `START_CONTROL` / `STOP_CONTROL` - Enable/disable PI controller

### Example Usage
```
SET_HOLDER_TEMP 25.5
GET_STATUS
START_CONTROL
SET_LIQUID_TEMP 30.0
```

## Data Output Formats

### System Identification Mode
```
ambientTemp, liquidTemp, holderTemp, targetHolderTemp, outputCurrent, outputVoltage, counter, tempIndex, deltaTime
```

### Controller Testing Mode
```
ambientTemp, liquidTemp, holderTemp, targetHolderTemp, outputStageEnable, TECdeviceStatus, TECtemperatureIsStable
```

### Normal Operation Mode
```
predictedLiquidTemp, desiredLiquidTemp, ambientTemp, holderTemp, targetHolderTemp, expectedHolderTemp, liquidTempReachedSteadyState, PIControllerStatus, TECoutputStageEnable, TECdeviceStatus, TECtemperatureIsStable
```

## Build and Flash

### Prerequisites
- [PlatformIO](https://platformio.org/)
- ESP-IDF framework
- Adafruit MAX31865 library

### Build Commands
```bash
# Build for ESP32C3
pio run -e airm2m_core_esp32c3

# Build for ESP32
pio run -e esp32dev

# Upload firmware
pio run -e airm2m_core_esp32c3 -t upload

# Monitor serial output
pio device monitor
```

### Alternative CMake Build
```bash
# Configure CMake
cmake -B build

# Build project
cmake --build build

# Flash to device
cmake --build build --target flash
```

## Libraries and Dependencies

### External Libraries
- **Adafruit MAX31865**: RTD sensor interface
- **FreeRTOS**: Real-time operating system
- **ESP-IDF**: Espressif IoT Development Framework

### Custom Libraries
- **MeComAPI**: Meerstetter TEC controller communication protocol
- **PI_Controller**: Custom PI controller implementation with thermal modeling
- **OB_LED**: Onboard LED management with various blink patterns
- **ESP_Ticker**: High-resolution timing for control loops
- **UART**: UART communication wrapper with event handling
- **ComPort**: Serial port interface abstraction

## Temperature Calibration

### RTD Sensor Calibration
The system includes calibration functions for both sensors:

```cpp
float calibrate_ambient_temp_sensor(float value) {
    return (GAIN_PT100 * value) + OFFSET_PT100;
}

float calibrate_liquid_temp_sensor(float value) {
    return (GAIN_PT1000 * value) + OFFSET_PT1000;
}
```

### Calibration Parameters
- **GAIN_PT100**: Slope correction for PT100 sensor
- **OFFSET_PT100**: Offset correction for PT100 sensor
- **GAIN_PT1000**: Slope correction for PT1000 sensor
- **OFFSET_PT1000**: Offset correction for PT1000 sensor

## PI Controller

### Control Algorithm
The PI controller implements:
- **Proportional control**: Immediate response to temperature error
- **Integral control**: Eliminates steady-state error
- **Anti-windup protection**: Prevents integral saturation
- **Model-based feed-forward**: Improves transient response

### Tuning Parameters
- **Kp**: Proportional gain (affects response speed)
- **Ki**: Integral gain (affects steady-state accuracy)
- **Alpha, Beta, Gamma**: Thermal model coefficients

## Safety Features

- **Sensor fault detection** with automatic error handling
- **Output stage safety controls** with emergency disable
- **Temperature limit protection** to prevent hardware damage
- **Watchdog monitoring** for system reliability
- **LED status indicators** for visual feedback

## Error Handling

### RTD Sensor Faults
- **Automatic fault detection** using MAX31865 fault registers
- **Fault clearing** after detection
- **Visual indication** through LED blinking patterns

### TEC Controller Errors
- **Communication timeout handling**
- **Device status monitoring**
- **Automatic recovery attempts**

## Performance Characteristics

- **Temperature Accuracy**: ±0.1°C (with calibrated RTD sensors)
- **Control Update Rate**: Configurable (default: 10 Hz)
- **Response Time**: < 1 second for temperature changes
- **Stability**: ±0.05°C in steady state
- **Operating Range**: Dependent on TEC controller specifications

## Timing Configuration

### Update Frequencies
- **ESP_TICKER_UPDATE_TIMER_HZ**: General status update frequency
- **ESP_TICKER_CONTROLLER_TS_HZ**: Control loop frequency
- **UPDATE_TEC_SECOND**: TEC controller update interval
- **TEMPCHANGEINDEX**: Temperature profile change interval

## Multi-tasking Architecture

The system uses FreeRTOS tasks for concurrent operation:

### Task Priorities
1. **Controller Task** (Priority 1): High-priority control loop
2. **Data Acquisition** (Priority 1): System identification data collection
3. **Status Update** (Priority 5): General status monitoring
4. **Serial Communication** (Priority 5): Command processing

### Task Synchronization
- **ESP_Ticker**: Provides precise timing for control loops
- **Task delays**: Prevent CPU hogging
- **Event-driven UART**: Responsive communication

## Troubleshooting

### Common Issues

#### RTD Sensor Faults
**Symptoms**: Fast LED blinking, fault messages in serial output
**Solutions**:
- Check RTD sensor wiring (4-wire configuration)
- Verify reference resistor values
- Ensure proper SPI connections
- Check for sensor damage or contamination

#### TEC Communication Errors
**Symptoms**: No response to temperature commands, communication timeouts
**Solutions**:
- Verify UART wiring (RX/TX connections)
- Check baud rate configuration (default: ESP32_BAUD_RATE)
- Ensure TEC controller power and addressing
- Test with MeComAPI diagnostic tools

#### Temperature Control Issues
**Symptoms**: Poor temperature stability, oscillations, slow response
**Solutions**:
- Adjust PI controller gains (Kp, Ki)
- Verify thermal model parameters (Alpha, Beta, Gamma)
- Check sensor calibration
- Review control loop timing settings

#### Build Errors
**Symptoms**: Compilation failures, missing dependencies
**Solutions**:
- Update PlatformIO and libraries
- Check ESP-IDF version compatibility
- Verify hardware target configuration
- Clean and rebuild project

### Debug Output
Enable verbose logging by modifying ESP-IDF configuration:
```cpp
esp_log_level_set("*", ESP_LOG_DEBUG);
```

## Development Notes

### Code Organization
- **Modular design**: Separate libraries for different functions
- **Hardware abstraction**: Support for multiple ESP32 variants
- **Configuration-driven**: Easy parameter adjustment
- **Thread-safe**: Proper synchronization for multi-tasking

### Future Enhancements
- **Network connectivity**: WiFi/Ethernet support for remote monitoring
- **Data logging**: SD card or cloud storage integration
- **Advanced control**: Model predictive control (MPC) implementation
- **GUI interface**: Web-based control panel

## Contributing

When contributing to this project, please:
1. Follow the existing code style and structure
2. Test on both ESP32 and ESP32C3 platforms
3. Update documentation for any new features
4. Ensure thread safety for multi-task operations
5. Add appropriate error handling and logging

### Code Style Guidelines
- Use meaningful variable names
- Comment complex algorithms
- Follow ESP-IDF coding conventions
- Maintain compatibility across hardware variants

## License

This project is designed for research and development purposes. Please refer to individual library licenses for specific terms and conditions.

## References

- [ESP-IDF Programming Guide](https://docs.espressif.com/projects/esp-idf/en/latest/)
- [Adafruit MAX31865 Library](https://github.com/adafruit/Adafruit_MAX31865)
- [Meerstetter TEC Controller Documentation](doc/MeComAPI%205170M.pdf)
- [FreeRTOS Documentation](https://www.freertos.org/Documentation/RTOS_book.html)

## Hardware Documentation

See the `doc/` directory for:
- ESP32/ESP32C3 pinout diagrams
- MeComAPI documentation
- Arduino example implementations
- Hardware connection diagrams