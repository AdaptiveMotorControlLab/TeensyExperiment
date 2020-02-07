"""
Teensy controller for experiments
    -inputs and outputs are defined in system_setup.json (created using system_setup.py)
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
import struct

class Teensy(object):

    def __init__(self, serial_port, baudrate, inputs, outputs):

        self.serial_port = serial_port
        self.baudrate = baudrate
        self.connect_serial()

        self.inputs = inputs
        self.n_inputs = len(self.inputs)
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
            if b'\r\n' in buffer:
                lines = buffer.split(b'\r\n')
                buffer = lines[-1]
                this_read = struct.unpack('h'*self.n_inputs, lines[-2])
                self.input_data.append(list((time.time(),)+this_read))

    # def read_on_thread(self):
    #     buffer = self.ser.read(self.ser.in_waiting)
    #     while self.reading:
    #         buffer = buffer + self.ser.read(self.ser.in_waiting)
    #         if b'\n' in buffer:
    #             #print(time.time()-self.start_read_time)
    #             lines = buffer.split(b'\n')
    #             last_received = lines[-2].decode()
    #             buffer = lines[-1]
    #             this_read = np.array(last_received.split(','), dtype=float)
    #             if len(this_read)==len(self.inputs):
    #                 self.input_data.append([time.time()]+this_read.tolist())

    def start_read_buffer(self):
        self.start_read_time = time.time()
        self.reading = True
        threading.Thread(target=self.read_on_thread, daemon=True).start()

    def read(self, index=-1, input=None):
        if abs(index) > len(self.input_data):
            return {}

        keys = ['time']+self.inputs
        vals = self.input_data[index]
        return_dict = {}
        for i in range(len(keys)):
            return_dict[keys[i]] = vals[i]

        if input is None:
            return return_dict
        else:
            return return_dict[input]

    def write(self, output, params=[]):
        if 'params' in self.outputs[output]:
            if len(params) != len(self.outputs[output]['params']):
                print("WARNING :: command = %s not sent; did not provide the correct number of parameters.\nParam needed = %d, param given = %d" % (output, len(self.outputs[output]['params']), len(params)))
                return

        self.output_data.append([time.time(), output] + params)
        command = self.outputs[output]['command'].encode()
        for i in range(len(params)):
            command += struct.pack('h', params[i])
        self.ser.write(command)
        self.ser.flush()

    def stop(self):
        self.reading = False

    def get_input_data(self, format='array'):
        return np.array(self.input_data)
        # elif format is 'frame':
        #     df = pandas.DataFrame(np.getfromtxt('teensy_temp.csv', delimiter=','))
        #     df.columns = ['time']+self.inputs
        #     return df

    def get_output_data(self):
        return self.output_data

    def reset(self):
        self.input_data = []
        self.output_data = []

    def close(self):
        self.stop()
        self.ser.close()
