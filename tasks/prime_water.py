'''
Task to prime (or clean) water line

GK 05/24/19
'''

from .task import Task
from tkinter import Tk, Label, Entry, Button, END, StringVar
import time
import threading

class PrimeWater(Task):

    def __init__(self, teensy, reward=250):
        super().__init__(teensy)
        self.continuous = False
        self.reward = reward
        self.delay=250

    def deliver_water(self):
        self.teensy.write('water', [self.reward])

    def deliver_water_loop(self):
        while self.continuous:
            self.deliver_water()
            time.sleep(2*self.reward/1000)

    def deliver_water_continuous(self):
        self.continuous = True
        threading.Thread(target=self.deliver_water_loop).start()

    def stop_continuous(self):
        self.continuous = False

    def water_gui(self):
        window = Tk()
        Button(window, text="Deliver Water", command=self.deliver_water).pack()
        Button(window, text="Deliver Water Continuously", command=self.deliver_water_continuous).pack()
        Button(window, text="Stop Continuous", command=self.stop_continuous).pack()
        Button(window, text="Close", command=window.quit).pack()
        window.mainloop()
        window.destroy()

    def loop(self):
        self.water_gui()
        return False, {}
