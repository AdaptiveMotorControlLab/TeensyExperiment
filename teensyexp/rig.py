import sys
from tkinter import Label, Entry, StringVar, Button, Toplevel, messagebox
from tkinter.ttk import Combobox

from Mouse_track.TeensyExperiment.teensyexp import Teensy


def connect_teensy(rig, teensy, window, rig_label, setup, rig_entry, save_setup): # call via gui
    if rig.get() == 'Add New Rig':
        _add_new_rig(window, setup, rig, rig_entry, save_setup)
        return

    if teensy:
        if messagebox.askyesno("Already Connected!", "Already connected to: " + rig_label[
            'text'] + ".\nWould you like to close this connection and connect to: " + rig.get() + "?",
                               parent=window):
            disconnect_teensy()
        else:
            return

    teensy_info = setup['rigs'][rig.get()]
    teensy = Teensy(teensy_info['port'], teensy_info['baudrate'], teensy_info['inputs'],
                    teensy_info['outputs'])

    rig_label['text'] = rig.get()


def disconnect_teensy(teensy, rig_label):
    if teensy:
        teensy.close()
        teensy = None
        rig_label['text'] = "Not Connected"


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


def __add_teensy_config(new_rig_gui, setup, rig, rig_entry, save_setup, window,
                        this_rig, this_port, this_baud, this_inputs):
    output_dict = {'start': {'command': 'A'},
                   'stop': {'command': 'Z'},
                   'reboot': {'command': 'Y'}}

    for i in range(len(new_rig_gui.output_names)):
        output_dict[new_rig_gui.output_names[i].get()] = {}
        output_dict[new_rig_gui.output_names[i].get()]['command'] = new_rig_gui.output_commands[i].get()
        if new_rig_gui.output_params[i].get():
            output_dict[new_rig_gui.output_names[i].get()]['params'] = new_rig_gui.output_params[i].get().split(
                ',')

    setup['rigs'][this_rig.get()] = {'port': this_port.get(),
                                     'baudrate': this_baud.get(),
                                     'inputs': this_inputs.get().split(','),
                                     'outputs': output_dict}
    rig_entry['values'] = tuple(setup['rigs'].keys()) + ('Add New Rig',)
    rig.set(this_rig.get())

    if messagebox.askyesno("Save New Rig?", "Would you like to save the new rig to the configuration file?",
                           parent=window):
        save_setup()
    new_rig_gui.destroy()


def _add_new_rig(window, setup, rig, rig_entry, save_setup):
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

    Button(new_rig_gui, text="Submit", command=lambda: __add_teensy_config(new_rig_gui, setup,
                                                                           rig, rig_entry, save_setup, window,
                                                                           this_rig, this_port, this_baud,
                                                                           this_inputs)).grid(sticky="nsew", row=100,
                                                                                              column=1)
    Button(new_rig_gui, text="Cancel", command=new_rig_gui.destroy).grid(sticky="nsew", row=101, column=1)
