#ifndef OB_LED_H_
#define OB_LED_H_

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_log.h"
#include "esp_err.h"
#include "driver/gpio.h"

#define LED_ON 1
#define LED_BLINK_SLOW 2
#define LED_BLINK_FAST 3
#define LED_BLINK_AIRPLANE_ONCE 4
#define LED_BLINK_AIRPLANE_TWICE 5

class OB_LED{
public:
    // Methods
    OB_LED(gpio_num_t pin);
    ~OB_LED();
    void setPace(int pace);
    static void run_task(void *pvParameter);
    void run();

    // Attributes
    gpio_num_t m_pin; // GPIO pin for the LED
    int m_delay = 0;
    bool m_blink = false;
    bool m_blink_airplane = false;
    int m_airplane_mode = 1;        // 0: AIRPLANR_ONCE, 1: AIRPLANR_TWICE
};

#endif // OB_LED_H_