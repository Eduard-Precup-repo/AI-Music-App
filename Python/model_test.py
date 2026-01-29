import os
from pathlib import Path

ffmpeg_dll_dir = Path(r"C:\tools\ffmpeg-7.1.1-full_build-shared\bin")
assert ffmpeg_dll_dir.exists(), ffmpeg_dll_dir
os.add_dll_directory(str(ffmpeg_dll_dir))

def load_model(and_return=False):
    from acestep.pipeline_ace_step import ACEStepPipeline

    model = ACEStepPipeline(dtype="bfloat16", cpu_offload=True, overlapped_decode=True)
    if and_return:
        return model
    
model=load_model(True)

format="wav"
duration=30
prompt="""
Power Ballad, Hard Rock, Acoustic Guitar, Electric Guitar, Drums, Bass, Keyboards, Synth, Strings, 68 bpm, Melancholy, Emotional, Dramatic, Nostalgic, Male Vocals, Orchestral Elements
"""
manual_seeds = None
lyrics = """
[verse]
Neon lights they flicker bright
City hums in dead of night
Rhythms pulse through concrete veins
Lost in echoes of refrains

[verse]
Bassline groovin' in my chest
Heartbeats match the city's zest
Electric whispers fill the air
Synthesized dreams everywhere

[chorus]
Turn it up and let it flow
Feel the fire let it grow
In this rhythm we belong
Hear the night sing out our song

[verse]
Guitar strings they start to weep
Wake the soul from silent sleep
Every note a story told
In this night we’re bold and gold

[bridge]
Voices blend in harmony
Lost in pure cacophony
Timeless echoes timeless cries
Soulful shouts beneath the skies

[verse]
Keyboard dances on the keys
Melodies on evening breeze
Catch the tune and hold it tight
In this moment we take flight
"""

output_path = f"C:\Licenta 2025-2026\Python\output_.{format}"
print("Generating music...")
model(
    audio_duration=duration,
    prompt=prompt,
    lyrics=lyrics,
    format=format,
    save_path=output_path,
    manual_seeds=manual_seeds,
    # for samples, see https://github.com/ace-step/ACE-Step/tree/6ae0852b1388de6dc0cca26b31a86d711f723cb3/examples/
    # note that the parameters below are fixed in all of the samples in the default folder
    infer_step=60,
    guidance_scale=15,
    scheduler_type="euler",
    cfg_type="apg",
    omega_scale=10,
    guidance_interval=0.5,
    guidance_interval_decay=0,
    min_guidance_scale=3,
    use_erg_tag=True,
    use_erg_lyric=True,
    use_erg_diffusion=True,
)
#return Path(output_path).read_bytes()