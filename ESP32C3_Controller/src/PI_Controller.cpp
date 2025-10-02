#include "PI_Controller.h"

PI_Controller::PI_Controller(float alpha, float beta, float gamma, float Kp, float Ki, float Ts) {
    this->alpha = alpha;
    this->beta = beta;
    this->gamma = gamma;
    this->Kp = Kp;
    this->Ki = Ki;
    this->Ts = Ts;
    this->rh = 25.0f;
    this->Tl_init = 25.0f;
    this->Kh = beta/(-alpha);
    this->Ka = gamma/(-alpha);
}

PI_Controller::~PI_Controller() {
    // Destructor implementation (if needed)
}

float PI_Controller::compute(float Tl_ref, float Th_meas, float Ta_meas, bool push_to_tec) {
    // Estimate the liquid temperature using the model
    if (!init_cond_set) {
        Tl_hat = Ta_meas;
        // Tl_hat = Tl_init; // set initial condition for testing
        init_cond_set = 1;
    }
    // 1) observer update
    float del_Tl = (alpha * Tl_hat) + (beta * Th_meas) + (gamma * Ta_meas);
    Tl_hat += del_Tl;

    // 2) error and feed-forward
    float error = Tl_ref - Tl_hat;
    float rh_ff = (Tl_ref - Ka*Ta_meas) / Kh;

    // 3) PI (continuous Ki)
    Integral += (error * Ts);
    float rh_pi = Kp * error + Ki * Integral;

    // 4)Compose and saturate
    float rh_unsat = rh_ff + rh_pi;
    float rh_sat = rh_unsat;
    if (rh_sat >= SATURATION_UPPER) {
        rh_sat = SATURATION_UPPER;
    }
    if (rh_sat <= SATURATION_LOWER) {
        rh_sat = SATURATION_LOWER;
    }
    rh = rh_sat;  

    // 5) back-calculation anti-windup
    // Integral = Integral + (Ki*e*Ts) + Kaw*(rh_applied - rh_unsat); // This pulls the integral back when saturation occurs
    // This part is done above already -> Integral = Integral + (Ki*e*Ts)
    if (push_to_tec) { rh_applied = rh; }
    Integral += KAW * (rh_applied - rh_unsat);
    // optional hard clamping anti-windup
    if (Integral > ANTI_WINDUP_UPPER) {
        Integral = ANTI_WINDUP_UPPER;
    } else if (Integral < ANTI_WINDUP_LOWER) {
        Integral = ANTI_WINDUP_LOWER;
    }

    return rh;
}

void PI_Controller::reset() {
    init_cond_set = 0;
    Integral = 0.0f;
    Tl_hat = 0.0f;
}

void PI_Controller::setTlInitalCondition(float Tl_init) {
    this->Tl_init = Tl_init;
}
