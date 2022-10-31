import sys
from tkinter import Label, Entry, StringVar, Button, Toplevel, messagebox
from tkinter.ttk import Combobox

class Rig(object):
    def __init__(self):
        self.rig = None
        self.rig_label = None
        self.rig_entry = None
        self.this_rig = None
        self.this_port = None
        self.this_baud = None
        self.this_inputs = None


#########################################

def __add_teensy_output(new_rig_gui):
    Label(new_rig_gui, text="Name: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
    new_rig_gui.output_names.append(StringVar(new_rig_gui))
    Entry(new_rig_gui, textvariable=new_rig_gui.output_names[-1]).grid(sticky="nsew", row=new_rig_gui.cur_row,
                                                                       column=1)
    new_rig_gui.cur_row += 1

    Label(new_rig_gui, text="Command: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
    new_rig_gui.output_commands.append(StringVar(new_rig_gui))
    Entry(new_rig_gui, textvariable=new_rig_gui.output_commands[-1]).grid(sticky="nsew",
                                                                          row=new_rig_gui.cur_row, column=1)
    new_rig_gui.cur_row += 1

    Label(new_rig_gui, text="Parameters: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
    new_rig_gui.output_params.append(StringVar(new_rig_gui))
    Entry(new_rig_gui, textvariable=new_rig_gui.output_params[-1]).grid(sticky="nsew", row=new_rig_gui.cur_row,
                                                                        column=1)
    new_rig_gui.cur_row += 1

    Label(new_rig_gui, text="").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
    new_rig_gui.cur_row += 1


def __add_teensy_config(new_rig_gui, setup_info, rig, window):
    output_dict = {'start': {'command': 'A'},
                   'stop': {'command': 'Z'},
                   'reboot': {'command': 'Y'}}

    for i in range(len(new_rig_gui.output_names)):
        output_dict[new_rig_gui.output_names[i].get()] = {}
        output_dict[new_rig_gui.output_names[i].get()]['command'] = new_rig_gui.output_commands[i].get()
        if new_rig_gui.output_params[i].get():
            output_dict[new_rig_gui.output_names[i].get()]['params'] = new_rig_gui.output_params[i].get().split(
                ',')

    setup_info.setup['rigs'][rig.this_rig.get()] = {'port': rig.this_port.get(),
                                         'baudrate': rig.this_baud.get(),
                                         'inputs': rig.this_inputs.get().split(','),
                                         'outputs': output_dict}
    rig.rig_entry['values'] = tuple(setup_info.setup['rigs'].keys()) + ('Add New Rig',)
    rig.rig.set(rig.this_rig.get())

    if messagebox.askyesno("Save New Rig?", "Would you like to save the new rig to the configuration file?",
                           parent=window):
        setup_info.setup.save_setup()
    new_rig_gui.destroy()


def _add_new_rig(window, setup_spec, rig):
    new_rig_gui = Toplevel(window)
    new_rig_gui.title("Add New Rig")

    # get serial ports with Arduino or Teensy
    from serial.tools.list_ports import comports
    ports = []
    look_for = ['USB Serial Device', 'Teensy', 'Arduino']
    for p in comports():
        if any([l in p.description for l in look_for]):
            ports.append(p[0])
    if sys.platform in ["linux"]:
        for p in comports():
            ports.append(p[0])

    new_rig_gui.cur_row = 0

    Label(new_rig_gui, text="Rig Name: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
    this_rig = StringVar(new_rig_gui)
    Entry(new_rig_gui, textvariable=this_rig).grid(sticky="nsew", row=new_rig_gui.cur_row, column=1)
    new_rig_gui.cur_row += 1

    Label(new_rig_gui, text="Port: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
    this_port = StringVar(new_rig_gui)
    port_entry = Combobox(new_rig_gui, textvariable=this_port)
    port_entry['values'] = tuple(ports)
    port_entry.grid(sticky="nsew", row=new_rig_gui.cur_row, column=1)
    new_rig_gui.cur_row += 1

    Label(new_rig_gui, text="Baud Rate: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
    this_baud = StringVar(new_rig_gui, value="115200")
    baud_entry = Combobox(new_rig_gui, textvariable=this_baud)
    baud_entry['values'] = ('9600', '14400', '19200', '28800', '38400', '57600', '115200')
    baud_entry.grid(sticky="nsew", row=new_rig_gui.cur_row, column=1)
    new_rig_gui.cur_row += 1

    Label(new_rig_gui, text="Inputs: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
    this_inputs = StringVar(new_rig_gui)
    Entry(new_rig_gui, textvariable=this_inputs).grid(sticky="nsew", row=new_rig_gui.cur_row, column=1)
    new_rig_gui.cur_row += 1

    Label(new_rig_gui, text="").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
    new_rig_gui.cur_row += 1

    new_rig_gui.output_names = []
    new_rig_gui.output_commands = []
    new_rig_gui.output_params = []
    Label(new_rig_gui, text="Outputs: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
    Button(new_rig_gui, text="Add Output",
           command=lambda: __add_teensy_output(new_rig_gui)).grid(sticky="nsew", row=new_rig_gui.cur_row, column=1)
    new_rig_gui.cur_row += 1

    Label(new_rig_gui, text="").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
    new_rig_gui.cur_row += 1

    Button(new_rig_gui, text="Submit", command=lambda: __add_teensy_config(new_rig_gui, setup_spec, rig, window)).grid(
        sticky="nsew", row=100,
        column=1)
    Button(new_rig_gui, text="Cancel", command=new_rig_gui.destroy).grid(sticky="nsew", row=101, column=1)
