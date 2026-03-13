import numpy as np
import pandas as pd

rng = np.random.default_rng()


def calculate_triggers(srs):
    # if standard:
    if srs['sound'] == 's':
        trig = 10
    elif srs['sound'] == 'd':
        trig = 20

    # add fixation sequence
    trig += srs['fixation']

    return trig


def make_oddball_block(sounds_per_block, block_id):
    fix_prob = .75
    dev_prob = .2
    standards_at_start = 6
    standards_after_deviant = 1
    sounds = ["s"] * standards_at_start
    fixations = [0] * standards_at_start
    i, j = standards_at_start, standards_at_start

    # make sounds
    while i < sounds_per_block:
        if rng.random() < dev_prob:  # if deviant
            sounds.append("d")
            i += 1
            for _ in range(standards_after_deviant):
                sounds.append("s")
                i += 1
        else:
            sounds.append("s")
            i += 1

    # make saccade sequences
    while j < sounds_per_block:
        if rng.random() < fix_prob:
            fixations += [1, 2, 3, 4, 0]
            j += 5
        else:
            fixations += [0]
            j += 1

    # pull everything into pandas df
    df = pd.DataFrame({
        'block': block_id,
        'sound': sounds[:sounds_per_block],
        'fixation': fixations[:sounds_per_block]
    })
    df['trigger'] = df.apply(calculate_triggers, axis=1)

    return df


def gather_blocks(pid, no_of_blocks, sounds_per_block):
    df_list = [make_oddball_block(sounds_per_block, b) for b in range(no_of_blocks)]
    df_out = pd.concat(df_list, ignore_index=True)
    df_out['pid'] = pid
    return df_out


def simulate(how_many=1000):
    """Simulate the number of deviants for all conditions and many blocks."""
    df, ds = [], []
    for h in range(how_many):
        block = gather_blocks(h, 7, 500)

        # deviant at fixation
        dev_at_fixation = block[(block.sound == 'd') & (block.fixation == 2)].shape[0]
        dev_at_saccade = block[(block.sound == 'd') & (block.fixation == 3)].shape[0]
        df.append(dev_at_fixation)
        ds.append(dev_at_saccade)

    res = pd.DataFrame({
        'dev_fixation': df,
        'dev_saccade': ds
    })
    return res.dev_fixation.mean(), res.dev_saccade.mean()

def main():
    """Do all the work."""
    for p in range(30):
        df = gather_blocks(p, 7, 500)
        df.to_csv(f'blocks/p{p}.csv')

if __name__ == "__main__":
    main()