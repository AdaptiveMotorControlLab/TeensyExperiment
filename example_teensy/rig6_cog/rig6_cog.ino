// pins
const int water = 0;
const int speaker = 1;
const int lick = 2;
const int center_led = 3;
const int left_led = 4;
const int right_led = 5;
const int opto_ttl = 6;
const int ephys_ttl = 7;

// variables to control digital I/O
unsigned int water_start = 0, water_dur = 0;
unsigned int tone_freq = 0, tone_dur = 0;
unsigned int center_led_start = 0, center_led_dur = 0,
              left_led_start = 0, left_led_dur = 0,
              right_led_start = 0, right_led_dur = 0;
unsigned int lick_state = 0;
unsigned int opto_ttl_start = 0, opto_duty_cycle = 0, opto_ttl_freq = 0, opto_ttl_width = 0, opto_ttl_dur = 0,
              ephys_ttl_start = 0, ephys_ttl_dur = 0;

// variables to control serial output
unsigned int print_time = millis(), print_delay = 4;

// lick interrupt function
void lick_interrupt() {
  lick_state = !digitalRead(lick);
}

void setup() {

  // set up digital I/O
  pinMode(water, OUTPUT);
  pinMode(center_led, OUTPUT);
  pinMode(left_led, OUTPUT);
  pinMode(right_led, OUTPUT);
  pinMode(opto_ttl, OUTPUT);
  pinMode(ephys_ttl, OUTPUT);

  pinMode(lick, INPUT);
  attachInterrupt(digitalPinToInterrupt(lick), lick_interrupt, CHANGE);

  analogWriteResolution(12);
  
  Serial.begin(2000000);
  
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
    while (Serial.available()> 0) {
  
      unsigned int cmd = Serial.read();
      
     if (cmd == 'Z') {
      
        task_on = false;
        digitalWrite(water, LOW);
        digitalWrite(center_led, LOW);
        digitalWrite(left_led, LOW);
        digitalWrite(right_led, LOW);
        analogWrite(opto_ttl, 0);
        digitalWrite(ephys_ttl, LOW);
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
        
      } else if (cmd == 'O') {
        
        opto_ttl_start = curr_time;
        opto_ttl_freq = get_next_parameter();
        opto_ttl_width = get_next_parameter();
        opto_ttl_dur = get_next_parameter();
        opto_duty_cycle = opto_ttl_width * opto_ttl_freq * 4096 / 1000;
        analogWriteFrequency(opto_ttl, opto_ttl_freq);
        analogWrite(opto_ttl, opto_duty_cycle);
        
      } else if (cmd == 'E') {

        ephys_ttl_start = curr_time;
        ephys_ttl_dur = get_next_parameter();
        digitalWrite(ephys_ttl, HIGH);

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
    if (curr_time > opto_ttl_start + opto_ttl_dur)
      analogWrite(opto_ttl, 0);
    if (curr_time > ephys_ttl_start + ephys_ttl_dur)
      digitalWrite(ephys_ttl, LOW);
  
    if (curr_time > print_time) {
      
      Serial.println(lick_state);
      Serial.flush();
      
      print_time += print_delay;
      
    }
  
  } else {
    
    if (Serial.available() > 0){
      
      int cmd = Serial.read();
      if (cmd == 'A') {
        
        task_on = true;
        
      } else if (cmd == 'Y') {
        
        _reboot_Teensyduino_();
        
      }     
    }   
  }
  
}
