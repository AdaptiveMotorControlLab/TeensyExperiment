'''
Gui Task to manually deliver water.
Can be used to prime (or clean) water line.

GK 05/24/19
'''

from teensyexp import GuiTask
from tkinter import Tk, Toplevel, Label, Entry, Button, Radiobutton, IntVar, BooleanVar, StringVar
import time
import threading


class ManualWater(GuiTask):


    def __init__(self, teensy):
        super().__init__(teensy)
        self.keep_going = True


    def deliver_water(self):
        self.teensy.write('water', [self.current_reward])


    def start_water_loop(self):
        if not self.continuous_water:
            self.continuous_water = True
            threading.Thread(target=self.deliver_water_loop, daemon=True).start()


    def deliver_water_loop(self):

        if self.current_rate > 0:
            wait_time = 1/self.current_rate-self.current_reward/1000
            wait_time = max(wait_time, self.current_reward/1000 + 0.1)
        else:
            wait_time = 100

        last_water = time.time()

        while self.continuous_water:
            if time.time()-last_water > wait_time:
                self.deliver_water()
                last_water = time.time()

            get_wait_time = False
            while not get_wait_time:
                try:
                    if self.current_rate > 0:
                        wait_time = 1/self.current_rate-self.current_reward/1000
                        wait_time = max(wait_time, self.current_reward/1000 + 0.1)
                    else:
                        wait_time = 100
                    get_wait_time = True
                except:
                    pass


    def close(self):
        self.keep_going = False


    def change_rate(self):
        self.current_rate = float(self.rate.get())


    def change_reward(self):
        self.current_reward = int(self.reward.get())


    def create_gui(self, parent):

        window = Toplevel(parent)
        window.title("Manual Water Delivery")
        cur_row = 0

        Label(window, text="Pump Time (ms): ").grid(row=cur_row, column=0)
        self.reward = IntVar(window, value=250)
        self.current_reward = self.reward.get()
        self.reward.trace_add("write", self.change_reward)
        Entry(window, textvariable=self.reward).grid(row=cur_row, column=1)
        cur_row += 1

        Label(window, text="Continuous Rate (Hz): ").grid(row=cur_row, column=0)
        self.rate = StringVar(window, value="2")
        self.current_rate = float(self.rate.get())
        self.rate.trace_add("write", self.change_rate)
        Entry(window, textvariable=self.rate).grid(row=cur_row, column=1)
        cur_row += 1

        Button(window, text="Deliver One Pulse", command=self.deliver_water).grid(row=cur_row, column=0, rowspan=2)
        self.continuous = BooleanVar(window, value=False)
        self.continuous_water = False
        Radiobutton(window, text="Continuous On", indicatoron=0, variable=self.continuous, value=True, command=self.start_water_loop).grid(sticky="nsew", row=cur_row, column=1)
        Radiobutton(window, text="Continuous Off", indicatoron=0, variable=self.continuous, value=False, command=lambda: setattr(self, 'continuous_water', False)).grid(sticky="nsew", row=cur_row+1, column=1)
        cur_row += 2

        Button(window, text="Close", command=self.stop).grid(row=cur_row, column=0, columnspan=2)

        return window


    def loop(self):
        return self.keep_going, {}


    def stop(self):
        self.continuous_water = False
        self.keep_going = False
        super().stop()
