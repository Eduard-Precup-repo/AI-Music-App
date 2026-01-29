import os
import gc
import torch
import time
from langchain_core.tools import tool
from app.core.config import settings

@tool
def generate_music_ace_step(tags: str, lyrics: str):
    """
    Triggers the ACE-Step music generation engine. Call this ONLY after the user 
    has approved the vibe, genre, and lyrics.
    
    Args:
        tags: A comma-separated string of descriptive musical attributes. 
             Must include: Genre, Instruments, BPM, Mood, and Vocal type.
             Example: "Hard Rock, Electric Guitar, 120 bpm, Energetic, Male Vocals"
        lyrics: The song text formatted with structural tags. 
               Must follow this structure:
               [verse]
               <lyrics>
               [chorus]
               <lyrics>
    """
    print(f"\n[SYSTEM] Sending data to ACE-Step Model...")
    print(f"[SYSTEM] Tags:\n{tags}")
    print(f"[SYSTEM] Lyrics Preview:\n{lyrics}...\n")

    os.add_dll_directory(settings.FFMPEG_DIR)

    try:
        from acestep.pipeline_ace_step import ACEStepPipeline
        
        print(f"[SYSTEM] Loading weights into memory")
        model = ACEStepPipeline(
            dtype="bfloat16", 
            cpu_offload=True, 
            overlapped_decode=True
        )

        filename = f"music_{int(time.time())}.wav"
        output_path = os.path.join(settings.OUTPUT_DIR, filename)

        print(f"[SYSTEM] Model loaded. Processing audio inference...")
        
        model(
            audio_duration=30,
            prompt=tags,
            lyrics=lyrics,
            format="wav",
            save_path=output_path,
            infer_step=60,
            guidance_scale=15,
            scheduler_type="euler",
            cfg_type="apg",
            omega_scale=10,
            use_erg_tag=True,
            use_erg_lyric=True,
            use_erg_diffusion=True,
        )

        return f"SUCCESS: Music generated! URL: http://localhost:8000/static/music/{filename}"

    except Exception as e:
        print(f"[ERROR] Music Gen Failed: {str(e)}")
        return f"ERROR: The music generation failed due to: {str(e)}"

    finally:
        if 'model' in locals():
            del model
        
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()
        gc.collect()
        print("[SYSTEM] Model unloaded and memory cleared.")