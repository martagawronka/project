import numpy as np
import pandas as pd
import serial
from psychopy import core, event, gui, prefs, sound, visual

prefs.hardware["audioLib"] = ["PTB"]
prefs.hardware["audioLatencyMode"] = 4


class Logger:
    config = {"fpath": "logs/", "write_to_csv": True}
    log = []

    def __init__(self, pid) -> None:
        self.pid = pid

    def add_log(self, log_dict):
        log_dict["pid"] = self.pid
        log_dict["abs_time"] = core.getAbsTime()
        log_dict["time"] = core.getTime()
        self.log.append(log_dict)

    def save_log(self):
        df = pd.DataFrame(self.log)
        df.to_csv(f"{self.config['fpath']}p{self.pid}_log.csv")

    def save_demography(self, age, gender):
        df = pd.DataFrame(
            {
                "pid": self.pid,
                "age": age,
                "gender": gender,
                "abs_time": core.getAbsTime(),
            },
            index=[0],
        )
        df.to_csv(f"{self.config['fpath']}p{self.pid}_demo.csv")


class Paradigm:
    config = {
        "send_triggers": False,  # turn on/off sending triggers via serial port
        "soundpool_path": "soundpool_eeg/",
        "ioi": 0.6,  # inter-onset-interval in seconds
        "jitter": 0.,  # timing jitter
        "sounds_per_block": 40,  # how many sounds to play per block
        "deviant_probability": 0.2,  # probability of deviant
        "standards_at_start": 6,  # make sure this many standards are at the start of each block
        "standards_after_deviant": 1,  # make sure that at least this many standards are after each deviant
        "full_screen": True,  # should the app run full-screen
        "phase": 0.3,
    }

    # default random number generator
    rng = np.random.default_rng()

    # blocks to run
    blocks = list(range(7))
    current_block = None

    def fixate(self, side):
        self.flush()
        if side == "left":
            self.message_l.text = "+"
        elif side == "right":
            self.message_r.text = "+"

    def flush(self):
        self.message_l.text = ""
        self.message_r.text = ""

    def wait(self, seconds):
    
        """Wait an arbitrary number of seconds.

        Args:
            seconds (float): How many seconds to wait.
        """

        self.message.text = ""
        self.message_l.text = ""
        self.message_r.text = ""

        self.win.flip()
        
        core.wait(seconds)

    def quit_exp(self):
        self.win.close()
        core.quit()

    def show_splash_screen(self, message_text):
        self. wait(0.3)
        self.message.text = message_text
        self.win.flip()
        event.waitKeys(keyList=["space"])


    def play_sound_on_flip(self, sound_object):
        """
        This function plays a sound from a sound pool on the next flip. It takes a sound object as input and uses the `win.getFutureFlipTime()` function to determine the next flip time. The sound is then played using the `sound.play()` method.

        Parameters:
            sound (object): The sound object to play.

        Returns:
            None
        """
        next_flip = self.win.getFutureFlipTime(clock="ptb")
        sound_object.play(when=next_flip)

    def fixation_sequence(self, sequence_id):
        """ this function does select each part of a loop"""
        if sequence_id == 0:
            # This runs when sequence == 0
            self.message_l.text = ""
        elif sequence_id == 1:
            # This runs when sequence == 1
            self.message_l.text = "+"
        elif sequence_id == 2:
            # This runs when sequence == 2
            self.message_l.text = ""
        elif sequence_id == 3:
            # This runs when sequence == 3
            self.message_r.text = "+"
        elif sequence_id == 4:
            # This runs when sequence == 4
            self.message_l.text = ""

    def run_paradigm(self):
        """Runs the whole thing."""
        if self.config["send_triggers"]:
            self.port = serial.Serial("/dev/tty.usbserial-D30C1INU", 115200)

        # load sounds
        std = sound.Sound("soundpool/std.wav", hamming=False, stereo=True)
        dev = sound.Sound("soundpool/dev.wav", hamming=False, stereo=True)

        # show id dialog box
        dlg = {"pid": "", "gender": "", "age": ""}
        gui.DlgFromDict(dlg, title="Demography", show=True)
        pid = int(dlg["pid"])

        # create quit key:
        event.globalKeys.add(key="escape", func=self.quit_exp, name="shutdown")

        # create logger
        logger = Logger(pid)
        logger.save_demography(dlg["age"], dlg["gender"])

        # make visual elements
        self.win = visual.Window(
            [800, 600], color="black", fullscr=self.config["full_screen"]
        )
        self.message_l = visual.TextBox2(
            self.win,
            text="",
            pos=(-.15, 0),
            letterHeight=0.2,
            alignment="center",
            autoDraw=True,
        )
        self.message_r = visual.TextBox2(
            self.win,
            text="",
            pos=(.15, 0),
            letterHeight=0.2,
            alignment="center",
            autoDraw=True,
        )
        self.message = visual.TextBox2(
            self.win,
            text="",
            pos=(0, 0),
            letterHeight=0.2,
            alignment="center",
            autoDraw=True,
        )
        # load block data
        block_list = pd.read_csv(f"blocks/p{pid}.csv")

        self.show_splash_screen("Experiment ready to start, press space.")

        for b in self.blocks:
            for i, s in block_list[block_list.block == b].iterrows():
                # timing_jitter = self.rng.uniform(0, self.config["jitter"])
                timing_jitter = 0

                # if even sound, make fixation
                self.fixation_sequence(s['fixation'])

                # play sound
                if s['sound'] == "s":
                    self.play_sound_on_flip(std)
                elif s['sound'] == "d":
                    self.play_sound_on_flip(dev)

                self.win.flip()

                self.wait(self.config['ioi'])


# %%
pdigm = Paradigm()
pdigm.run_paradigm()
