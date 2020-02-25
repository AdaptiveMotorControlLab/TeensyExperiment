/***
 * Template sketch for teensy rig
 * 
 * Important constants at the top of sketch:
 * BAUD_RATE = baud rate to communicate computer via serial port. Typically 115200
 * SAMPLE_RATE = rate to print data to serial port (500 = 500 Hz or every 2 ms), accurate only to 1 ms
 * 
 * Pin channel definitions: what pins are hardware modules connected to?
 * 
 * Public variable definitions:
 * define variables used to control I/O devices.
 * digital outputs generally have at least three variables:
 *    boolean on, int start time, int duration
 *    depends on device, e.g., tone requires only int frequency and int duration
 * 
 * Setup: 
 * define "setup" function (must be named "setup"):
 *    start serial
 *    setup pins (as digital/analog, input/output, attach interrupts)
 *    if using interrupts, define interrupt functions outside setup
 *
 * Read & Write functions:
 * functions to read and write 16 bit integers for serial I/O
 * these generally should not be changed.
 * 
 * Loop: the loop function will run continuously after setup, where operations are performed
 * The loop function:
 * i) reads and reacts to commands (e.g. turns on external hardware like water valve)
 * ii) checks signals to see if anything should be turned off
 * iii) prints data (from sensors) to the serial port (e.g. whether a lick has occurred)
 * First, the loop function does nothing until receiving a "Start command"
 * Upon "Start" command, it will look for other commands and print sensor data until receiving a "Stop" command
 * 
 * Must implement the following commands:
 * A = Start
 * Z = Stop
 * Y = Reboot
 * 
 * Additional commands implemented here:
 * W = turn on water, parameters = duration
 * T = turn on tone, parameters = frequency, duration
 * 
 ***/

// constants
const long BAUD_RATE = 115200;
const int SAMPLE_RATE = 500;

// pins
const int water = 0;
const int speaker = 1;
const int lick = 2;

// public variables to control I/O devices
bool task_on = false;
int last_print = 0;
bool water_on = false;
int water_start = 0, water_dur = 0;
int tone_freq = 0, tone_dur = 0;
int lick_state = 0;

// interrupt functions
void lick_interrupt(){
  lick_state = !digitalRead(lick);
}

// setup
void setup() {

  Serial.begin(BAUD_RATE);

  pinMode(water, OUTPUT);
  pinMode(speaker, OUTPUT);
  pinMode(lick, INPUT);
  attachInterrupt(digitalPinToInterrupt(lick), lick_interrupt, CHANGE);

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

void send_line(){
  write16i(-32767);
  write16i(32767);
  Serial.flush();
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
      water_on = false;
  }

  if(task_on){
    if(curr_time >= last_print + 1000/SAMPLE_RATE){
      last_print = curr_time;
      write16i(lick_state);
      send_line();
    }
  }


}
