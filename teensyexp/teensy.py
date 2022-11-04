"""
Teensy controller for experiments
    -inputs and outputs are defined in system_setup.json (created using system_setup.py)
    -consistently reads inputs over serial port at sampling rate defined by teensy
    -writes output over serial on command

GK 05/07/2019
"""

import os
from tkinter import messagebox

import numpy as np
# import serial
import time
import threading
import struct

import serial, sys
sys.path.append("/home/mariiapopova/Downloads/Mouse_track/Mouse_track/TeensyExperiment")
from teensyexp.rig import _add_new_rig

# from teensy_agent import Agent
import logging
logging.basicConfig(filename='example.log', encoding='utf-8', level=logging.DEBUG)

class Teensy(object):
    """
       A class represents the Teensy object
       ...
       Attributes
       ----------
       connected : bool
            a state of teensy
       ser : serial object
            communication protocol object
       reading : bool
       start_read_time : int
       serial_port :
            port id
       baudrate :
       end_bytes :
            delimiter in Teensy messages
       inputs :
       n_inputs :
       outputs :
       input_data :
            communication buffer for input (for task)
       output_data :
            communication buffer for output (from task)
       Methods
       -------
        connect_teensy(window, setup, rig)
        disconnect_teensy(rig)
        connect_serial
        read_on_thread
        start_read_buffer
        read ?
        write ?
        stop
        get_input_data
        get_output_data
        reset
        close
       """
    def __init__(self):
        """
        class constructor creates empty teensy object by default
        """
        self.connected = False
        self.ser = None
        self.reading = None
        self.start_read_time = None
        self.serial_port = None
        self.baudrate = None
        self.end_bytes = struct.pack('hh', -32767, 32767)
        self.inputs = None
        self.n_inputs = None
        self.outputs = None
        self.input_data = []
        self.output_data = []
        logging.info("Teensy empty object is created")

    def connect_teensy(self, window, setup, rig):  # call via gui
        """
        initialises class attributes (TODO? change to constructor)

        Parameters
        ----------
        window : window object ref
            gui window object for output
        setup : setup object ref
            info from config file
        rig : rig object ref
            rig output from gui
        """
        if rig.rig.get() == 'Add New Rig':
            _add_new_rig(window, setup, rig)
            return

        if self.connected:
            if messagebox.askyesno(
                    "Already Connected!", "Already connected to: " + rig.rig_label['text'] + "."
                    "\nWould you like to close this connection and connect to: " + rig.get() + "?",
                    parent=window):
                self.disconnect_teensy(rig.rig_label)
            else:
                return

        teensy_info = setup.setup['rigs'][rig.rig.get()]
        # teensy = Teensy(teensy_info['port'], teensy_info['baudrate'], teensy_info['inputs'],
        #                teensy_info['outputs'])

        self.serial_port = teensy_info['port']
        self.baudrate = teensy_info['baudrate']
        self.inputs = teensy_info['inputs']
        self.n_inputs = len(self.inputs)
        self.outputs = teensy_info['outputs']

        rig.rig_label['text'] = rig.rig.get()
        self.connect_serial()
        self.connected = True
        if self.inputs:
            self.start_read_buffer()

    def disconnect_teensy(self, rig):
        """
        logically disconnect teensy from task(TODO? change to class destructor)

        Parameters
        ----------
        rig : rig object ref
            rig link with gui
        """
        if self.connected:
            self.close()
            self.connected = False
            rig.rig_label['text'] = "Not Connected"

    def connect_serial(self):
        """
        creates serial communication channel
        clean up buffers
        Raises
        ------
        serial.SerialException
            TODO
        """
        connected = False
        while not connected:
            try:
                self.ser = serial.Serial(self.serial_port, self.baudrate, timeout=0)
                connected = True
            except serial.SerialException:
                pass
        self.ser.reset_input_buffer()

    def read_on_thread(self):
        """
        thread worker : constant reading from input buffer
        decodes bytes input in app format
        """
        buffer = "" #self.ser.read()#self.ser.in_waiting)
        delta = 1
        logging.info("hello start thread")
        while self.reading:
            if self.ser.inWaiting() > delta:
                logging.info("read thread")
                buffer = buffer + self.ser.read()#(self.ser.in_waiting)
                if self.end_bytes in buffer:
                    lines = buffer.split(self.end_bytes)
                    buffer = lines[-1]
                    this_read = struct.unpack('h' * self.n_inputs, lines[-2])
                    self.input_data.append(list((time.time(),) + this_read))

    def start_read_buffer(self):
        """
        launch daemon thread Reader
        """
        self.start_read_time = time.time()
        self.reading = True
        threading.Thread(target=self.read_on_thread, daemon=True).start()

    def read(self, index=-1, input=None):
        """
        (getter)
        helps to external reader (Task) read from teensy's input buffer
        """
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
        """
        (setter)
        helps to external writer (Task) write to rhe teensy's output buffer
        """
        if type(params) is not list:
            params = [params]

        if 'params' in self.outputs[output]:
            if len(params) != len(self.outputs[output]['params']):
                print("WARNING :: command = %s not sent; did not provide the correct number of parameters.\n"
                      "Param needed = %d, param given = %d" % (
                          output, len(self.outputs[output]['params']), len(params)))
                return

        self.output_data.append([time.time(), output] + params)
        command = self.outputs[output]['command'].encode()
        for i in range(len(params)):
            command += struct.pack('h', params[i])
        self.ser.write(command)
        self.ser.flush()

    def stop(self):
        """
        (switch state)
        stop reading TODO thread correct end
        """
        self.reading = False

    def get_input_data(self, format='array'):
        return np.array(self.input_data)    #clean? block?

    def get_output_data(self):
        return self.output_data

    def reset(self):
        self.input_data = []
        self.output_data = []

    def close(self):
        self.stop()
        self.ser.close()
