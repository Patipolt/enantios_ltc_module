#ifndef CONFIG_H_
#define CONFIG_H_

// Configuration for ESP Ticker (high-resolution timer)
#define ESP_TICKER_UPDATE_TIMER_HZ 5.0f   // 5 Hz ticker frequency

// Configuration for PI Controller
// #define ALPHA -0.00561624f      // -0.00576337 for office
#define ALPHA -0.00576337f
// #define BETA 0.0047467f         // 0.00515492  for office
#define BETA 0.00515492f
// #define GAMMA 0.000979502f      // 0.000760349 for office
#define GAMMA 0.000760349f
#define PI_CONTROLLER_KP 0.510498f
#define PI_CONTROLLER_KI 0.0026381f
#define ANTI_WINDUP_UPPER 20.0f
#define ANTI_WINDUP_LOWER -20.0f
#define SATURATION_UPPER 90.0f
#define SATURATION_LOWER 0.0f
#define KAW 0.3f // Anti-windup back-calculation gain
#define ESP_TICKER_CONTROLLER_TS_HZ (2.0f) // 2 Hz control ticker frequency
#define ESP_TICKER_CONTROLLER_DT_S (1.0f / ESP_TICKER_CONTROLLER_TS_HZ) // Control ticker period in seconds
#define UPDATE_TEC_SECOND 60.0f // Update TEC target every N control ticks
#define STEADYSTATETHRESHOLD 0.1f // Threshold for determining steady state in °C

// Configuration for Testing Controller
#define TEMPTIME_CT 10              // Time between temp changes in minute
#define TEMPCHANGEINDEX_CT (TEMPTIME_CT * 60 * 1000 / (1000/ESP_TICKER_CONTROLLER_TS_HZ))

// Configuration for TEC Controller 1091 Communication
#define ESP32_BAUD_RATE 921600
#define TEC_ADDRESS 0           // 0 for broadcast
#define TEC_INSTANCE 1          // 1 for the channel 1
#if CONFIG_IDF_TARGET_ESP32C3
    #define ESP32_RX_PIN GPIO_NUM_0
    #define ESP32_TX_PIN GPIO_NUM_1
#elif CONFIG_IDF_TARGET_ESP32
    #define ESP32_RX_PIN GPIO_NUM_16
    #define ESP32_TX_PIN GPIO_NUM_17
#endif

// Configuration for Data Acquisition Task
#define TEMPTIME 8              // Time between temp changes in minute
#define TEMPCHANGEINDEX (TEMPTIME * 60 * 1000 / (1000/ESP_TICKER_UPDATE_TIMER_HZ))

// Configuration for Onboard LED
#if CONFIG_IDF_TARGET_ESP32C3
    #define ONBOARD_LED GPIO_NUM_12         // Adjust if needed
    #define ONBOARD_LED_2 GPIO_NUM_13       // Adjust if needed
#elif CONFIG_IDF_TARGET_ESP32
    #define ONBOARD_LED GPIO_NUM_2          // Adjust if needed
#endif

// Configuration for Temperature Sensor PT100, PT1000 via MAX31865
#define RTD_RREF_PT100 430.0            // Reference resistor value in ohms
#define RTD_RREF_PT1000 4300.0          // Reference resistor value in ohms for PT1000
#define RTD_NOMINAL_PT100 100.0         // Nominal resistance at 0°C for PT100
#define RTD_NOMINAL_PT1000 1000.0       // Nominal resistance at 0°C for PT1000
#define GAIN_PT100 1.01595              // Gain calibration factor for PT100
#define GAIN_PT1000 1.02056             // Gain calibration factor for PT1000
#define OFFSET_PT100 -1.09919           // Offset calibration in °C for PT100
#define OFFSET_PT1000 -1.09772          // Offset calibration in °C for PT1000

#if CONFIG_IDF_TARGET_ESP32C3
    #define ESP32_RTD_CS_PIN GPIO_NUM_5     // Chip select pin for PT100
    #define ESP32_RTD_CS_PIN2 GPIO_NUM_7    // Chip select pin for PT1000
    #define ESP32_RTD_DI_PIN GPIO_NUM_4     // Data in pin for MAX31865
    #define ESP32_RTD_DO_PIN GPIO_NUM_8     // Data out pin for MAX31865
    #define ESP32_RTD_CLK_PIN GPIO_NUM_9    // Clock pin for MAX31865
#elif CONFIG_IDF_TARGET_ESP32
    #define ESP32_RTD_CS_PIN GPIO_NUM_26    // Chip select pin for PT100
    #define ESP32_RTD_CS_PIN2 GPIO_NUM_27   // Chip select pin for PT1000
    #define ESP32_RTD_DI_PIN GPIO_NUM_14    // Data in pin for MAX31865
    #define ESP32_RTD_DO_PIN GPIO_NUM_12    // Data out pin for MAX31865
    #define ESP32_RTD_CLK_PIN GPIO_NUM_13   // Clock pin for MAX31865
#endif

#endif // CONFIG_H_