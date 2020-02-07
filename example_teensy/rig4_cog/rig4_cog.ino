// pins
const int joy_x = A0;
const int joy_y = A1;
const int water = 0;
const int speaker = 1;
const int lick = 2;
const int center_led = 3;
const int left_led = 4;
const int right_led = 5;

// variables to control digital I/O
unsigned int water_start = 0, water_dur = 0;
unsigned int tone_freq = 0, tone_dur = 0;
unsigned int center_led_start = 0, center_led_dur = 0,
              left_led_start = 0, left_led_dur = 0,
              right_led_start = 0, right_led_dur = 0;
unsigned int lick_state = 0;
int joy_avg_x = 0, joy_avg_y = 0;

// variables to control serial output
unsigned int print_time = millis(), print_delay = 4;

// lick interrupt function
void lick_interrupt() {
  lick_state = !digitalRead(lick);
}

void calibrate_joystick(int n_samples=1000) {

  for (int i=0; i<n_samples; i++) {
    joy_avg_x += int(analogRead(joy_x)/2.048-1000);
    joy_avg_y += int(analogRead(joy_y)/2.048-1000);
  }
  
  joy_avg_x /= n_samples;
  joy_avg_y /= n_samples;
  
}

void setup() {
  
  // set up joystick analog read
  analogReadResolution(12);
  analogReadAveraging(16);

  // set up digital I/O
  pinMode(water, OUTPUT);
  pinMode(center_led, OUTPUT);
  pinMode(left_led, OUTPUT);
  pinMode(right_led, OUTPUT);

  pinMode(lick, INPUT);
  attachInterrupt(digitalPinToInterrupt(lick), lick_interrupt, CHANGE);
  
  Serial.begin(2000000);

  calibrate_joystick();

}

unsigned int get_next_parameter() {
  union u_tag { 
    byte b[4];
    unsigned int val;
  } par;
  for (int i=0; i<4; i++){
    if ((Serial.available() > 0))
      par.b[i] = Serial.read();
    else
      par.b[i] = 0;
  }
  return par.val;
}

bool task_on = false;
void loop() {

  if (task_on) {
    unsigned int curr_time = millis();

    // read commands
    // int serial_avail = Serial.available();
    while (Serial.available()> 0) {
  
      unsigned int cmd = Serial.read();
      
     if (cmd == 'Z') {
      
        task_on = false;
        digitalWrite(water, LOW);
        digitalWrite(center_led, LOW);
        digitalWrite(left_led, LOW);
        digitalWrite(right_led, LOW);
        noTone(speaker);

     } else if (cmd == 'W') {
        
        water_start = curr_time;
        water_dur = get_next_parameter();
        digitalWrite(water, HIGH);
        
      } else if (cmd == 'T') {

        noTone(speaker);
        tone_freq = get_next_parameter();
        tone_dur = get_next_parameter();
        if (tone_dur > 0)
          tone(speaker, tone_freq, tone_dur);
     
      } else if (cmd == 'C') {
        
        center_led_start = curr_time;
        center_led_dur = get_next_parameter();
        digitalWrite(center_led, HIGH);
        
      } else if (cmd == 'L') {
        
        left_led_start = curr_time;
        left_led_dur = get_next_parameter();
        digitalWrite(left_led, HIGH);
        
      } else if (cmd == 'R') {
        
        right_led_start = curr_time;
        right_led_dur = get_next_parameter();
        digitalWrite(right_led, HIGH);
        
      } else if (cmd == 'J') {

        calibrate_joystick();
        
      }
      
    }
  
    if (curr_time > water_start + water_dur)
      digitalWrite(water, LOW);
    if (curr_time > center_led_start + center_led_dur)
      digitalWrite(center_led, LOW);
    if (curr_time > left_led_start + left_led_dur)
      digitalWrite(left_led, LOW);
    if (curr_time > right_led_start + right_led_dur)
      digitalWrite(right_led, LOW);
  
    if (curr_time > print_time) {
      
      Serial.print(int(analogRead(joy_x)/2.048-1000)-joy_avg_x);
      Serial.print(",");
      Serial.print(int(analogRead(joy_y)/2.048-1000)-joy_avg_y);
      Serial.print(",");
      Serial.println(lick_state);
      Serial.flush();
      
      print_time += print_delay;
      
    }
  
  } else {
    
    if (Serial.available() > 0){
      int cmd = Serial.read();
      if (cmd == 'A')
        task_on = true;
      else if (cmd == 'C')
        calibrate_joystick();
    }
  }
  
}
