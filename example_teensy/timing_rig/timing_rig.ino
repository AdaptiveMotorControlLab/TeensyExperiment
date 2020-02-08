/***
 * Teensy sketch for timing rig
 * 
 * Hardware Inputs: 
 * lick IR beam - 2
 *  
 * Hardware Outputs:
 * water valve - 0
 * speaker - 1
 * left, center, & right LED - 4,3,5
 * TTL to opto laser - 6
 * TTL to ephys - 7
 * 
 * Commands:
 * A = Start
 * Z = Stop
 * Y = Reboot
 * W = turn on water, parameters = duration
 * T = turn on tone, parameters = frequency, duration
 * C = turn on center LED, parameters = duration
 * L = turn on left LED, parameters = duration
 * R = turn on right LED, parameters = duration
 * O = turn on opto TTL (PWM), parameters = pulse frequency, pulse width, pulse duration
 * E = turn on ephys TTL, parameters = duration
 * 
 ***/

// constants
const long BAUD_RATE = 115200;
const int SAMPLE_RATE = 500;

// pins
const int water = 0;
const int speaker = 1;
const int lick = 2;
const int center_led = 3;
const int left_led = 4;
const int right_led = 5;
const int opto_ttl = 6;
const int ephys_ttl = 7;

// public variables to control I/O devices
bool task_on = false;
int last_print = 0;
bool water_on = false;
int water_start = 0, water_dur = 0;
int tone_freq = 0, tone_dur = 0;
bool center_led_on = false, left_led_on = false, right_led_on = false;
int center_led_start = 0, center_led_dur = 0,
      left_led_start = 0, left_led_dur = 0,
      right_led_start = 0, right_led_dur = 0;
bool opto_ttl_on = false;
int opto_ttl_start = 0, opto_ttl_freq = 0, opto_ttl_width = 0, opto_ttl_dur = 0;
bool ephys_ttl_on = false;
int ephys_ttl_start = 0, ephys_ttl_dur = 0;

// setup
void setup() {

  Serial.begin(BAUD_RATE);

  pinMode(water, OUTPUT);
  pinMode(speaker, OUTPUT);
  pinMode(lick, INPUT);
  pinMode(center_led, OUTPUT);
  pinMode(left_led, OUTPUT);
  pinMode(right_led, OUTPUT);
  pinMode(opto_ttl, OUTPUT);
  pinMode(ephys_ttl, OUTPUT);

  analogWriteResolution(12);

}

// Read & Write functions
int read16i() {
  union u_tag { 
    byte b[2];
    int val;
  } par;
  
  for (int i=0; i<2; i++){
    if ((Serial.available() > 0))
      par.b[i] = Serial.read();
    else
      par.b[i] = 0;
  }
  return par.val;
}

void write16i(int x){
  Serial.write(x);
  Serial.write(x >> 8);
}


void loop() {

  int curr_time = millis();

  // read commands
  while(Serial.available() > 0){
    unsigned int cmd = Serial.read();
    if (task_on){
      if(cmd == 'Z'){
        task_on = false;
      }else if(cmd == 'W'){
        water_start = curr_time;
        water_dur = read16i();
        if (water_dur >= 0){
          water_on = true;
        }
        digitalWrite(water, HIGH);
      }else if(cmd == 'T'){
        tone_freq = read16i();
        tone_dur = read16i();
        if (tone_dur >= 0){
          tone(speaker, tone_freq, tone_dur);
        }else{
          tone(speaker, tone_freq);
        }
      }else if(cmd == 'C'){
        center_led_start = curr_time;
        center_led_dur = read16i();
        if (center_led_dur >= 0){
          center_led_on = true;
        }
        digitalWrite(center_led, HIGH);
      }else if(cmd == 'L'){
        left_led_start = curr_time;
        left_led_dur = read16i();
        if (left_led_dur >= 0){
          left_led_on = true;
        }
        digitalWrite(left_led, HIGH);
      }else if(cmd == 'R'){
        right_led_start = curr_time;
        right_led_dur = read16i();
        if (right_led_dur >= 0){
          right_led_on = true;
        }
        digitalWrite(right_led, HIGH);
      }else if(cmd == 'O'){
        opto_ttl_start = curr_time;
        opto_ttl_freq = read16i();
        opto_ttl_width = read16i();
        opto_ttl_dur = read16i();
        if (opto_ttl_dur >= 0){
          opto_ttl_on = true;
        }
        analogWriteFrequency(opto_ttl, opto_ttl_freq);
        analogWrite(opto_ttl, opto_ttl_width * opto_ttl_freq * 4096 / 1000);
      }else if(cmd == 'E'){
        ephys_ttl_start = curr_time;
        ephys_ttl_dur = read16i();
        if (ephys_ttl_dur >= 0){
          ephys_ttl_on = true;
        }
        digitalWrite(ephys_ttl, HIGH);
      }
    }else{
      if (cmd == 'A'){
        task_on = true;
      }else if(cmd == 'Y'){
        _reboot_Teensyduino_();
      }
    }
  }

  // check signals
  if(water_on){
    if(curr_time > water_start+water_dur)
      digitalWrite(water, LOW);
  }
  if(center_led_on){
    if(curr_time > center_led_start + center_led_dur)
      digitalWrite(center_led, LOW);
  }
  if(left_led_on){
    if(curr_time > left_led_start + left_led_dur)
      digitalWrite(left_led, LOW);
  }
  if(right_led_on){
    if(curr_time > right_led_start + right_led_dur)
      digitalWrite(right_led, LOW);
  }
  if(opto_ttl_on){
    if(curr_time > opto_ttl_start + opto_ttl_dur)
      analogWrite(opto_ttl, 0);
  }
  if(ephys_ttl_on){
    if(curr_time > ephys_ttl_start + ephys_ttl_dur)
      digitalWrite(ephys_ttl, LOW);
  }
  
  // check print
  if(task_on){
    if(curr_time >= last_print + 1000/SAMPLE_RATE){
      last_print = curr_time;
      write16i(!digitalRead(lick));
      Serial.println();
      Serial.flush();
    }
  }


}
