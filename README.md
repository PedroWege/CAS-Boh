# A fork of X8J's Content-Aware-Scale python script i've made for me and whoever needs it.
https://github.com/X8J/Content-Aware-Scale
--------------------------------------------------------------------------------------------------
# BUT WHAT DOES CAS_BOH DO?
    - It applies the Content Aware Scale effect via Seam Carving Algorythm to a video in a relatively time efficient manner, and mostly for meme purposes.
--------------------------------------------------------------------------------------------------
# Installation and use:

- Windows
Install Python (Tested on Python 3.15.3) allow python to be added to PATH
- Install the required libraries:
    Clone this repo or download cas_boh.py and requirements.txt. Open CMD, go to the folder you put those and run:
    To install the required libraries:
.
    pip install -r requirements.txt
    
- Run the program. Exemple uses:
.
    python cas_boh.py opening.mp4 output.mp4 --sy=0.5 --sx=0.5 --audio-vib

- This above code gonna take opening.mp4 and apply content aware scale reducing the size to 50% vertical and horizontal with audio vibrato and output output.mp4 with these effects applied.

- Linux
    python is usually installed by default since many packages use it, i would ask of you to search how to install python on your distro, if not.
- Install the required libraries.
    You will probably need to install a python virtual environment so these libraries dont cause problems to existing packages you have, but it's quite an easy process.
    Run the following:

python -m venv {path to the virtual environment}

- In my case, i did the following:
.
    python -m venv /home/{USER}/venv/

- This is going to install a python copy with its assets inside the venv folder. To run python from venv, python and pip is inside venv/bin/
- Finally installing the required libraries:
    Clone this repo or download cas_boh.py and requirements.txt. Open the reminal, go to the folder where you downloaded those and run:
.
    /venv/bin/pip install -r requirements.txt

- Run the program:
    Exemple uses:
.
    /venv/bin/python cas_boh.py opening.mp4 output.mp4 --sy=0.5 --sx=0.5 --audio-vib
    
- This above code gonna take opening.mp4 and apply content aware scale reducing the size to 50% vertical and horizontal with audio vibrato and output output.mp4 with these effects applied.
--------------------------------------------------------------------------------------------------
- The example Output 2.1.mp4 used the following command:
.
    /home/{user}/venv/bin/python cas_boh.py opening.mp4 output.mp4 --sy=0.5 --sx=0.5 --video-vib-x --video-vib-x-fr=3 --video-vib-y --video-vib-y-st=50 --audio-vib --audio-vib-fr=4
--------------------------------------------------------------------------------------------------
# HELP

    positional arguments:
        input_video           Caminho do vídeo de entrada
        output_video          Caminho do vídeo de saída (MP4)

    options:
        -h, --help            show this help message and exit
        --sx SX               Fator de escala horizontal (padrão: 1.0)
        --sy SY               Fator de escala vertical (padrão: 1.0)
        --workers WORKERS     Número de processos (padrão: núcleos disponíveis - 1)
        --batch BATCH         Frames por lote (padrão: 2 x workers)
        --no-audio            Não copiar o áudio do vídeo original
        --audio-codec {aac,copy}
                                AAC para compatibilidade ou copy para evitar recodificar o áudio
        --video-vib-x         Ativa o vibrato visual no eixo X (horizontal)
        --video-vib-x-st VIDEO_VIB_X_ST
                                Intensidade do vibrato visual X em porcentagem (padrão: 20%)
        --video-vib-x-fr VIDEO_VIB_X_FR
                                Frequência do vibrato visual X em Hz (padrão: 0.5)
        --video-vib-y         Ativa o vibrato visual no eixo Y (vertical)
        --video-vib-y-st VIDEO_VIB_Y_ST
                                Intensidade do vibrato visual Y em porcentagem (padrão: 20%)
        --video-vib-y-fr VIDEO_VIB_Y_FR
                                Frequência do vibrato visual Y em Hz (padrão: 0.5)
        --audio-vib           Ativa o vibrato no áudio original
        --audio-vib-fr AUDIO_VIB_FR
                                Frequência do vibrato no áudio em Hz (padrão: 3)
        --audio-vib-depth AUDIO_VIB_DEPTH
                                Profundidade do vibrato no áudio, de 0 a 1 (padrão: 1)
--------------------------------------------------------------------------------------------------
# CHANGELOG:
cas_boh 2.1:
- introduces vertical vibrato, as before it was only for the horizontal axis, X.

cas_boh 2.0 released! The Sound Update 🎧:
- Sound is now included on the output file as a default via AAC codec on FFMPEG, passthrough is optional but it disables the next big inclusion. --no-audio for no sound, but, why though? --audio-codec (aac,copy) defaults to aac
- Vibrato effect added as an option not only to sound but to video too. --audio-vib, --video-vib-x and --video-vib-y respectivelly to add these effects. (audio vibrato disabled when --audio-codec=copy)
- Lots of optimizations that to be fair dont make a lot of difference to time, but it does save memory and now i can say it's working optimally, as best as CPU encoding can do, at least.
    - Tasks are now working asyncronously, so as soon as a batch of frames is done by the thread, it picks up another batch without waiting for the other threads to finish. Before each thread got a single frame and they only started another one after all others finished, also it took much more memory due to unneded redundancies where it loaded the same frame more than once and other stuff, honestly it doesnt make much difference timewise since the system scheduler already do an amazing job allocating power to working threads, but it was inefficient and again, took unneeded memory.
    - The first frame was being processes twice needlessly, not it's worked on only once for both needs, picking up the output resolution, then moving this frame to the beginning.
    - As a default it uses as many cpu threads you have minus one, so it saturates your cpu but still have wiggle room to use your pc without too much slowdown. You can pick that with --workers(threads to use) --batch(amount                of frames per thread) -- This doesnt save a lot of time but it does save a lot of memory due to the reduced batch size, so use it with care.
    - Frame sync. Before, i was getting only an INT from the frame rate of the video, we're getting the exact framerate, ex: 29 can now be 29,97 if needed. Specially important now that we have sound. Before it would desync     
    very fast.
    Overall better error treatment with messages and more info.

OLD STUFF:
Changes in 1.0:
- Added progress bar via tqdm
- Changed working threads from 32 to as many CPU threads as the user's PC has.
- Cleaned some text so it works in a cleaner way.

To do:
+ Add audio and possibly worble it via FFMPEG. (Implemented in 2.0)
+ Check viability of GPU processing via OpenCL

--------------------------------------------------------------------------------------------------
# Original Description:
# Content Aware Scale
A alternative to using a photoshop script to do content aware scale using python seam carving.

Before & After
![alt text](https://github.com/X8J/py-content-aware-scale/blob/main/before%20and%20after.png?raw=true)

# What is content aware scale?
"Content Aware Scaling was first introduced in Photoshop CS4 and is used to resize an image while preserving the proportions of important image elements. Normal scaling affects all pixels uniformly when resizing an image but content aware scale attempts to only alter pixels that have little visual content"

This script allows content aware scale to be applied frame by frame over a video, without a need for photoshop.

To add
+ Loading bar (added in this fork)
+ Optimize
+ UI or integration to After Effects

# Usage 

python content_aware_scale.py input_video.mp4 output_scaled_video.mp4 --scale_x 0.5 --scale_y 0.5
--------------------------------------------------------------------------------------------------