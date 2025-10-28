#ifdef ARDUINO
#undef ARDUINO
#endif

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include <Adafruit_MAX31865.h>
#include "esp_log.h"
#include "esp_timer.h"
#include "OB_LED.h"
#include "UART.h"
#include "MeCom.h"
#include "MePort.h"
#include "EspTicker.h"
#include "PI_Controller.h"
#include "config.h"
// SSD1306 display
#include "SSD1306_128x64.h"

#if CONFIG_IDF_TARGET_ESP32C3
#warning "Building for ESP32C3"
#elif CONFIG_IDF_TARGET_ESP32
#warning "Building for ESP32"
#else
#warning "Unknown target"
#endif

static const char *TAG = "main";
// Set mode
bool systemIndentification = false;
bool testingController = false;
bool enantios = true;

// Onboard LED
#if CONFIG_IDF_TARGET_ESP32C3
    OB_LED *onboard_led;
    OB_LED *onboard_led2;
#elif CONFIG_IDF_TARGET_ESP32
    OB_LED *onboard_led;
#endif

// Set the communication interface type to ComPort (UART)
MePort_InterfaceType InterfaceType = ComPort;
// TECController-related variables
MeParFloatFields holderTemp;
MeParFloatFields targetHolderTemp;
MeParFloatFields targetHolderTempSet;
MeParFloatFields actualOutputCurrent;
MeParFloatFields actualOutputVoltage;
MeParLongFields outputStageEnable;          // 0 = Static Off (Disabled), 1 = Static On (Enabled)
MeParLongFields deviceStatus;               // 1 = Ready, 2 = Run
MeParLongFields temperatureIsStable;        // 0 = Idle, 1 = Controlling, 2 = Stable

// Setup the SSD1306 OLED display (400 kHz)
SSD1306_128X64 *oled = nullptr;

// Setup the UART for TEC controller communication 
UART uart_TECController(ESP32_RX_PIN, ESP32_TX_PIN, ESP32_BAUD_RATE, 256, UART_NUM_1);

// Setup PI Controller
PI_Controller pi_controller(ALPHA, BETA, GAMMA, PI_CONTROLLER_KP, PI_CONTROLLER_KI, ESP_TICKER_CONTROLLER_DT_S);
int64_t pi_time_now = esp_timer_get_time();
int64_t pi_last_us = pi_time_now;
int ct_counter = 0;
bool do_control = false;
bool control_enabled = false;
float controller_Tl_hat = 0.0f;
float controller_Integral = 0.0f;
float controller_rh = 0.0f;

// Setup the MAX31865 RTD sensor
Adafruit_MAX31865 ambientTemp = Adafruit_MAX31865(ESP32_RTD_CS_PIN, ESP32_RTD_DI_PIN, ESP32_RTD_DO_PIN, ESP32_RTD_CLK_PIN);
Adafruit_MAX31865 liquidTemp = Adafruit_MAX31865(ESP32_RTD_CS_PIN2, ESP32_RTD_DI_PIN, ESP32_RTD_DO_PIN, ESP32_RTD_CLK_PIN);

// Setup ESP Ticker for high-resolution timing
EspTicker *espTicker_Update;
EspTicker *espTicker_ID;
EspTicker *espTicker_CT;

// Temp for data acquisition task
static const float tempArray[10] = {35.2f, 50.0f, 38.5f, 23.4f, 9.75f, 33.8f, 45.0f, 24.4f, 35.0f, 25.0f};

// Temperature-related variables
float refLiquidTempf;
float ambientTempf;
float liquidTempf;
int counter = 0;
int Tempindex = 0;
int lenArray = sizeof(tempArray) / sizeof(tempArray[0]);

// Timing
int64_t now_us = esp_timer_get_time();
int64_t last_us = now_us;
int64_t delta_us;

void setLed(bool sensorFault = false) {
    if (sensorFault) {
#if CONFIG_IDF_TARGET_ESP32C3
        onboard_led->setPace(LED_BLINK_FAST);
        onboard_led2->setPace(LED_BLINK_FAST);
#elif CONFIG_IDF_TARGET_ESP32
        onboard_led->setPace(LED_BLINK_FAST);
#endif
    } else {
#if CONFIG_IDF_TARGET_ESP32C3
        onboard_led->setPace(LED_BLINK_AIRPLANE_TWICE);
        onboard_led2->setPace(LED_BLINK_AIRPLANE_TWICE);
#elif CONFIG_IDF_TARGET_ESP32
        onboard_led->setPace(LED_BLINK_AIRPLANE_TWICE);
#endif
    }
}

float calibrate_ambient_temp_sensor(float value) {
    // Y = mX + b
    return (GAIN_PT100 * value) + OFFSET_PT100;
}

float calibrate_liquid_temp_sensor(float value) {
    // Y = mX + b
    return (GAIN_PT1000 * value) + OFFSET_PT1000;
}

void data_acquisition_task(void *pvParameters) {
    // Setup ESP Ticker for high-resolution timing system identification
    EspTicker espTicker_ID;
    espTicker_ID.start(ESP_TICKER_UPDATE_TIMER_HZ);

    // Enable TEC output stage
    outputStageEnable.Value = 1; // Enable TEC output stage
    MeCom_TEC_Ope_OutputStageEnable(TEC_ADDRESS, TEC_INSTANCE, &outputStageEnable, MeSet);
    // Set initial target temperature
    targetHolderTempSet.Value = tempArray[0];
    MeCom_TEC_Tem_TargetObjectTemp(TEC_ADDRESS, TEC_INSTANCE, &targetHolderTempSet, MeSet);

    now_us = esp_timer_get_time();

    while (1) {
        espTicker_ID.wait();

        // Temperature readings
        ambientTempf = calibrate_ambient_temp_sensor(ambientTemp.temperature(RTD_NOMINAL_PT100, RTD_RREF_PT100));
        liquidTempf = calibrate_liquid_temp_sensor(liquidTemp.temperature(RTD_NOMINAL_PT1000, RTD_RREF_PT1000));

        uint8_t ambientFault = ambientTemp.readFault();
        uint8_t liquidFault = liquidTemp.readFault();
        if (ambientFault) {
            printf("PT100 Fault: 0x%02X\n", ambientFault);
            ambientTemp.clearFault();
        }
        if (liquidFault) {
            printf("PT1000 Fault: 0x%02X\n", liquidFault);
            liquidTemp.clearFault();
        }
        if (ambientFault || liquidFault) {
            setLed(true);
        }
        else {
            setLed(false);
        }

        //TEC Controller readings
        MeCom_TEC_Mon_ObjectTemperature(TEC_ADDRESS, TEC_INSTANCE, &holderTemp, MeGet);
        MeCom_TEC_Mon_TargetObjectTemperature(TEC_ADDRESS, TEC_INSTANCE, &targetHolderTemp, MeGet);
        MeCom_TEC_Mon_ActualOutputCurrent(TEC_ADDRESS, TEC_INSTANCE, &actualOutputCurrent, MeGet);
        MeCom_TEC_Mon_ActualOutputVoltage(TEC_ADDRESS, TEC_INSTANCE, &actualOutputVoltage, MeGet);

        // Setting new target temperature every TEMPCHANGEINDEX
        counter++;
        if (counter == TEMPCHANGEINDEX) {
            counter = 0;
            Tempindex++;
            if (Tempindex >= lenArray) {
                Tempindex = 0;
            }
            targetHolderTempSet.Value = tempArray[Tempindex]; // Set target temperature to the next value in the array
            MeCom_TEC_Tem_TargetObjectTemp(TEC_ADDRESS, TEC_INSTANCE, &targetHolderTempSet, MeSet);
        }
        now_us = esp_timer_get_time();
        delta_us = now_us - last_us;
        last_us = now_us;
        printf("%0.5f, %0.5f, %0.5f, %0.5f, %0.5f, %0.5f, %d, %d, %lld\n", ambientTempf, liquidTempf, holderTemp.Value, targetHolderTemp.Value, actualOutputCurrent.Value, actualOutputVoltage.Value, counter, Tempindex, delta_us);
    }
}

// simple mapping for MePort errors (extend as needed)
static const char* MePortErrorToString(int32_t err) {
    switch (err) {
        case 0:  return "No error";
        case MEPORT_ERROR_CMD_NOT_AVAILABLE: return "Cmd not available";
        case MEPORT_ERROR_DEVICE_BUSY:       return "Device busy";
        case MEPORT_ERROR_GENERAL_COM:       return "General com error";
        case MEPORT_ERROR_FORMAT:            return "Format error";
        case MEPORT_ERROR_PAR_NOT_AVAILABLE: return "Param N/A";
        case MEPORT_ERROR_PAR_NOT_WRITABLE:  return "Param not writable";
        case MEPORT_ERROR_PAR_OUT_OF_RANGE:  return "Param out of range";
        case MEPORT_ERROR_PAR_INST_NOT_AVAILABLE: return "Instance N/A";
        case MEPORT_ERROR_SET_TIMEOUT:       return "Set timeout";
        case MEPORT_ERROR_QUERY_TIMEOUT:     return "Query timeout";
        default: return "Unknown error";
    }
}

void update_status(void *pvParameters) {
    // Setup ESP Ticker for high-resolution timing updating values
    EspTicker espTicker_Update;
    espTicker_Update.start(ESP_TICKER_UPDATE_TIMER_HZ);

    while (1) {
        espTicker_Update.wait();

        // Temperature readings
        ambientTempf = calibrate_ambient_temp_sensor(ambientTemp.temperature(RTD_NOMINAL_PT100, RTD_RREF_PT100));
        if (!enantios) {
            liquidTempf = calibrate_liquid_temp_sensor(liquidTemp.temperature(RTD_NOMINAL_PT1000, RTD_RREF_PT1000));
        }
        uint8_t ambientFault = ambientTemp.readFault();
        uint8_t liquidFault = liquidTemp.readFault();
        if (ambientFault) {
            printf("PT100 Fault: 0x%02X\n", ambientFault);
            ambientTemp.clearFault();
        }
        if (!enantios) {
            if (liquidFault) {
                printf("PT1000 Fault: 0x%02X\n", liquidFault);
                liquidTemp.clearFault();
            }
        }

        if (!enantios) {
            if (ambientFault || liquidFault) {
                setLed(true);
            }
            else {
                setLed(false);
            }
        }
        else {
            if (ambientFault) {
                setLed(true);
            }
            else {
                setLed(false);
            }
        }

        //TEC Controller readings
        MeCom_TEC_Mon_ObjectTemperature(TEC_ADDRESS, TEC_INSTANCE, &holderTemp, MeGet);
        MeCom_TEC_Mon_TargetObjectTemperature(TEC_ADDRESS, TEC_INSTANCE, &targetHolderTemp, MeGet);
        MeCom_TEC_Ope_OutputStageEnable(TEC_ADDRESS, TEC_INSTANCE, &outputStageEnable, MeGet);
        MeCom_COM_DeviceStatus(TEC_ADDRESS, &deviceStatus, MeGet);
        MeCom_TEC_Mon_TemperatureIsStable(TEC_ADDRESS, TEC_INSTANCE, &temperatureIsStable, MeGet);
    
    }
}

void print_status() {
    // Get current status for system identification only because it is not updated in update_status task
    if (systemIndentification) {
        MeCom_TEC_Ope_OutputStageEnable(TEC_ADDRESS, TEC_INSTANCE, &outputStageEnable, MeGet);
        MeCom_COM_DeviceStatus(TEC_ADDRESS, &deviceStatus, MeGet);
        MeCom_TEC_Mon_TemperatureIsStable(TEC_ADDRESS, TEC_INSTANCE, &temperatureIsStable, MeGet);
    }

    // Output status
    if (testingController) {
        // there is still liquid temp
        // message format:
        // ambientTemp: float, liquidTemp: float, holderTemp: float, 
        // targetHolderTemp: float, outputStageEnable: string,
        // TECdeviceStatus: string, TECtemperatureIsStable: string
        printf("%0.2f, %.2f, %.2f, %.2f, %s, %s, %s\n", 
            ambientTempf, liquidTempf, holderTemp.Value, 
            targetHolderTemp.Value,
            ((float)outputStageEnable.Value == 0) ? "Disabled" : (((float)outputStageEnable.Value == 1) ? "Enabled" : "Unknown"),
            ((float)deviceStatus.Value == 1) ? "Ready" : (((float)deviceStatus.Value == 2) ? "Run" : "Unknown"),
            ((float)temperatureIsStable.Value == 0) ? "Idle" : (((float)temperatureIsStable.Value == 1) ? "Controlling" : (((float)temperatureIsStable.Value == 2) ? "Stable" : "Unknown")));   // holder temp status (TEC controller)

    } else {
        // for real system control, there is no liquid temp
        // message format:
        // predictedLiquidTemp(PI controller): float, desiredLiquidTemp: float, ambientTemp: float, 
        // holderTemp: float, targetHolderTemp: float, expectedHolderTemp(PI controller's output): float,
        // liquidTempReachedSteadyState: bool, PIControllerStatus: bool, TECoutputStageEnable: bool,
        // TECdeviceStatus: bool, TECtemperatureIsStable: bool
        printf("%.2f, %.2f, %.2f, %.2f, %.2f, %.2f, %s, %s, %s, %s, %s\n",
            controller_Tl_hat, refLiquidTempf, ambientTempf,
            holderTemp.Value, targetHolderTemp.Value, controller_rh,
            (controller_Integral >= -19.0 && controller_Integral <= 19.0 && abs(controller_Tl_hat - refLiquidTempf) < STEADYSTATETHRESHOLD) ? "True" : "False",   // liquid temp reached steady state (integral term small enough)
            control_enabled ? "True" : "False",
            ((float)outputStageEnable.Value == 0.0) ? "Disabled" : (((float)outputStageEnable.Value == 1.0) ? "Enabled" : "Unknown"),
            ((float)deviceStatus.Value == 1.0) ? "Ready" : ((float)deviceStatus.Value == 2.0) ? "Run" : (((float)deviceStatus.Value == 3.0) ? "Error" :"Unknown"),
            ((float)temperatureIsStable.Value == 0.0) ? "Idle" : (((float)temperatureIsStable.Value == 1.0) ? "Controlling" : (((float)temperatureIsStable.Value == 2.0) ? "Stable" : "Unknown")));   // holder temp status (TEC controller)
    }
}

void serial_pc_communication_task(void *pvParameters) {
    while (1) {
        if (Serial.available()) {
            String command = Serial.readStringUntil('\n');
            command.trim(); // Remove any leading/trailing whitespace

            if (command.startsWith("SET_HOLDER_TEMP ")) {
                String tempStr = command.substring(16);
                float newTemp = tempStr.toFloat();
                targetHolderTempSet.Value = newTemp;
                MeCom_TEC_Tem_TargetObjectTemp(TEC_ADDRESS, TEC_INSTANCE, &targetHolderTempSet, MeSet);
                printf("Holder temperature set to %.2f°C\n", newTemp);
                print_status();
            } else if (command == "GET_STATUS") {
                // Get current status
                print_status();

            } else if (command == "DISABLE") {
                outputStageEnable.Value = 0; // Disable TEC output stage
                MeCom_TEC_Ope_OutputStageEnable(TEC_ADDRESS, TEC_INSTANCE, &outputStageEnable, MeSet);
                print_status();

            } else if (command == "ENABLE") {
                outputStageEnable.Value = 1; // Enable TEC output stage
                MeCom_TEC_Ope_OutputStageEnable(TEC_ADDRESS, TEC_INSTANCE, &outputStageEnable, MeSet);
                print_status();

            } else if (command == "START_CONTROL") {
                // Enable TEC Controller
                outputStageEnable.Value = 1; // Enable TEC output stage
                MeCom_TEC_Ope_OutputStageEnable(TEC_ADDRESS, TEC_INSTANCE, &outputStageEnable, MeSet);
                // Enable control
                control_enabled = true;
                do_control = true; // Force control update

            } else if (command == "STOP_CONTROL") {
                // Disable TEC Controller
                outputStageEnable.Value = 0; // Disable TEC output stage
                MeCom_TEC_Ope_OutputStageEnable(TEC_ADDRESS, TEC_INSTANCE, &outputStageEnable, MeSet);
                // Disable control
                control_enabled = false;
                do_control = false; // Stop control updates

            } else if (command.startsWith("SET_LIQUID_TEMP ")) {
                String tempStr = command.substring(16);
                refLiquidTempf = tempStr.toFloat();
                ct_counter = 0;
                do_control = true; // Force control update

            } else if (command == "RESET_LTC") {
                pi_controller.reset();
                ct_counter = 0;
                control_enabled = false;
                do_control = false;

            } else if (command == "RESET_TEC") {
                MeCom_ResetDevice(TEC_ADDRESS);

            } else {
                printf("Unknown command\n");
            }
        }
        vTaskDelay(pdMS_TO_TICKS(100)); // Small delay to prevent task hogging CPU
    }
}

void controller_task_test(void *pvParameters) {
    // Setup ESP Ticker for high-resolution timing control system
    EspTicker espTicker_CT;
    espTicker_CT.start(ESP_TICKER_CONTROLLER_TS_HZ);

    outputStageEnable.Value = 1; // Enable TEC output stage
    MeCom_TEC_Ope_OutputStageEnable(TEC_ADDRESS, TEC_INSTANCE, &outputStageEnable, MeSet);

    pi_controller.setTlInitalCondition(liquidTempf);    // set initial condition to current liquid temp for testing
    float control_signal;
    bool allow_integrate = true;
    refLiquidTempf = tempArray[0];

    while (1) {
        espTicker_CT.wait();
        // Controller logic here

        // Some governor logics
        // send the control signal to the TEC controller every UPDATE_TEC_SECOND
        if (ct_counter % (int)(UPDATE_TEC_SECOND * ESP_TICKER_CONTROLLER_TS_HZ) == 0 || do_control) {
            control_signal = pi_controller.compute(refLiquidTempf, holderTemp.Value, ambientTempf, true);
            targetHolderTempSet.Value = control_signal;
            MeCom_TEC_Tem_TargetObjectTemp(TEC_ADDRESS, TEC_INSTANCE, &targetHolderTempSet, MeSet);
            allow_integrate = true;
            do_control = false;
        }
        else {
            control_signal = pi_controller.compute(refLiquidTempf, holderTemp.Value, ambientTempf, false);
            allow_integrate = false;
        }
        printf("%.5f, %.5f, %.5f, %.5f, %.5f, %.5f, %.5f, %d\n", 
            liquidTempf, pi_controller.Tl_hat, refLiquidTempf, 
            control_signal, pi_controller.Integral, holderTemp.Value, 
            ambientTempf, allow_integrate);
        ct_counter++;

        // Setting new target temperature every TEMPCHANGEINDEX_CT
        counter++;
        if (counter == TEMPCHANGEINDEX_CT) {
            counter = 0;
            Tempindex++;
            if (Tempindex >= lenArray) {
                Tempindex = 0;
            }
            refLiquidTempf = tempArray[Tempindex]; // Set target temperature to the next value in the array
            ct_counter = 0;
            do_control = true; // Force control update
        }

    }
}

void controller_task(void *pvParameters) {
    // Setup ESP Ticker for high-resolution timing control system
    EspTicker espTicker_CT;
    espTicker_CT.start(ESP_TICKER_CONTROLLER_TS_HZ);

    pi_controller.setTlInitalCondition(ambientTempf);       // set initial condition to current ambient temp
    float control_signal;
    bool allow_integrate = true;
    refLiquidTempf = 24.0f; // default reference liquid temp

    while (1) {
        espTicker_CT.wait();
        // Controller logic here
        
        if (control_enabled) {
            // Some governor logics
            // send the control signal to the TEC controller every UPDATE_TEC_SECOND
            if (ct_counter % (int)(UPDATE_TEC_SECOND * ESP_TICKER_CONTROLLER_TS_HZ) == 0 || do_control) {
                control_signal = pi_controller.compute(refLiquidTempf, holderTemp.Value, ambientTempf, true);
                targetHolderTempSet.Value = control_signal;
                MeCom_TEC_Tem_TargetObjectTemp(TEC_ADDRESS, TEC_INSTANCE, &targetHolderTempSet, MeSet);
                allow_integrate = true;
                do_control = false;
                ct_counter = 0;
            }
            else {
                control_signal = pi_controller.compute(refLiquidTempf, holderTemp.Value, ambientTempf, false);
                allow_integrate = false;
            }
            // printf("%.5f, %.5f, %.5f, %.5f, %.5f, %.5f, %.5f, %d\n", 
            //     liquidTempf, pi_controller.Tl_hat, refLiquidTempf, 
            //     control_signal, pi_controller.Integral, holderTemp.Value, 
            //     ambientTempf, allow_integrate);
            controller_Tl_hat = pi_controller.Tl_hat;
            controller_Integral = pi_controller.Integral;
            controller_rh = pi_controller.rh;
            ct_counter++;
        }
        else {
            pi_controller.reset();
            allow_integrate = false;
            do_control = false;
            ct_counter = 0;
            // printf("%.5f, %.5f, %.5f, %.5f, %.5f, %.5f, %.5f, %d\n", 
            //     liquidTempf, pi_controller.Tl_hat, refLiquidTempf, 
            //     0.0f, pi_controller.Integral, holderTemp.Value, 
            //     ambientTempf, allow_integrate);
        }
    }
}

extern "C" void app_main(void)
{
    
#if CONFIG_IDF_TARGET_ESP32
    initArduino();
    Serial.begin(115200);   // Doesn't work for ESP32C3 (AIRM2M ESP32 CORE w/o Flash) (maybe, on a flash model, it works) currently. It might have had different internal default routing for UART0
#elif CONFIG_IDF_TARGET_ESP32C3
    initArduino();
    Serial.begin(115200);   // Doesn't work for ESP32C3 (AIRM2M ESP32 CORE w/o Flash) (maybe, on a flash model, it works) currently. It might have had different internal default routing for UART0
#endif

    // Setup the UART for TEC controller communication
    if (uart_TECController.setup() != ESP_OK) {
        ESP_LOGE(TAG, "Failed to set up UART");
        return;
    }

    // Install event-driven UART reception
    if (uart_TECController.install_event_queue() != ESP_OK) {
        ESP_LOGE(TAG, "Failed to install UART event queue");
        return;
    }


    // SSD1306 display
    oled = new SSD1306_128X64(SSD1306_SDA_PIN, SSD1306_SCL_PIN, 400000, I2C_NUM_0, 0x3C);
    if (oled == nullptr) {
        ESP_LOGE(TAG, "Failed to allocate SSD1306 object");
    }
    // Show a startup message
    oled->display_powerOn();
    vTaskDelay(pdMS_TO_TICKS(10000));
    // Clear and show ready
    oled->display_image(0, 0, FRAME_WIDTH, FRAME_HEIGHT, FRAME);

    // Disable TEC output stage
    outputStageEnable.Value = 0; // Disable TEC output stage
    MeCom_TEC_Ope_OutputStageEnable(TEC_ADDRESS, TEC_INSTANCE, &outputStageEnable, MeSet);

    // Initialize RTD sensor
    ambientTemp.begin(MAX31865_4WIRE);
    liquidTemp.begin(MAX31865_4WIRE);
    ambientTempf = calibrate_ambient_temp_sensor(ambientTemp.temperature(RTD_NOMINAL_PT100, RTD_RREF_PT100));
    liquidTempf = calibrate_liquid_temp_sensor(liquidTemp.temperature(RTD_NOMINAL_PT1000, RTD_RREF_PT1000));

    // Start communication task
    if (systemIndentification) {
        xTaskCreate(data_acquisition_task, "data_acquisition_task", 4096, NULL, 1, NULL);      // for system identification
        xTaskCreate(serial_pc_communication_task, "serial_pc_communication_task", 4096, NULL, 5, NULL); // for normal operation
    }
    else {
        xTaskCreate(update_status, "update_status", 4096, NULL, 5, NULL);   // for normal operation
        xTaskCreate(serial_pc_communication_task, "serial_pc_communication_task", 4096, NULL, 5, NULL); // for normal operation
        if (testingController) {
            xTaskCreate(controller_task_test, "controller_task_test", 4096, NULL, 1, NULL); // for normal operation
        }
        else {
            xTaskCreate(controller_task, "controller_task", 4096, NULL, 1, NULL); // for normal operation
        }
    }

    // Initialize onboard LED
#if CONFIG_IDF_TARGET_ESP32C3
    onboard_led = new OB_LED(ONBOARD_LED);
    onboard_led2 = new OB_LED(ONBOARD_LED_2);
#elif CONFIG_IDF_TARGET_ESP32
    onboard_led = new OB_LED(ONBOARD_LED);
#endif

    while (1) {
        vTaskDelay(pdMS_TO_TICKS(500));
        // Update display
        int32_t err = MePort_LastError; // read volatile
        if (oled) {
            char buf[64];
            snprintf(buf, sizeof(buf), "%s(%d)", MePortErrorToString(err), int(err));
            oled->update_values(controller_Tl_hat, refLiquidTempf, holderTemp.Value, controller_rh, ambientTempf, controller_Integral, buf);
            if (err != 0) {
                // clear only if no error
                MePort_LastError = 0; // clear volatile
            }
        }
    }
}