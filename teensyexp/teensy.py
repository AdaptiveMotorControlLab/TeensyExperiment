"""
Teensy controller for experiments
    -inputs and outputs are defined in system_setup.json (created using system_setup.py)
    -consistently reads inputs over serial port at sampling rate defined by teensy
    -writes output over serial on command

GK 05/07/2019
"""
import logging
import os
import numpy as np
import serial
import time
import threading
import struct

import logging

logging.basicConfig(filename='teensy_fun.log', level=logging.DEBUG)


class Teensy(object):

    def __init__(self, serial_port, baudrate, inputs, outputs):

        self.serial_port = serial_port
        self.baudrate = baudrate
        self.end_bytes = struct.pack('hh', -32767, 32767)
        self.connect_serial()

        self.inputs = inputs
        self.n_inputs = len(self.inputs)
        self.outputs = outputs
        self.input_data = []
        self.output_data = []
        if len(self.inputs) != 0:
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
        buffer = bytes()
        delta = 0
        while self.reading:
            if self.ser.inWaiting() > delta:
                buffer = buffer + self.ser.read()
                # logging.info("buffer" + str(buffer))
                if self.end_bytes in buffer:
                    lines = buffer.split(self.end_bytes)
                    buffer = lines[-1]
                    this_read = struct.unpack('h' * self.n_inputs, lines[-2])
                    self.input_data.append(list((time.time(),) + this_read))

    # bottleneck
    def read_on_thread_old(self):
        buffer = self.ser.read(self.ser.in_waiting)
        while self.reading:
            buffer = buffer + self.ser.read(self.ser.in_waiting)
            if self.end_bytes in buffer:
                lines = buffer.split(self.end_bytes)
                buffer = lines[-1]
                this_read = struct.unpack('h' * self.n_inputs, lines[-2])
                self.input_data.append(list((time.time(),) + this_read))

    def start_read_buffer(self):
        self.start_read_time = time.time()
        self.reading = True
        threading.Thread(target=self.read_on_thread, daemon=True).start()

    def read(self, index=-1, input=None):
        if abs(index) > len(self.input_data):
            if input is None:
                return {}
            else:
                return -1

        keys = ['time'] + self.inputs
        vals = self.input_data[index]
        return_dict = {}
        for i in range(len(keys)):
            return_dict[keys[i]] = vals[i]

        if input is None:
            return return_dict
        else:
            return return_dict[input]

    def write(self, output, params=[]):

        if type(params) is not list:
            params = [params]

        if 'params' in self.outputs[output]:
            if len(params) != len(self.outputs[output]['params']):
                print(
                    "WARNING :: command = %s not sent; did not provide the correct number of parameters.\nParam needed = %d, param given = %d" % (
                        output, len(self.outputs[output]['params']), len(params)))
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

    def get_output_data(self):
        return self.output_data

    def reset(self):
        self.input_data = []
        self.output_data = []

    def close(self):
        self.stop()
        self.ser.close()
