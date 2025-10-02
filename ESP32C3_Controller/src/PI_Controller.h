#ifndef PI_CONTROLLER_H_
#define PI_CONTROLLER_H_

#include "esp_err.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "config.h"

// PI Controller class with anti-windup
// Model: Tl_hat = ALPHA * Tl_hat + BETA * Th + GAMMA * Ta

class PI_Controller
{
public:
    // Methods
    PI_Controller(float alpha, float beta, 
        float gamma, float Kp, 
        float Ki, float Ts);
    ~PI_Controller();

    float compute(float Tl_ref, float Th_meas, float Ta_meas, bool push_to_tec);
    void reset();
    void setTlInitalCondition(float Tl_init);

    // Attributes
    float alpha;
    float beta;
    float gamma;
    float Kp;
    float Ki;
    float Ts;
    float Kh;
    float Ka;
    float Tl_hat;
    float Tl_init;
    float Integral = 0.0f;
    float rh;
    float rh_applied;
    int init_cond_set = 0;


private:
    // Attributes
    static constexpr const char* TAG = "PI_Controller";


};



#endif // PI_CONTROLLER_H_