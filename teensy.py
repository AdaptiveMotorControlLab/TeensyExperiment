"""
Teensy controller for experiments
    -inputs and outputs are defined in teensyIO.json (created using teensyIO.py)
    -consistently reads inputs over serial port at sampling rate defined by teensy
    -writes output over serial on command

GK 05/07/2019
"""

import os
import numpy as np
import serial
import time
import threading
import pandas

class Teensy(object):

    def __init__(self, serial_port, baudrate, inputs, outputs):

        self.serial_port = serial_port
        self.baudrate = baudrate
        self.connect_serial()

        self.inputs = inputs
        self.outputs = outputs
        self.input_data = []
        self.output_data = []

        self.start_read_buffer()

    def connect_serial(self):
        connected = False
        while not connected:
            try:
                self.ser = serial.Serial(self.serial_port, self.baudrate, timeout=0)
                connected = True
            except serial.SerialException:
                pass
        self.ser.reset_input_buffer()

    def read_on_thread(self):
        buffer = self.ser.read(self.ser.in_waiting)
        while self.reading:
            buffer = buffer + self.ser.read(self.ser.in_waiting)
            if b'\n' in buffer:
                lines = buffer.split(b'\n')
                last_received = lines[-2]
                buffer = lines[-1]
                try:
                    this_read = [ord(x) for x in last_received.decode()]
                    if len(this_read)==len(self.inputs):
                        self.input_data.append([time.time()]+this_read)
                except:
                    pass

    def start_read_buffer(self):
        self.reading = True
        threading.Thread(target=self.read_on_thread).start()

    def read(self, index=-1, input=None):
        keys = ('time',)+self.inputs
        vals = self.input_data[index]
        return_dict = {}
        for key, val in keys, vals:
            return_dict[key] = val

        if input is None:
            return return_dict
        else:
            return return_dict[input]

    def write(self, output, params=[]):

        if len(params) != len(self.outputs[output]['params']):
            print("WARNING :: did not provide the correct number of parameters for the command. No command was sent!")
        else:
            self.output_data.append([time.time(), output] + params)
            command = self.outputs[output]['command']
            for i in range(len(params)):
                command += chr(params[i])

            print("writing :: %s" % command)
            self.ser.write(command.encode())
            self.ser.flush()

    def stop(self):
        self.reading = False

    def get_input_data(self, format='array'):
        if format is 'array':
            return np.array(self.input_data)
        elif format is 'frame':
            df = pandas.DataFrame(self.input_data)
            df.columns = ['time']+self.inputs
            return df

    def get_output_data(self):
        return self.output_data

    def reset(self):
        self.input_data = []
        self.output_data = []

    def close(self):
        self.ser.close()
