"""
Teensy fake Agent for experiments

GK & SH 11/12/2020

Note(mary) 11/07/2022: currently not used
"""

import os
import numpy as np
import serial
import time
import threading
import struct
from .teensy import Teensy

class Agent(Teensy):


    def __init__(self):
        pass
        #self.serial_port = serial_port
        #self.baudrate = baudrate
        #self.end_bytes = struct.pack('hh', -32767, 32767)
        #self.connect_serial()

        #self.inputs = inputs
        #self.n_inputs = len(self.inputs)
        #self.outputs = outputs
        #self.input_data = []
        #self.output_data = []

        #self.start_read_buffer()


    def connect_serial(self):
        pass
        #connected = False
       # while not connected:
        #    try:
         #       self.ser = serial.Serial(self.serial_port, self.baudrate, timeout=0)
          #      connected = True
           # except serial.SerialException:
            #    pass
        #self.ser.reset_input_buffer()


    def read_on_thread(self):
        pass
        #buffer = self.ser.read(self.ser.in_waiting)
        #while self.reading:
         #   buffer = buffer + self.ser.read(self.ser.in_waiting)
          #  if self.end_bytes in buffer:
           #     lines = buffer.split(self.end_bytes)
            #    buffer = lines[-1]
             #   this_read = struct.unpack('h'*self.n_inputs, lines[-2])
              #  self.input_data.append(list((time.time(),)+this_read))


    def start_read_buffer(self):
        pass
        #self.start_read_time = time.time()
        #self.reading = True
        #threading.Thread(target=self.read_on_thread, daemon=True).start()


    def read(self, index=-1, input=None):
        pass
       # if abs(index) > len(self.input_data):
        #    if input is None:
         #       return {}
          #  else:
           #     return -1

       # keys = ['time']+self.inputs
        #vals = self.input_data[index]
        #return_dict = {}
        #for i in range(len(keys)):
        #    return_dict[keys[i]] = vals[i]

        #if input is None:
        #    return return_dict
        #else:
        #    return return_dict[input]


    def write(self, output, params=[]):
        pass
        #if type(params) is not list:
         #   params = [params]

        #if 'params' in self.outputs[output]:
        #    if len(params) != len(self.outputs[output]['params']):
         #       print("WARNING :: command = %s not sent; did not provide the correct number of parameters.\nParam needed = %d, param given = %d" % (output, len(self.outputs[output]['params']), len(params)))
          ##      return

        #self.output_data.append([time.time(), output] + params)
        #command = self.outputs[output]['command'].encode()
        #for i in range(len(params)):
        #    command += struct.pack('h', params[i])
        #self.ser.write(command)
        #self.ser.flush()


    def stop(self):
        pass
        #self.reading = False


    def get_input_data(self, format='array'):
        pass
        #return np.array(self.input_data)


    def get_output_data(self):
        pass
        #return self.output_data


    def reset(self):
        pass
        #self.input_data = []
        #self.output_data = []


    def close(self):
        pass
        #self.stop()
        #self.ser.close()
